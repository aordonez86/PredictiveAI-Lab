"""Small normalization boundary for locally supplied CEMS GeoJSON products."""

from __future__ import annotations


def _coordinates(value):
    if not isinstance(value, list):
        return []
    if value and isinstance(value[0], (int, float)) and len(value) >= 2:
        return [(float(value[0]), float(value[1]))]
    output = []
    for child in value:
        output.extend(_coordinates(child))
    return output


def normalize_cems_geojson(payload: dict) -> list[dict]:
    records = []
    for index, feature in enumerate(payload.get("features", [])):
        geometry = feature.get("geometry", {})
        points = _coordinates(geometry.get("coordinates", []))
        if geometry.get("type") not in {"Polygon", "MultiPolygon"} or not points:
            continue
        properties = feature.get("properties", {})
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        records.append({
            "feature_id": str(feature.get("id", index)),
            "damage_grade": str(properties.get("damage_grade", properties.get("grading", "unknown"))),
            "feature_type": str(properties.get("feature_type", properties.get("obj_type", "unknown"))),
            "bbox": [min(xs), min(ys), max(xs), max(ys)],
            "source": "Copernicus EMS",
        })
    return records

