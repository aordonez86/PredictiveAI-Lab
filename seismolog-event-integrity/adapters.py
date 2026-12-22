"""Normalize locally supplied official GeoJSON responses.

Network retrieval stays outside the reproducible benchmark. These functions
accept saved responses from authorized official endpoints.
"""

from __future__ import annotations

from datetime import datetime, timezone

from seismolog import Event


def _seconds(value) -> float:
    if isinstance(value, (int, float)):
        return float(value) / 1000 if value > 10_000_000_000 else float(value)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc).timestamp()


def normalize_usgs_geojson(payload: dict) -> list[Event]:
    events = []
    for feature in payload.get("features", []):
        properties = feature.get("properties", {})
        coordinates = feature.get("geometry", {}).get("coordinates", [])
        if len(coordinates) < 3 or properties.get("time") is None or properties.get("mag") is None:
            continue
        events.append(Event("USGS", str(feature.get("id")), _seconds(properties["time"]),
                            float(coordinates[1]), float(coordinates[0]), float(coordinates[2]),
                            float(properties["mag"]), updated_seconds=_seconds(properties.get("updated", properties["time"]))))
    return events


def normalize_sgc_features(payload: dict) -> list[Event]:
    events = []
    for feature in payload.get("features", []):
        attributes = feature.get("attributes", {})
        geometry = feature.get("geometry", {})
        event_id = attributes.get("event_id") or attributes.get("ID") or attributes.get("id")
        event_time = attributes.get("event_time") or attributes.get("FECHA") or attributes.get("time")
        magnitude = attributes.get("magnitude") or attributes.get("MAGNITUD") or attributes.get("mag")
        longitude = geometry.get("x", attributes.get("longitude"))
        latitude = geometry.get("y", attributes.get("latitude"))
        depth = attributes.get("depth") or attributes.get("PROFUNDIDAD") or 0
        if None in (event_id, event_time, magnitude, longitude, latitude):
            continue
        events.append(Event("SGC", str(event_id), _seconds(event_time), float(latitude), float(longitude),
                            float(depth), float(magnitude), updated_seconds=_seconds(attributes.get("updated", event_time))))
    return events

