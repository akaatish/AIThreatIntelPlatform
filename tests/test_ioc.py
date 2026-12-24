import csv
import io
import json

import pytest
from streamlit.testing.v1 import AppTest

from cti.ioc import LIMIT, analyze, exports, extract


def test_evidence():
    rows = analyze(
        "RELAY-1[.]example relay-1.example\nrelay-1.example\nunknown.example"
    )
    assert len(rows) == 2
    assert rows[0]["Lines"] == "1, 2"
    assert rows[0]["Mentions"] == 3
    assert rows[0]["Confidence"] == 90
    assert rows[1]["Confidence"] == 50
    assert rows[1]["Severity"] == "Unknown"


def test_addresses():
    assert extract("192[.]0.2.3:80 2001:0db8::1 [2001:db8::1]") == {
        ("IPv4", "192.0.2.3"): [1],
        ("IPv6", "2001:db8::1"): [1, 1],
    }


def test_urls():
    assert extract(
        "hxxps[:]//Portal-2[.]example:443/Login?q=1#abc https://portal-2.example/Login"
    ) == {("URL", "https://portal-2.example/Login"): [1, 1]}
    assert not extract("https://user@relay-1.example/path https://test.example:99999")


@pytest.mark.parametrize(
    "size,label", [(32, "MD5"), (40, "SHA-1"), (64, "SHA-256"), (128, "SHA-512")]
)
def test_hash(size, label):
    assert extract("A" * size) == {(label, "a" * size): [1]}


def test_bad_input():
    assert not extract("999.0.2.1 invalid..example -bad.example 2001:::1 " + "a" * 65)
    with pytest.raises(ValueError):
        extract("a" * (LIMIT + 1))


def test_page():
    app = AppTest.from_file("../pages/2_IOC_Analysis.py", default_timeout=20).run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["5", "6", "3"]
    assert len(app.get("download_button")) == 3
    app.text_area[0].input("nothing").run()
    assert app.info and not app.exception and not app.get("download_button")


def test_exports():
    rows = analyze(
        "https://user@relay-1.example/ https://portal-2.example/login?omit=1#hidden\nhttps://portal-2.example/login"
    )
    text, document = exports(rows)
    assert json.loads(document) == rows
    parsed = list(csv.DictReader(io.StringIO(text)))
    assert parsed == [{k: str(v) for k, v in rows[0].items()}]
    assert parsed[0]["Indicator"] == "https://portal-2.example/login"
    assert parsed[0]["Lines"] == "1, 2"
