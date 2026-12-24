"""Build the offline index from the official Enterprise 18.1 STIX file."""

import hashlib
import json
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_bytes()
if (
    hashlib.sha256(raw).hexdigest()
    != "f857d8f78f2f0c0b7db321a711a39fba98546c1e3076a657684850c83d0962fb"
):
    raise ValueError("Unexpected source file")
active = {
    o["id"]: o
    for o in json.loads(raw)["objects"]
    if not o.get("revoked") and not o.get("x_mitre_deprecated")
}
matrix = next(o for o in active.values() if o["type"] == "x-mitre-matrix")
tactics = {
    active[k]["x_mitre_shortname"]: active[k]["name"] for k in matrix["tactic_refs"]
}
tech = {}
for obj in active.values():
    if obj["type"] == "attack-pattern":
        ref = obj["external_references"][0]
        tech[ref["external_id"]] = {
            "name": obj["name"],
            "url": ref["url"],
            "id": obj["id"],
            "phases": [
                p["phase_name"]
                for p in obj["kill_chain_phases"]
                if p["kill_chain_name"] == "mitre-attack"
            ],
            "links": [],
        }
for obj in active.values():
    if obj.get("relationship_type") not in ("uses", "detects", "mitigates"):
        continue
    source = active.get(obj["source_ref"])
    target = active.get(obj["target_ref"])
    if source and target and target["type"] == "attack-pattern":
        ref = source["external_references"][0]
        tech[target["external_references"][0]["external_id"]]["links"].append(
            [source["type"], ref["external_id"], source["name"], ref["url"]]
        )
Path("data/enterprise.json").write_text(
    json.dumps(
        {
            "version": "18.1",
            "license": "MITRE-LICENSE.txt",
            "tactics": tactics,
            "techniques": dict(sorted(tech.items())),
        },
        indent=1,
    )
    + "\n"
)
print(len(tech), len(tactics))
