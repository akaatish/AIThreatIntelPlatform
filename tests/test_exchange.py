import json
from unittest.mock import MagicMock, patch

import pytest
from streamlit.testing.v1 import AppTest

from cti.exchange import export_iocs, read_bundle
from cti.ioc import analyze
from cti.taxii import MEDIA, fetch_collection

URL = "https://feed.example/api/collections/demo/objects/"


def sample():
    return read_bundle(export_iocs(analyze("192.0.2.3 relay-1.example")))


def test_roundtrip():
    rows = analyze(
        "192.0.2.3 relay-1.example 2001:db8::1 https://portal-2.example/login "
        + " ".join("a" * n for n in (32, 40, 64, 128))
    )
    objects = read_bundle(export_iocs(rows))["objects"]
    assert len(objects) == 8
    for row, obj in zip(rows, objects):
        assert row["Indicator"] in obj["pattern"]
        assert obj["confidence"] == row["Confidence"]


@pytest.mark.parametrize(
    "bad",
    [{"pattern": "broken"}, {"spec_version": "2.0"}, {"id": "bad"}, {"created": None}],
)
def test_invalid(bad):
    doc = sample()
    doc["objects"][0].update(bad)
    with pytest.raises(ValueError):
        read_bundle(json.dumps(doc))


def response(data, status=200):
    r = MagicMock()
    r.__enter__.return_value = r
    r.status_code = status
    r.headers = {"Content-Type": MEDIA}
    r.iter_content.return_value = [json.dumps(data).encode()]
    return r


@patch("cti.taxii.requests.Session")
def test_pages(session):
    get = session.return_value.__enter__.return_value.get
    objects = sample()["objects"]
    get.side_effect = [
        response({"objects": objects[:1], "more": True, "next": "cursor"}),
        response({"objects": objects[1:]}),
    ]
    assert fetch_collection(URL)["objects"] == objects
    assert get.call_args.kwargs["params"]["next"] == "cursor"
    assert get.call_args.kwargs["allow_redirects"] is False
    assert get.call_args.kwargs["headers"]["Accept"] == MEDIA


@patch("cti.taxii.requests.Session")
def test_limits(session):
    get = session.return_value.__enter__.return_value.get
    get.side_effect = [
        response({}, 302),
        response({"more": True}),
        response("x" * 1000001),
        response({}),
    ]
    for _ in range(3):
        with pytest.raises(ValueError):
            fetch_collection(URL)
    assert fetch_collection(URL) is None
    with pytest.raises(ValueError):
        fetch_collection("http://feed.example/objects/")


def test_exchange_page(monkeypatch):
    monkeypatch.delenv("CTI_TAXII_OBJECTS_URL", raising=False)
    app = AppTest.from_file(
        "../pages/3_Intelligence_Exchange.py", default_timeout=20
    ).run()
    assert not app.exception and len(app.dataframe[0].value) == 3
    app.radio[0].set_value("STIX 2.1 upload").run()
    assert not app.exception
    app.radio[0].set_value("TAXII 2.1 collection").run()
    assert app.info and not app.exception
