"""Offline semantic audit of a deliberately bounded CycloneDX JSON profile."""
import argparse
import json
import random
from collections import Counter
from pathlib import Path


def audit(bom):
    if not isinstance(bom, dict) or bom.get("bomFormat") != "CycloneDX" or bom.get("specVersion") != "1.7":
        raise ValueError("Expected CycloneDX 1.7 JSON")
    if bom.get("services"):
        raise ValueError("Services are outside the flat component profile")
    if not isinstance(bom.get("metadata"), dict):
        raise ValueError("Expected metadata object")
    root = bom["metadata"].get("component")
    components = bom.get("components")
    dependencies = bom.get("dependencies")
    if not isinstance(root, dict) or not isinstance(components, list) or not isinstance(dependencies, list):
        raise ValueError("Profile requires root component, components and dependencies arrays")
    if len(components) > 10000 or len(dependencies) > 10001:
        raise ValueError("Profile size limit exceeded")
    findings = Counter()
    refs = []
    for comp in [root, *components]:
        if not isinstance(comp, dict) or any(k in comp for k in ("components", "services")):
            raise ValueError("Flat component objects only")
        ref = comp.get("bom-ref")
        if not isinstance(ref, str) or not ref.strip() or ref.startswith("urn:cdx:"):
            findings["invalid_ref"] += 1
        else:
            refs.append(ref)
        for field in ("name", "version"):
            if not isinstance(comp.get(field), str) or not comp[field].strip():
                findings["missing_" + field] += 1
        licenses = comp.get("licenses")
        if not isinstance(licenses, list) or not licenses:
            findings["missing_license"] += 1
        elif any(not isinstance(item, dict) or not (
            isinstance(item.get("expression"), str) and item["expression"].strip()
            or isinstance(item.get("license"), dict) and any(
                isinstance(item["license"].get(k), str) and item["license"][k].strip()
                for k in ("id", "name"))) for item in licenses):
            findings["invalid_license_declaration"] += 1
    findings["duplicate_ref"] = len(refs) - len(set(refs))
    known = set(refs)
    graph = {}
    for dep in dependencies:
        if not isinstance(dep, dict) or not isinstance(dep.get("ref"), str) or not isinstance(dep.get("dependsOn"), list):
            raise ValueError("Each dependency needs ref and dependsOn")
        links = dep["dependsOn"]
        if len(links) > 10000 or any(not isinstance(x, str) for x in links):
            raise ValueError("Invalid dependency edges")
        ref = dep["ref"]
        findings["duplicate_dependency_row"] += int(ref in graph)
        findings["unknown_dependency_ref"] += int(ref not in known)
        findings["dangling_edge"] += sum(x not in known for x in links)
        findings["duplicate_edge"] += len(links) - len(set(links))
        graph.setdefault(ref, set()).update(links)
    findings["missing_dependency_row"] = len(known - graph.keys())
    root_ref = root.get("bom-ref")
    seen = set()
    pending = [root_ref] if isinstance(root_ref, str) and root_ref in known else []
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        pending.extend((graph.get(current, set()) & known) - seen)
    findings["unreachable_component"] = len(known - seen)
    return {"profile_pass": not any(findings.values()), "components": len(components) + 1,
            "reachable": len(seen), "findings": dict(sorted((k, v) for k, v in findings.items() if v))}


def fixture(seed, defect=None):
    rng = random.Random(seed)
    count = rng.randrange(5, 13)
    def component(i):
        return {"type": "library" if i else "application", "bom-ref": f"c{i}", "name": f"demo-{i}",
                "version": "1.0", "licenses": [{"license": {"id": "MIT"}}]}
    root = component(0)
    components = [component(i) for i in range(1, count)]
    rows = [{"ref": f"c{i}", "dependsOn": []} for i in range(count)]
    for i in range(1, count):
        rows[rng.randrange(i)]["dependsOn"].append(f"c{i}")
    if defect == "duplicate":
        components[-1]["bom-ref"] = components[0]["bom-ref"]
    elif defect == "dangling":
        rows[0]["dependsOn"].append("missing")
    elif defect == "license":
        components[-1].pop("licenses")
    elif defect == "row":
        rows.pop()
    elif defect == "orphan":
        for row in rows:
            row["dependsOn"] = [x for x in row["dependsOn"] if x != f"c{count-1}"]
    elif defect == "version":
        components[-1].pop("version")
    return {"bomFormat": "CycloneDX", "specVersion": "1.7", "version": 1, "metadata": {"component": root},
            "components": components, "dependencies": rows}


def evaluate():
    defects = [None, "duplicate", "dangling", "license", "row", "orphan", "version"]
    results = []
    for defect in defects:
        detections = 0
        for seed in range(1000, 1050):
            detections += not audit(fixture(seed, defect))["profile_pass"]
        results.append({"case": defect or "clean", "documents": 50, "flagged": detections})
    return {"evidence": "synthetic controlled documents", "cases": results,
            "documents": sum(x["documents"] for x in results),
            "false_positives": results[0]["flagged"],
            "defects_detected": sum(x["flagged"] for x in results[1:]),
            "defective_documents": 300,
            "header_only_defects_detected": 0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    if args.file:
        if args.file.stat().st_size > 5_000_000:
            parser.error("File exceeds 5 MB")
        print(json.dumps(audit(json.loads(args.file.read_text())), indent=2))
    else:
        Path("results.json").write_text(json.dumps(evaluate(), indent=2) + "\n")


if __name__ == "__main__":
    main()
