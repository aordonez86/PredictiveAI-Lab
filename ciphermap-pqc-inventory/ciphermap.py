"""Local cryptographic inventory analysis and migration prioritization.

CIPHERMAP does not probe networks or implement cryptographic primitives. It
turns a declared inventory into an explainable, reproducible migration plan.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path
from typing import Any, Iterable


SOURCE_TYPES = {"synthetic", "user_provided", "public"}
EXPOSURE_WEIGHTS = {"internal": 0.20, "partner": 0.55, "public": 1.00}
USAGES = {"key_establishment", "signature", "encryption", "hash", "authentication"}


@dataclass(frozen=True)
class AlgorithmProfile:
    family: str
    primitive: str
    quantum_status: str
    migration_target: str
    reference_target_year: int | None
    rationale: str


@dataclass(frozen=True)
class Finding:
    asset_id: str
    asset_name: str
    component_id: str
    algorithm: str
    usage: str
    quantum_status: str
    risk_score: float
    priority: str
    migration_target: str
    reference_target_year: int | None
    rationale: str
    drivers: tuple[str, ...]


CATALOG: dict[str, AlgorithmProfile] = {
    "RSA-2048": AlgorithmProfile(
        "RSA", "public_key", "quantum_vulnerable", "usage-dependent PQC replacement", None,
        "A sufficiently capable quantum computer would break RSA public-key security.",
    ),
    "RSA-3072": AlgorithmProfile(
        "RSA", "public_key", "quantum_vulnerable", "usage-dependent PQC replacement", None,
        "A larger RSA modulus does not remove the quantum vulnerability.",
    ),
    "ECDSA-P256": AlgorithmProfile(
        "ECC", "signature", "quantum_vulnerable", "ML-DSA-65", 2031,
        "ECDSA is included in the public-key algorithms requiring transition.",
    ),
    "ED25519": AlgorithmProfile(
        "ECC", "signature", "quantum_vulnerable", "ML-DSA-65", 2031,
        "Ed25519 is an elliptic-curve signature and requires a quantum-safe successor.",
    ),
    "ECDH-P256": AlgorithmProfile(
        "ECC", "key_establishment", "quantum_vulnerable", "ML-KEM-768 or validated hybrid", 2030,
        "ECDH key establishment is vulnerable to a cryptographically relevant quantum computer.",
    ),
    "DH-2048": AlgorithmProfile(
        "DH", "key_establishment", "quantum_vulnerable", "ML-KEM-768 or validated hybrid", 2030,
        "Finite-field Diffie-Hellman requires migration for quantum resistance.",
    ),
    "AES-128-GCM": AlgorithmProfile(
        "AES", "symmetric", "monitor", "policy review; prefer AES-256-GCM for long-lived data", None,
        "Symmetric cryptography is assessed separately from public-key transition.",
    ),
    "AES-256-GCM": AlgorithmProfile(
        "AES", "symmetric", "monitor", "retain with sound key management", None,
        "No public-key migration is assigned to AES-256-GCM.",
    ),
    "SHA-256": AlgorithmProfile(
        "SHA-2", "hash", "monitor", "retain and monitor standards", None,
        "SHA-256 is not classified as a quantum-vulnerable public-key primitive.",
    ),
    "SHA-384": AlgorithmProfile(
        "SHA-2", "hash", "monitor", "retain and monitor standards", None,
        "SHA-384 is not classified as a quantum-vulnerable public-key primitive.",
    ),
}


def validate_inventory(inventory: dict[str, Any]) -> None:
    """Validate the bounded CIPHERMAP inventory contract."""

    required = {"inventory_id", "as_of", "source_type", "assets"}
    missing = required - inventory.keys()
    if missing:
        raise ValueError(f"missing inventory fields: {sorted(missing)}")
    if inventory["source_type"] not in SOURCE_TYPES:
        raise ValueError(f"source_type must be one of {sorted(SOURCE_TYPES)}")
    try:
        date.fromisoformat(inventory["as_of"])
    except (TypeError, ValueError) as error:
        raise ValueError("as_of must be an ISO 8601 calendar date") from error
    if not isinstance(inventory["assets"], list) or not inventory["assets"]:
        raise ValueError("assets must be a non-empty list")

    asset_ids: set[str] = set()
    component_ids: set[str] = set()
    for asset in inventory["assets"]:
        asset_required = {
            "id", "name", "criticality", "exposure", "data_protection_years",
            "migration_complexity", "vendor_dependency", "components",
        }
        asset_missing = asset_required - asset.keys()
        if asset_missing:
            raise ValueError(f"asset is missing fields: {sorted(asset_missing)}")
        if asset["id"] in asset_ids:
            raise ValueError(f"duplicate asset id: {asset['id']}")
        asset_ids.add(asset["id"])
        if not isinstance(asset["criticality"], int) or not 1 <= asset["criticality"] <= 5:
            raise ValueError(f"criticality outside 1..5 for {asset['id']}")
        if not isinstance(asset["migration_complexity"], int) or not 1 <= asset["migration_complexity"] <= 5:
            raise ValueError(f"migration_complexity outside 1..5 for {asset['id']}")
        if asset["exposure"] not in EXPOSURE_WEIGHTS:
            raise ValueError(f"unsupported exposure for {asset['id']}")
        if not isinstance(asset["data_protection_years"], (int, float)) or asset["data_protection_years"] < 0:
            raise ValueError(f"negative data protection period for {asset['id']}")
        if not isinstance(asset["vendor_dependency"], bool):
            raise ValueError(f"vendor_dependency must be boolean for {asset['id']}")
        if not asset["components"]:
            raise ValueError(f"asset has no cryptographic components: {asset['id']}")
        for component in asset["components"]:
            if not {"id", "algorithm", "usage"} <= component.keys():
                raise ValueError(f"invalid component in asset {asset['id']}")
            if not isinstance(component["algorithm"], str) or not component["algorithm"].strip():
                raise ValueError(f"empty algorithm in asset {asset['id']}")
            if component["usage"] not in USAGES:
                raise ValueError(f"unsupported usage in component {component['id']}")
            if component["id"] in component_ids:
                raise ValueError(f"duplicate component id: {component['id']}")
            component_ids.add(component["id"])


def profile_for(algorithm: str, usage: str) -> AlgorithmProfile:
    normalized = algorithm.strip().upper()
    profile = CATALOG.get(normalized)
    if profile is None:
        return AlgorithmProfile(
            "unknown", "unknown", "unknown", "identify primitive and obtain vendor evidence", None,
            "The declared algorithm is absent from the bounded catalog and needs human review.",
        )
    if profile.family == "RSA":
        if usage == "signature":
            return AlgorithmProfile(
                profile.family, "signature", profile.quantum_status, "ML-DSA-65", 2031,
                profile.rationale,
            )
        if usage == "key_establishment":
            return AlgorithmProfile(
                profile.family, "key_establishment", profile.quantum_status,
                "ML-KEM-768 or validated hybrid", 2030, profile.rationale,
            )
    return profile


def _risk_score(asset: dict[str, Any], status: str) -> tuple[float, tuple[str, ...]]:
    criticality = (asset["criticality"] - 1) / 4
    exposure = EXPOSURE_WEIGHTS[asset["exposure"]]
    longevity = min(asset["data_protection_years"] / 10, 1.0)
    vendor = 1.0 if asset["vendor_dependency"] else 0.0
    base = 100 * (0.35 * criticality + 0.25 * exposure + 0.25 * longevity + 0.15 * vendor)

    drivers: list[str] = []
    if asset["criticality"] >= 4:
        drivers.append("high criticality")
    if asset["exposure"] == "public":
        drivers.append("public exposure")
    if asset["data_protection_years"] >= 5:
        drivers.append("long protection lifetime")
    if asset["vendor_dependency"]:
        drivers.append("vendor dependency")

    if status == "monitor":
        return 0.0, tuple(drivers or ["standards monitoring"])
    if status == "unknown":
        drivers.append("unclassified algorithm")
        return round(max(35.0, base * 0.75), 1), tuple(drivers)
    return round(base, 1), tuple(drivers or ["quantum-vulnerable primitive"])


def _priority(score: float, status: str) -> str:
    if status == "monitor":
        return "monitor"
    if score >= 75:
        return "critical"
    if score >= 55:
        return "high"
    if score >= 30:
        return "medium"
    return "low"


def analyze_inventory(inventory: dict[str, Any]) -> list[Finding]:
    validate_inventory(inventory)
    findings: list[Finding] = []
    for asset in inventory["assets"]:
        for component in asset["components"]:
            profile = profile_for(component["algorithm"], component["usage"])
            score, drivers = _risk_score(asset, profile.quantum_status)
            findings.append(
                Finding(
                    asset_id=asset["id"],
                    asset_name=asset["name"],
                    component_id=component["id"],
                    algorithm=component["algorithm"],
                    usage=component["usage"],
                    quantum_status=profile.quantum_status,
                    risk_score=score,
                    priority=_priority(score, profile.quantum_status),
                    migration_target=profile.migration_target,
                    reference_target_year=profile.reference_target_year,
                    rationale=profile.rationale,
                    drivers=drivers,
                )
            )
    return sorted(findings, key=lambda item: (-item.risk_score, item.asset_id, item.component_id))


def estimate_effort(
    inventory: dict[str, Any], findings: Iterable[Finding], *, seed: int = 20261219, simulations: int = 5_000
) -> dict[str, float | int | str]:
    """Estimate illustrative sequential engineer-days under declared assumptions."""

    if simulations < 100:
        raise ValueError("simulations must be at least 100")
    assets = {asset["id"]: asset for asset in inventory["assets"]}
    work_items = [item for item in findings if item.quantum_status != "monitor"]
    rng = random.Random(seed)
    samples: list[float] = []
    for _ in range(simulations):
        total = 0.0
        for item in work_items:
            asset = assets[item.asset_id]
            base = 2.0 + 3.0 * asset["migration_complexity"] + (4.0 if asset["vendor_dependency"] else 0.0)
            total += rng.triangular(0.75 * base, 1.75 * base, base)
        samples.append(total)
    samples.sort()

    def quantile(probability: float) -> float:
        index = math.ceil(probability * len(samples)) - 1
        return round(samples[max(0, min(index, len(samples) - 1))], 1)

    return {
        "model": "sum of independent triangular work-item estimates",
        "unit": "sequential engineer-days",
        "simulations": simulations,
        "seed": seed,
        "p50": quantile(0.50),
        "p90": quantile(0.90),
        "warning": "Illustrative planning output. It is not a delivery commitment.",
    }


def build_report(inventory: dict[str, Any], *, seed: int = 20261219) -> dict[str, Any]:
    findings = analyze_inventory(inventory)
    statuses = {status: sum(item.quantum_status == status for item in findings) for status in (
        "quantum_vulnerable", "unknown", "monitor"
    )}
    priorities = {priority: sum(item.priority == priority for item in findings) for priority in (
        "critical", "high", "medium", "low", "monitor"
    )}
    return {
        "project": "CIPHERMAP",
        "version": "1.0.0",
        "evidence_label": inventory["source_type"],
        "inventory_id": inventory["inventory_id"],
        "as_of": inventory["as_of"],
        "summary": {
            "assets": len(inventory["assets"]),
            "components": len(findings),
            "catalog_coverage": round((len(findings) - statuses["unknown"]) / len(findings), 4),
            "status_counts": statuses,
            "priority_counts": priorities,
        },
        "effort_model": estimate_effort(inventory, findings, seed=seed),
        "findings": [asdict(item) for item in findings],
        "limitations": [
            "The analyzer trusts the submitted inventory and performs no network discovery.",
            "Reference target years originate in a US federal transition roadmap and are planning anchors only.",
            "Migration targets require protocol, provider and interoperability validation before deployment.",
            "Effort estimates use synthetic assumptions and are not commercial quotations.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a declared cryptographic inventory locally.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--output", type=Path, default=Path("ciphermap-report.json"))
    parser.add_argument("--seed", type=int, default=20261219)
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    report = build_report(inventory, seed=args.seed)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.output} with {report['summary']['components']} classified components")


if __name__ == "__main__":
    main()
