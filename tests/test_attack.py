import json

import pytest
from streamlit.testing.v1 import AppTest

from cti.attack import SAMPLES, TACTICS, TECH, layer, references, suggest


def test_catalog():
    assert len(TECH) == 691 and len(TACTICS) == 14
    assert all(
        t["phases"] and set(t["phases"]) <= TACTICS.keys() for t in TECH.values()
    )
    assert {
        "intrusion-set",
        "malware",
        "tool",
        "course-of-action",
        "x-mitre-detection-strategy",
    } <= {link[0] for t in TECH.values() for link in t["links"]}
    assert all(suggest(s) for s in SAMPLES.values())


def test_evidence():
    assert not suggest("192.0.2.3 relay-1.example\nNo PowerShell execution")
    assert suggest("192.0.2.3\nPowerShell execution")[0][:2] == ("T1059.001", "Line 2")
    assert not layer("demo", [])["techniques"]
    assert layer("demo", [("T1486", 60), ("T1486", 90)])["techniques"] == [
        {"techniqueID": "T1486", "score": 90, "enabled": True}
    ]


def test_reference():
    code = "T1486"
    obj = {
        "type": "attack-pattern",
        "id": TECH[code]["id"],
        "name": TECH[code]["name"],
        "spec_version": "2.1",
        "external_references": [{"source_name": "mitre-attack", "external_id": code}],
    }
    doc = {"type": "bundle", "objects": [obj]}
    assert references(json.dumps(doc))[0][-1] == 90
    obj["revoked"] = True
    assert not references(json.dumps(doc))
    with pytest.raises(ValueError):
        references("[]")


def test_review():
    app = AppTest.from_file("../pages/4_MITRE_ATTACK.py", default_timeout=20).run()
    assert not app.exception and not app.get("download_button")
    app.checkbox[0].check().run()
    assert app.get("download_button") and not app.exception
    app.selectbox[1].select("T1486").run()
    assert not app.get("download_button") and not app.exception
    app.text_input[0].input("T1486").run()
    assert app.selectbox[-1].value == "T1486"
