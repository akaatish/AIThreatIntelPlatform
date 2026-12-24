import json
from unittest.mock import patch

import pytest

from cti.evaluation import evaluate, rank


def test_regression():
    assert all(row["Pass"] for row in evaluate())


@patch("cti.evaluation.MODEL", "fixture")
@patch("cti.evaluation.requests.Session")
def test_bound_model(session):
    response = session.return_value.__enter__.return_value.post.return_value.__enter__.return_value
    response.status_code = 200
    response.raw.read.return_value = json.dumps(
        {"response": '{"choice":1}', "eval_count": 4}
    ).encode()
    result = rank("T1486")
    assert len(result["hits"]) == 1 and result["metrics"]["output_tokens"] == 4
    response.raw.read.return_value = json.dumps({"response": '{"choice":99}'}).encode()
    with pytest.raises(ValueError):
        rank("T1486")


def test_page():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../pages/8_Evaluation.py", default_timeout=30).run()
    app.button[0].click().run()
    assert not app.exception and app.metric[0].value == "7 / 7"
