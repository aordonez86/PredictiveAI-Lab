"""Bounded CAP 1.2 message-integrity benchmark for civil alerts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import exp
from random import Random
from typing import Sequence
from xml.etree import ElementTree as ET


CAP_NAMESPACE = "urn:oasis:names:tc:emergency:cap:1.2"
ISSUE_CODES = (
    "malformed_xml",
    "missing_required",
    "time_order",
    "invalid_polygon",
    "broken_reference",
    "duplicate_identifier",
    "unregistered_sender",
    "language_gap",
    "ambiguous_instruction",
)


@dataclass(frozen=True)
class InfoBlock:
    language: str
    category: str
    event: str
    urgency: str
    severity: str
    certainty: str
    headline: str
    description: str
    instruction: str
    expires: datetime | None
    polygon: tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class AlertRecord:
    identifier: str
    sender: str
    sent: datetime | None
    status: str
    message_type: str
    scope: str
    references: tuple[str, ...]
    info: tuple[InfoBlock, ...]


@dataclass(frozen=True)
class SyntheticCase:
    case_id: str
    messages: tuple[str, ...]
    expected_issues: tuple[str, ...]
    mutation: str


def _tag(name: str) -> str:
    return f"{{{CAP_NAMESPACE}}}{name}"


def _text(parent: ET.Element, name: str, default: str = "") -> str:
    element = parent.find(_tag(name))
    return (element.text or "").strip() if element is not None else default


def _parse_time(value: str) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _parse_polygon(value: str) -> tuple[tuple[float, float], ...]:
    points = []
    for pair in value.split():
        latitude, longitude = pair.split(",", 1)
        points.append((float(latitude), float(longitude)))
    return tuple(points)


def parse_alert(xml: str) -> tuple[AlertRecord | None, list[str]]:
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return None, ["malformed_xml"]
    if root.tag != _tag("alert"):
        return None, ["malformed_xml"]
    issues = []
    sent_text = _text(root, "sent")
    sent = _parse_time(sent_text)
    references_text = _text(root, "references")
    references = tuple(part.split(",")[1] for part in references_text.split()
                       if len(part.split(",")) >= 2)
    info_blocks = []
    for info in root.findall(_tag("info")):
        area = info.find(_tag("area"))
        polygon_text = _text(area, "polygon") if area is not None else ""
        try:
            polygon = _parse_polygon(polygon_text) if polygon_text else ()
        except (ValueError, TypeError):
            polygon = ()
        info_blocks.append(InfoBlock(
            language=_text(info, "language"),
            category=_text(info, "category"),
            event=_text(info, "event"),
            urgency=_text(info, "urgency"),
            severity=_text(info, "severity"),
            certainty=_text(info, "certainty"),
            headline=_text(info, "headline"),
            description=_text(info, "description"),
            instruction=_text(info, "instruction"),
            expires=_parse_time(_text(info, "expires")),
            polygon=polygon,
        ))
    record = AlertRecord(
        identifier=_text(root, "identifier"),
        sender=_text(root, "sender"),
        sent=sent,
        status=_text(root, "status"),
        message_type=_text(root, "msgType"),
        scope=_text(root, "scope"),
        references=references,
        info=tuple(info_blocks),
    )
    required_root = (record.identifier, record.sender, sent_text, record.status, record.message_type, record.scope)
    required_info = [(item.language, item.category, item.event, item.urgency, item.severity,
                      item.certainty, item.headline, item.description, item.instruction) for item in record.info]
    if not all(required_root) or not required_info or any(not all(values) for values in required_info):
        issues.append("missing_required")
    if sent is None:
        issues.append("time_order")
    return record, issues


def polygon_is_valid(points: Sequence[tuple[float, float]]) -> bool:
    if len(points) < 4 or points[0] != points[-1]:
        return False
    if any(not -90 <= latitude <= 90 or not -180 <= longitude <= 180 for latitude, longitude in points):
        return False
    area = abs(sum(left[1] * right[0] - right[1] * left[0] for left, right in zip(points, points[1:]))) / 2
    return area > 1e-8


def instruction_clarity(text: str) -> float:
    normalized = " ".join(text.lower().replace(".", " ").replace(",", " ").split())
    action_terms = ("avoid", "move", "stay", "evacuate", "call", "evite", "diríjase", "permanezca", "evacue", "llame")
    location_terms = ("shelter", "corridor", "building", "refugio", "corredor", "edificio")
    time_terms = ("until", "before", "after", "hasta", "antes", "después", ":")
    vague_terms = ("appropriate action", "as needed", "stay alert", "según corresponda", "si es necesario", "esté alerta")
    score = -0.7
    score += 0.8 * min(2, sum(term in normalized for term in action_terms))
    score += 0.55 * min(1, sum(term in normalized for term in location_terms))
    score += 0.45 * min(1, sum(term in normalized for term in time_terms))
    score -= 1.4 * min(1, sum(term in normalized for term in vague_terms))
    return 1 / (1 + exp(-score))


def validate_batch(messages: Sequence[str], registered_senders: set[str], required_languages: set[str],
                   clarity_threshold: float) -> tuple[str, ...]:
    issues: list[str] = []
    records: list[AlertRecord] = []
    identifiers: set[str] = set()
    for xml in messages:
        record, parse_issues = parse_alert(xml)
        issues.extend(parse_issues)
        if record is None:
            continue
        if record.identifier in identifiers:
            issues.append("duplicate_identifier")
        identifiers.add(record.identifier)
        if record.sender not in registered_senders:
            issues.append("unregistered_sender")
        languages = {item.language for item in record.info}
        if not required_languages.issubset(languages):
            issues.append("language_gap")
        for info in record.info:
            if record.sent is None or info.expires is None or info.expires <= record.sent:
                issues.append("time_order")
            if not polygon_is_valid(info.polygon):
                issues.append("invalid_polygon")
            if instruction_clarity(info.instruction) < clarity_threshold:
                issues.append("ambiguous_instruction")
        if record.message_type in {"Update", "Cancel"}:
            prior_ids = {prior.identifier for prior in records}
            if not record.references or any(reference not in prior_ids for reference in record.references):
                issues.append("broken_reference")
            referenced = [prior for prior in records if prior.identifier in record.references]
            if record.sent is None or any(prior.sent is None or prior.sent >= record.sent for prior in referenced):
                issues.append("broken_reference")
        records.append(record)
    return tuple(code for code in ISSUE_CODES if code in issues)


def _element(parent: ET.Element, name: str, text: str) -> ET.Element:
    child = ET.SubElement(parent, _tag(name))
    child.text = text
    return child


def build_alert(identifier: str, sent: datetime, message_type: str = "Alert", reference: str = "",
                sender: str = "alerts@example.gov", languages: Sequence[str] = ("en-US", "es-CO"),
                ambiguous: bool = False, expires_delta: int = 120, invalid_polygon: bool = False,
                omit_severity: bool = False) -> str:
    ET.register_namespace("", CAP_NAMESPACE)
    root = ET.Element(_tag("alert"))
    _element(root, "identifier", identifier)
    _element(root, "sender", sender)
    _element(root, "sent", sent.isoformat())
    _element(root, "status", "Exercise")
    _element(root, "msgType", message_type)
    _element(root, "scope", "Public")
    if reference:
        _element(root, "references", f"alerts@example.gov,{reference},{(sent - timedelta(minutes=10)).isoformat()}")
    for language in languages:
        info = ET.SubElement(root, _tag("info"))
        _element(info, "language", language)
        _element(info, "category", "Safety")
        _element(info, "event", "Synthetic flood exercise")
        _element(info, "urgency", "Expected")
        if not omit_severity:
            _element(info, "severity", "Moderate")
        _element(info, "certainty", "Likely")
        _element(info, "headline", "Exercise message")
        _element(info, "description", "Synthetic message for software verification.")
        if ambiguous:
            instruction = "Take appropriate action." if language.startswith("en") else "Actúe según corresponda."
        else:
            instruction = ("Avoid the river corridor until 18:00 and move to the municipal shelter."
                           if language.startswith("en") else
                           "Evite el corredor del río hasta las 18:00 y diríjase al refugio municipal.")
        _element(info, "instruction", instruction)
        _element(info, "expires", (sent + timedelta(minutes=expires_delta)).isoformat())
        area = ET.SubElement(info, _tag("area"))
        _element(area, "areaDesc", "Synthetic exercise area")
        polygon = "4.60,-74.10 4.61,-74.10 4.61,-74.09 4.60,-74.10"
        if invalid_polygon:
            polygon = "95.0,-74.1 4.61,-74.1 4.61,-74.09"
        _element(area, "polygon", polygon)
    return ET.tostring(root, encoding="unicode")


def generate_case(index: int, mutation: str) -> SyntheticCase:
    sent = datetime(2026, 1, 1, 12, tzinfo=timezone.utc) + timedelta(hours=index)
    base_id = f"SYN-{index:05d}"
    if mutation == "clean":
        messages = (build_alert(base_id, sent),)
        expected = ()
    elif mutation == "clean_update":
        update_id = f"{base_id}-U"
        messages = (build_alert(base_id, sent), build_alert(update_id, sent + timedelta(minutes=10), "Update", base_id))
        expected = ()
    elif mutation == "missing_required":
        messages = (build_alert(base_id, sent, omit_severity=True),)
        expected = (mutation,)
    elif mutation == "time_order":
        messages = (build_alert(base_id, sent, expires_delta=-10),)
        expected = (mutation,)
    elif mutation == "invalid_polygon":
        messages = (build_alert(base_id, sent, invalid_polygon=True),)
        expected = (mutation,)
    elif mutation == "broken_reference":
        messages = (build_alert(base_id, sent, "Update", "UNKNOWN"),)
        expected = (mutation,)
    elif mutation == "duplicate_identifier":
        messages = (build_alert(base_id, sent), build_alert(base_id, sent + timedelta(minutes=5)))
        expected = (mutation,)
    elif mutation == "unregistered_sender":
        messages = (build_alert(base_id, sent, sender="unknown@example.net"),)
        expected = (mutation,)
    elif mutation == "language_gap":
        messages = (build_alert(base_id, sent, languages=("en-US",)),)
        expected = (mutation,)
    elif mutation == "ambiguous_instruction":
        messages = (build_alert(base_id, sent, ambiguous=True),)
        expected = (mutation,)
    elif mutation == "malformed_xml":
        messages = ("<alert><identifier>broken",)
        expected = (mutation,)
    else:
        raise ValueError(f"unsupported mutation {mutation}")
    return SyntheticCase(f"C{index:05d}", messages, expected, mutation)


def generate_partition(start: int, count: int, seed: int) -> list[SyntheticCase]:
    mutations = ("clean", "clean_update") + ISSUE_CODES
    rng = Random(seed)
    ordered = [mutations[(index + rng.randrange(len(mutations))) % len(mutations)] for index in range(count)]
    return [generate_case(start + offset, mutation) for offset, mutation in enumerate(ordered)]


def tune_clarity_threshold(cases: Sequence[SyntheticCase]) -> float:
    best = None
    for threshold in (0.25, 0.35, 0.45, 0.55, 0.65, 0.75):
        result = evaluate(cases, threshold)
        key = (result["micro_f1"], result["exact_match"], -threshold)
        if best is None or key > best[0]:
            best = (key, threshold)
    assert best is not None
    return best[1]


def evaluate(cases: Sequence[SyntheticCase], clarity_threshold: float) -> dict[str, object]:
    predictions = [validate_batch(case.messages, {"alerts@example.gov"}, {"en-US", "es-CO"}, clarity_threshold)
                   for case in cases]
    tp = fp = fn = 0
    per_issue = {}
    for issue in ISSUE_CODES:
        issue_tp = sum(issue in expected.expected_issues and issue in predicted
                       for expected, predicted in zip(cases, predictions))
        issue_fp = sum(issue not in expected.expected_issues and issue in predicted
                       for expected, predicted in zip(cases, predictions))
        issue_fn = sum(issue in expected.expected_issues and issue not in predicted
                       for expected, predicted in zip(cases, predictions))
        tp += issue_tp
        fp += issue_fp
        fn += issue_fn
        per_issue[issue] = {
            "precision": issue_tp / (issue_tp + issue_fp) if issue_tp + issue_fp else 1.0,
            "recall": issue_tp / (issue_tp + issue_fn) if issue_tp + issue_fn else 1.0,
            "support": sum(issue in case.expected_issues for case in cases),
        }
    clean_indices = [index for index, case in enumerate(cases) if not case.expected_issues]
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "micro_precision": precision,
        "micro_recall": recall,
        "micro_f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "exact_match": sum(set(case.expected_issues) == set(predicted) for case, predicted in zip(cases, predictions)) / len(cases),
        "clean_false_rejection_rate": sum(bool(predictions[index]) for index in clean_indices) / max(1, len(clean_indices)),
        "per_issue": per_issue,
    }
