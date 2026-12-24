# AI Threat Intelligence Platform

[Open the live application](https://ai-threat-intel-platform.streamlit.app/)

Explore 120 synthetic indicators across three fictional campaigns in June 2025.
Filter the dashboard by time window, type, severity or campaign. Search matches
literal text in an indicator. Try Domain and relay- to see 40 unique domains
over the full month. Each daily sighting counts once in the timeline, while
the inventory and type chart count distinct indicators.

## Platform guide

The 10-page guide covers the architecture, local setup, all eight pages,
analyst approvals, evaluation, deployment and troubleshooting. It documents
release `081544c` and includes a checklist for verifying the hosted app.

[Read the PDF](docs/CTI-Guide.pdf) · [Download the editable Word guide](docs/CTI-Guide.docx?raw=true)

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

The M0 through M10 demo needs no credentials. The generator in
`cti/demo.py` uses a fixed seed, TEST-NET-1 (RFC 5737) and reserved
.example names (RFC 2606). Dashboard campaigns and severities are fictional. The separate Enterprise catalog contains published relationships.
Do not use these indicators for blocking or submit confidential data.

The Streamlit entry point renders the filtered observations in memory.
The Python module owns generation, filtering and aggregation.
The app also includes
a knowledge graph, cited RAG, LangGraph workflows,
approval-gated MCP tools and automated retrieval evaluation. By default no live feeds,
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

## M4 · MITRE ATT&CK® Enterprise

Open MITRE ATTACK, choose a synthetic campaign, inspect its evidence and
correct or approve each suggestion. The Enterprise matrix tab filters by
tactic, name or ID. Inspect a technique for group, campaign, software,
mitigation and detection strategy references. The chart counts technique
memberships, so a technique may appear under several tactics.

Review uses the most recent IOC Analysis text or parsed Intelligence Exchange
bundle in the current session. Direct STIX upload extracts active attack-pattern
references only, including MITRE extensions, without full bundle validation.
A declared reference alone cannot establish observed behavior. Four English
phrase rules in cti/attack.py are illustrative and can miss context or negation.
Use the synthetic examples to test them. IP addresses and hashes alone never
trigger mappings. Review up to 30 suggestions at once. Only approved items
enter the heatmap and Navigator 4.5 layer. The layer retains the highest
score per ID and excludes raw text. The separate evidence download includes
excerpts of up to 500 characters. Review before sharing. Save downloads
before switching sources or leaving the page as reviews are session-only.

### Catalog provenance

The offline index is a derived subset of the official
[Enterprise v18.1 STIX collection](https://github.com/mitre-attack/attack-stix-data/blob/master/enterprise-attack/enterprise-attack-18.1.json).
Download that file and run `python scripts/build_attack.py enterprise-attack-18.1.json`
from the repository root. The script verifies the pinned SHA-256 digest,
excludes deprecated and revoked entries and projects relationships into a
read-only index. No runtime feed requests or new dependencies are required.

© 2026 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.
Keep the [MITRE license and disclaimers](data/MITRE-LICENSE.txt) with redistributed catalog copies.

## M5 · Knowledge graph

Search by name or ID. Explore one to three hops or find an undirected shortest
path, then check the directed evidence table. The chart samples up to 24 nodes
across entity types. JSON exports contain the displayed graph and license.
Synthetic reports connect to the catalog only through the current synthetic
review on the ATT&CK page. A shared technique does not imply attribution.

## M6 · Cited local analyst

Try “Which mitigations are recommended for T1486?” or “192.0.2.3”.
An inverse-document-frequency index ranks the pinned reference and synthetic
records. The offline generator quotes up to four passages with numbered
sources. It can miss paraphrases and does not ingest visitor uploads.

## M7 · LangGraph workflow

Triage routes the first four distinct indicators to exact catalog lookup.
Questions without indicators use reference retrieval. A reporting node assembles
cited passages or abstains. These deterministic specialists have no shell,
arbitrary URL access or persistent memory. The execution trace shows the route.

## M8 · MCP approvals

Agent Workflow uses the Python MCP SDK in-process with two local read tools.
Choose investigate or technique, prepare the request and review its arguments.
Approval expires in two minutes. Editing arguments cancels it. Rejecting or
executing consumes it. The last 50 valid decisions stay in session memory
without query text. This single-user confirmation is not a separate reviewer
identity, tamper-proof audit log or OS sandbox. No network MCP server runs.

## M9 · Evaluation and model operations

Run the fixed offline suite from Evaluation or pytest. It checks first-source
selection, citation inclusion and abstention. These checks do not establish
semantic accuracy. Model selection is optional and off by default. On a
trusted local host only, set CTI_OLLAMA_MODEL to an installed local Ollama
model tag and restart. Use a local-only configuration with cloud forwarding
disabled. The approved model_select tool sends a question and up to four
reference passages to loopback. It accepts a single passage index or abstention.
Session metrics include model tag, prompt version, token counts and latency.
There is no paid inference integration. Local compute cost is unmeasured.
Keep the model setting unset on Community Cloud.

## M10 · Release validation

From the repository root, run `python -m pip check` and
`python -m scripts.smoke` after the test suite. The Linux smoke script
loads each page with Streamlit AppTest and prints wall time and process peak
memory. It neither publishes the app nor connects to a feed or model.
See [release checks and rollback](docs/deployment.md).
