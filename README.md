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

The M0 through M3 demo needs no credentials. The generator in
`cti/demo.py` uses a fixed seed, TEST-NET-1 (RFC 5737) and reserved
.example names (RFC 2606). All campaigns and severities are fictional.
Do not use these indicators for blocking or submit confidential data.

The Streamlit entry point renders the filtered observations in memory.
The Python module owns generation, filtering and aggregation.
Planned work includes
MITRE ATT&CK, a knowledge graph, cited RAG, LangGraph workflows,
approval-gated MCP tools and automated LLM evaluation. By default no live feeds,
model calls or autonomous actions are enabled.

See [Community Cloud setup](docs/deployment.md) and [security guidance](SECURITY.md).

## M2 · IOC analysis

Open **IOC Analysis** in the sidebar. The editable synthetic sample produces
five unique indicators, six mentions and three matches against the full June
catalog, independent of dashboard filters. Use only synthetic or appropriately
licensed public reports without sensitive details. The limit is 50,000 characters.

The parser recognizes IPv4, IPv6, ASCII domains, HTTP(S) URLs and hexadecimal
MD5, SHA-1, SHA-256 and SHA-512 candidates. It handles common defanging
(`[.]`, `[:]`, `hxxp`), compresses IPv6 and preserves URL path case.
URLs count as one indicator. Userinfo URLs are skipped. Query strings,
fragments and default ports are removed, so distinct URLs may collapse.
Parsing is heuristic and can mistake filenames or hex strings for indicators.

CSV and JSON contain normalized results and one-based report line numbers.
Confidence starts at 50 for format validation. An exact synthetic match adds
30 and mentions on multiple lines add 10. This illustrative score does not
estimate maliciousness. Only catalog matches receive campaign and severity.
No DNS requests, URL visits, external enrichment or report storage are used.

## M3 · STIX and TAXII 2.1

In IOC Analysis, download STIX 2.1 and open Intelligence Exchange to upload
the JSON. A built-in sample works offline. Each export creates fresh Indicator
IDs with equality patterns and the M2 evidence score. Treat these as unverified
candidates. Review before sharing and preserve source licensing.

Imports use the Python stix2 parser and application checks, not full OASIS
conformance certification. Supply UTF-8 JSON bundles up to 1 MB with 1–200
standard objects, explicit 2.1 versions and IDs, and patterns up to 4096
characters. Custom objects are unsupported. Review the table and original
fields in the JSON viewer before downloading.

### Optional public TAXII collection

An operator may set CTI_TAXII_OBJECTS_URL in the server environment or as
a root-level Streamlit secret to one reviewed HTTPS endpoint ending in
/collections/{collection-id}/objects/. Use a public collection whose license
allows display and redistribution. Verify its host, DNS and egress policy.
Never use visitor input, credentials or query parameters for this setting.

Select TAXII and click Read approved collection. The requests-based client
uses GET only, TLS verification, no redirects and TAXII 2.1 content negotiation.
It follows next tokens for up to five pages with 50 objects requested per page.
Oversized or incomplete results fail without a partial download. Results stay
in session memory and can be downloaded as a new STIX bundle. Discovery,
authentication and publishing are outside this connector's scope.
