"""
Fetches 5 real regulatory sources and stores the first snapshot of each
in Qdrant. This is the Phase 2 checkpoint from the build brief — proof
that the scraper produces usable content and the Qdrant write path works
against live sites, not just synthetic test data.

    cd backend
    python scripts/test_scraper.py
"""

import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import load_source_registry  # noqa: E402
from services.qdrant import ensure_collections, upsert_document  # noqa: E402
from services.scraper import ScrapeError, fetch  # noqa: E402

# A mix of plain HTML sites across 4 jurisdictions, all confirmed live.
TEST_SOURCE_IDS = ["in-rbi", "us-sec", "eu-esma", "us-cftc", "us-fincen"]

# The free Voyage AI tier caps embeddings at 3 requests/minute. Each
# upsert_document call makes exactly one embedding call, so we space
# them out rather than let the SDK's own retry loop eat the wait.
SECONDS_BETWEEN_SOURCES = 22


def safe_preview(text: str, length: int = 120) -> str:
    """Repr'd and ASCII-safe so it never crashes a Windows console on emoji."""
    return repr(text[:length])[1:-1].encode("ascii", errors="backslashreplace").decode("ascii")


def main() -> None:
    ensure_collections()
    registry = {s["id"]: s for s in load_source_registry()}

    ok, failed = 0, 0
    for i, source_id in enumerate(TEST_SOURCE_IDS):
        if i > 0:
            time.sleep(SECONDS_BETWEEN_SOURCES)

        source = registry[source_id]
        print(f"\n[{source_id}] fetching {source['url']}")
        try:
            content = fetch(source["url"])
            print(f"  got {len(content)} chars, first 120: {safe_preview(content)}")

            content_hash = upsert_document(
                source_id=source_id,
                jurisdiction=source["jurisdiction"],
                body=source["regulator_body"],
                url=source["url"],
                content=content,
                scraped_at=datetime.now(timezone.utc).isoformat(),
            )
            print(f"  stored in Qdrant, hash={content_hash[:12]}...")
            ok += 1
        except ScrapeError as exc:
            print(f"  FAILED: {exc}")
            failed += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  FAILED (unexpected): {exc}")
            failed += 1

    print(f"\n{ok}/{len(TEST_SOURCE_IDS)} sources fetched and stored successfully.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
