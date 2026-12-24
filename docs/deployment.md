# Streamlit Community Cloud

Deploy only after owner approval. In Community Cloud, select the GitHub
repository akaatish/AIThreatIntelPlatform, the approved branch and the root
entry point `streamlit_app.py`. Choose Python 3.12 in Advanced settings.
Community Cloud installs the root requirements.txt. Leave Secrets empty.

After launch, confirm that the initial dashboard shows 120 indicators,
that a seven-day selection updates the counts and that clearing filters
restores the full month. Check build logs if package installation fails.
The demo regenerates in memory after a restart and needs no persistent volume.

Changes to a connected branch may trigger a redeploy. Keep development on
separate branches and review changes before updating a deployed branch.

## Release checks and rollback

1. Record the candidate commit and last known good commit. Review the diff,
   license notices and CI results. Keep the default demo free of secrets.
2. In a clean Python 3.12 virtual environment install only requirements.txt.
   Run `python -m pip check` and `python -m scripts.smoke` on Linux.
3. Start Streamlit locally, check /_stcore/health, and stop the server after
   testing. Check all eight pages, including an approval rejection, an
   approved local lookup, a graph path and seven evaluation cases.
4. Verify CTI_TAXII_OBJECTS_URL and CTI_OLLAMA_MODEL are unset. Cloud
   deployments should use demo mode. Do not enable tracing or forward user
   reports. Do not expose confidential data on a shared demo.
5. Obtain explicit approval separately for merge and deployment. After
   deployment verify actual cold starts, peak memory and concurrent sessions.
   A local smoke pass is not a hosted capacity measurement.
6. If errors or memory pressure appear, record sanitized diagnostics and
   request approval to restore the last known good revision. Re-run checks
   on the proposed rollback before applying it. Sessions are disposable.

The graph loads one offline catalog and bounds displayed neighborhoods.
The app uses no persistent database. Model integration, live TAXII and
external Navigator interoperability require separate end-to-end tests
before relying on them. Public deployment is unsuitable for privileged
actions without authenticated authorization and durable audit controls.
