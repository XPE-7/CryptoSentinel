import sys
import time
from pathlib import Path

sys.stdout.reconfigure(errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import load_source_registry  # noqa: E402
from agents.graph import run_pipeline  # noqa: E402

sources = load_source_registry()
for i, source in enumerate(sources):
    if i > 0:
        time.sleep(8)
    try:
        result = run_pipeline(source)
        print(f"{source['id']:12s} status={result.get('status')}")
    except Exception as exc:  # noqa: BLE001
        print(f"{source['id']:12s} FAILED: {exc}")
