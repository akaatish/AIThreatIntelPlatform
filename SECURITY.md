# Security boundaries

Use synthetic data or public sources with documented licensing and attribution.
Never commit secrets, confidential reports or private indicators. Keep future
credentials in Community Cloud Secrets or a local ignored .streamlit/secrets.toml.
Read only named settings through st.secrets and never display or log their values.

Treat future feeds and model outputs as untrusted input. Require schema validation,
allowlisted destinations, bounded tool execution and explicit human approval
for external actions. Keep secrets out of prompts and audit records.
Report vulnerabilities privately to the maintainer without sensitive details.
