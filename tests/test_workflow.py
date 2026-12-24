import pytest

from cti.workflow import run


def test_routes():
    assert run("192.0.2.3")["trace"] == ["triage", "indicator", "report"]
    assert run("T1486")["trace"] == ["triage", "reference", "report"]
    assert not run("192.0.2.254")["hits"]
    with pytest.raises(ValueError):
        run("x" * 501)
