# AI Threat Intelligence Platform

Explore 120 synthetic indicators across three fictional campaigns in June 2025.
Filter the dashboard by time window, type, severity or campaign. Search matches
literal text in an indicator. Try Domain and relay- to see 40 unique domains
over the full month. Each daily sighting counts once in the timeline, while
the inventory and type chart count distinct indicators.

## Run locally

Use Python 3.12 from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m streamlit run streamlit_app.py
```

## Verify changes

```sh
ruff check .
ruff format --check .
python -m pytest -q
```

GitHub Actions runs these checks on pushes and pull requests.

## Data and scope

The M0 and M1 demo needs no credentials. The generator in
`cti/demo.py` uses a fixed seed, TEST-NET-1 (RFC 5737) and reserved
.example names (RFC 2606). All campaigns and severities are fictional.
Do not use these indicators for blocking or submit confidential data.

The Streamlit entry point renders the filtered observations in memory.
The Python module owns generation, filtering and aggregation.
Planned work includes IOC extraction and enrichment, STIX/TAXII 2.1,
MITRE ATT&CK, a knowledge graph, cited RAG, LangGraph workflows,
approval-gated MCP tools and automated LLM evaluation. No live feeds,
model calls or autonomous actions are enabled.

See [Community Cloud setup](docs/deployment.md) and [security guidance](SECURITY.md).
