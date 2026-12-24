from streamlit.testing.v1 import AppTest

from cti.demo import observations, select, summarize


def test_reserved_data():
    data = observations()
    assert data.equals(observations())
    assert data.Indicator.str.match(
        r"^(192\.0\.2\.\d+|(relay-\d+\.example|https://portal-\d+\.example/login))$"
    ).all()
    assert len(summarize(data)) == 120


def test_intersection():
    data = observations()
    row = data.loc[data.Date == data.Date.max()].iloc[0]
    hits = select(
        data, 7, row.Type, [row.Severity], row.Campaign, row.Indicator.upper()
    )
    assert not hits.empty
    assert hits.Date.min().day >= 24
    for key in ["Type", "Severity", "Campaign"]:
        assert set(hits[key]) == {row[key]}
    assert summarize(hits).Sightings.sum() == len(hits)


def test_dashboard():
    app = AppTest.from_file("../streamlit_app.py", default_timeout=20).run()
    assert not app.exception
    assert app.metric[0].value == "120"
    assert len(app.get("plotly_chart")) == 2
    app.selectbox[1].select("Domain").run()
    assert app.metric[0].value == "40"
    assert len(app.dataframe[0].value) == 40
    app.text_input[0].input(".*").run()
    assert app.info and not app.metric and not app.exception
