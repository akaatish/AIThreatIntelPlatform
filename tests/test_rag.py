from streamlit.testing.v1 import AppTest

from cti.rag import answer, retrieve


def test_retrieval():
    hits = retrieve("Which mitigations are recommended for T1486?")
    assert hits[0]["id"] == "T1486 Mitigations"
    assert all(d["text"] in answer(hits) for d in hits)
    assert "synthetic campaign" in answer(retrieve("192.0.2.3"))
    assert not retrieve("Which mitigations for T9999?")
    assert not retrieve("")


def test_analyst():
    app = AppTest.from_file("../pages/6_AI_Analyst.py", default_timeout=20).run()
    assert not app.exception and "[1]" in app.text[0].value
