import pytest
from streamlit.testing.v1 import AppTest

from cti.gateway import decide, propose


def test_decision():
    with pytest.raises(ValueError):
        propose("unknown", "x")
    req = propose("technique", "T1486")
    state = {"pending": req}
    assert decide(state, req.token, True)["name"] == "Data Encrypted for Impact"
    with pytest.raises(PermissionError):
        decide(state, req.token, True)
    assert decide({"pending": req}, req.token, False) is None
    with pytest.raises(PermissionError):
        decide({"pending": req}, "changed", True)


def test_approval_app():
    app = AppTest.from_file("../pages/7_Agent_Workflow.py", default_timeout=30).run()
    app.button[0].click().run()
    app.button[1].click().run()
    assert (
        not app.exception
        and app.text
        and app.session_state["audit"][0]["status"] == "completed"
    )


def test_expired(monkeypatch):
    req = propose("investigate", "T1486")
    monkeypatch.setattr("cti.gateway.monotonic", lambda: req.expires + 1)
    with pytest.raises(PermissionError):
        decide({"pending": req}, req.token, True)


def test_reject_app():
    app = AppTest.from_file("../pages/7_Agent_Workflow.py", default_timeout=30).run()
    app.button[0].click().run()
    app.button[2].click().run()
    assert app.info and not app.exception
    assert app.session_state["audit"] == [{"tool": "investigate", "status": "denied"}]
