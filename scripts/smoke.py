"""Exercise all pages without a listener, model, external feed or deployment."""

import os
import resource
from pathlib import Path
from time import perf_counter

from streamlit.testing.v1 import AppTest

for key in ("CTI_OLLAMA_MODEL", "CTI_TAXII_OBJECTS_URL"):
    os.environ.pop(key, None)
root = Path(__file__).resolve().parents[1]
for path in [root / "streamlit_app.py", *sorted((root / "pages").glob("*.py"))]:
    start = perf_counter()
    app = AppTest.from_file(str(path), default_timeout=45).run()
    if app.exception or app.error:
        raise RuntimeError(f"Page failed: {path.name}")
    print(path.name, round(perf_counter() - start, 2), "seconds")
print("Peak RSS (Linux KiB)", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
