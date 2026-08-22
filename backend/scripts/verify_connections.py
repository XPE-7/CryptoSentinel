"""
Checks that every external service CryptoSentinel depends on is reachable
with the credentials in .env. Run this after filling in .env and again
any time a key changes.

    cd backend
    python scripts/verify_connections.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import get_settings  # noqa: E402


def check_qdrant(settings) -> None:
    from qdrant_client import QdrantClient

    client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
    client.get_collections()


def check_postgres(settings) -> None:
    from sqlalchemy import create_engine, text

    engine = create_engine(settings.database_url)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))


def check_gemini(settings) -> None:
    from services.llm import complete

    reply = complete(
        system="Reply with exactly one word.",
        user="Say 'ok'.",
        model=settings.gemini_fast_model,
        max_tokens=5,
    )
    if not reply or not reply.strip():
        raise RuntimeError("Gemini returned an empty reply")


def check_firecrawl(settings) -> str | None:
    """
    Optional, not required: the scraper's primary paths (requests,
    then a local headless-Chromium Playwright fetch) are both free and
    don't touch Firecrawl at all. This only matters if you want it as
    a last-resort fallback on top of those.
    """
    if not settings.firecrawl_api_key:
        return "not configured — scraper works fine without it (see services/scraper.py)"

    from firecrawl import FirecrawlApp

    # Constructing the client only validates the key format, not quota.
    FirecrawlApp(api_key=settings.firecrawl_api_key)
    return None


def check_langfuse(settings) -> None:
    from langfuse import Langfuse

    client = Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
    )
    if not client.auth_check():
        raise RuntimeError("Langfuse auth check failed")


CHECKS = [
    ("Qdrant", check_qdrant),
    ("Postgres", check_postgres),
    ("Gemini", check_gemini),
    ("Firecrawl", check_firecrawl),
    ("Langfuse", check_langfuse),
]


def main() -> None:
    settings = get_settings()
    failures = []

    for name, check in CHECKS:
        try:
            note = check(settings)
            if note:
                print(f"  [SKIP] {name}: {note}")
            else:
                print(f"  [OK]   {name}")
        except Exception as exc:  # noqa: BLE001 - we want to report and continue
            failures.append(name)
            print(f"  [FAIL] {name}: {exc}")

    print()
    if failures:
        print(f"{len(failures)} connection(s) failed: {', '.join(failures)}")
        sys.exit(1)

    print("All connections OK")


if __name__ == "__main__":
    main()
