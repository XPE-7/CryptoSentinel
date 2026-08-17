"""
Wraps whichever embedding model we're using so the rest of the codebase
never imports voyageai directly. Voyage AI's voyage-3 model produces
1024-dim vectors — that dimension is baked into the Qdrant collection
setup in services/qdrant.py, so if this model ever changes, that file
needs to change too.
"""

import time

import voyageai

from config import get_settings

EMBEDDING_DIM = 1024

# The free Voyage tier caps embeddings at 3 requests/minute until a
# payment method is on file (the free token allowance still applies
# either way). Rather than push that limit onto every caller, we retry
# with a backoff long enough to clear the per-minute window.
MAX_RETRIES = 3
BACKOFF_SECONDS = 25

_client: voyageai.Client | None = None


def get_client() -> voyageai.Client:
    global _client
    if _client is None:
        settings = get_settings()
        if not settings.voyage_api_key:
            raise RuntimeError("VOYAGE_API_KEY is not set in backend/.env")
        _client = voyageai.Client(api_key=settings.voyage_api_key)
    return _client


def embed(text: str, input_type: str = "document") -> list[float]:
    """
    input_type is "document" when embedding content to store, "query"
    when embedding a search string — Voyage tunes the vector differently
    for each and it measurably improves retrieval quality.
    """
    last_error: voyageai.error.RateLimitError | None = None
    for attempt in range(MAX_RETRIES):
        try:
            result = get_client().embed([text], model="voyage-3", input_type=input_type)
            return result.embeddings[0]
        except voyageai.error.RateLimitError as exc:
            last_error = exc
            if attempt < MAX_RETRIES - 1:
                time.sleep(BACKOFF_SECONDS)

    raise last_error
