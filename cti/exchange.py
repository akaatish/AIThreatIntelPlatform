"""Bounded STIX 2.1 exchange for the analysis pages."""

import json
from uuid import uuid4

from stix2 import parse
from stix2.v21 import Bundle, Indicator

MAX_BYTES = 1_000_000
MAX_OBJECTS = 200
PATHS = {
    "IPv4": "ipv4-addr:value",
    "IPv6": "ipv6-addr:value",
    "URL": "url:value",
    "Domain": "domain-name:value",
}


def export_iocs(rows):
    if not 1 <= len(rows) <= MAX_OBJECTS:
        raise ValueError("Export requires 1–200 indicators.")
    indicators = []
    for row in rows:
        kind = row["Type"]
        path = PATHS.get(kind, f"file:hashes.'{kind}'")
        value = row["Indicator"].replace("\\", "\\\\").replace("'", "\\'")
        if len(value) > 4000:
            raise ValueError("Indicator is too long for this STIX profile.")
        indicators.append(
            Indicator(
                name=f"{kind} report candidate",
                description=f"Unverified candidate. {row['Mentions']} report mentions. Synthetic enrichment only.",
                pattern_type="stix",
                pattern_version="2.1",
                pattern=f"[{path} = '{value}']",
                confidence=row["Confidence"],
                labels=["unverified-candidate"],
            )
        )
    return Bundle(objects=indicators).serialize(pretty=True)


def wrap(objects):
    return {"type": "bundle", "id": f"bundle--{uuid4()}", "objects": objects}


def read_bundle(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Bundle exceeds 1 MB.")
    try:
        doc = json.loads(raw)
        if (
            not isinstance(doc, dict)
            or doc.get("type") != "bundle"
            or not doc.get("id")
        ):
            raise ValueError
        objects = doc["objects"]
        if not isinstance(objects, list) or not 1 <= len(objects) <= MAX_OBJECTS:
            raise ValueError
        for item in objects:
            if (
                not isinstance(item, dict)
                or item.get("spec_version") != "2.1"
                or not item.get("id")
                or not item.get("type")
            ):
                raise ValueError
            if len(str(item.get("pattern", ""))) > 4096:
                raise ValueError
            if item["type"] == "indicator" and not all(
                item.get(k)
                for k in (
                    "created",
                    "modified",
                    "pattern",
                    "pattern_type",
                    "valid_from",
                )
            ):
                raise ValueError
        parse(doc, version="2.1", allow_custom=False)
        json.dumps(doc, allow_nan=False).encode()
    except Exception as exc:
        raise ValueError(
            "Expected a supported STIX 2.1 bundle with 1–200 complete objects. Check IDs, versions and patterns."
        ) from exc
    return doc
