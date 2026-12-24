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
