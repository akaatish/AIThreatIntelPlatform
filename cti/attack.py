"""Offline Enterprise ATT&CK reference and analyst evidence helpers."""

import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
INDEX = json.loads((DATA / "enterprise.json").read_text())
TECH = INDEX["techniques"]
TACTICS = INDEX["tactics"]
SAMPLES = {
    "Copper Finch": "An analyst observed a phishing attachment.\nMonitoring recorded PowerShell execution.",
    "Polar Reed": "The incident report confirmed data encrypted for impact.",
    "Violet Bay": "Audit logs showed a scheduled task was created.\nAn analyst observed PowerShell execution.",
}
RULES = {
    "phishing attachment": "T1566.001",
    "powershell execution": "T1059.001",
    "data encrypted for impact": "T1486",
    "scheduled task was created": "T1053.005",
}


def suggest(text):
    evidence = []
    for n, line in enumerate(text.splitlines(), 1):
        if re.search(
            r"\b(no|not|never|without|denied|unconfirmed)\b", line, re.IGNORECASE
        ):
            continue
        for phrase, code in RULES.items():
            if re.search(r"\b" + phrase + r"\b", line, re.IGNORECASE):
                evidence.append((code, f"Line {n}", line[:500], 60))
    return evidence


def references(raw):
    """Resolve only catalog references, never import executable or custom content."""
    if len(raw) > 1_000_000:
        raise ValueError
    doc = json.loads(raw)
    if (
        not isinstance(doc, dict)
        or doc.get("type") != "bundle"
        or not isinstance(doc.get("objects"), list)
        or len(doc["objects"]) > 200
    ):
        raise ValueError
    evidence = []
    for obj in doc["objects"]:
        if not isinstance(obj, dict):
            raise TypeError
        if (
            obj.get("type") != "attack-pattern"
            or obj.get("revoked")
            or obj.get("x_mitre_deprecated")
        ):
            continue
        refs = obj.get("external_references", [])
        if (
            not isinstance(refs, list)
            or obj.get("spec_version") != "2.1"
            or not re.fullmatch(
                r"attack-pattern--[0-9a-f-]{36}", str(obj.get("id", ""))
            )
            or not isinstance(obj.get("name"), str)
        ):
            raise ValueError
        for ref in refs:
            if isinstance(ref, dict) and ref.get("source_name") == "mitre-attack":
                code = str(ref.get("external_id"))
                if code in TECH:
                    exact = TECH[code]["id"] == obj["id"]
                    evidence.append(
                        (code, obj["id"], obj["name"][:500], 90 if exact else 70)
                    )
                    break
    return evidence


def layer(source, approved):
    scores = {}
    for code, score in approved:
        scores[code] = max(score, scores.get(code, 0))
    return {
        "name": source,
        "domain": "enterprise-attack",
        "versions": {"attack": "18", "navigator": "5.1.0", "layer": "4.5"},
        "description": "Analyst-reviewed references. Scores measure evidence support only.",
        "techniques": [
            {"techniqueID": code, "score": score, "enabled": True}
            for code, score in scores.items()
        ],
    }
