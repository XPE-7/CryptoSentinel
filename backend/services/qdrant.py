"""
Qdrant access — two collections, as laid out in the build brief:

  regulatory_documents  one point per source, replaced on each change
  change_events         one point per detected change, used for the
                         contradiction search across jurisdictions

Nothing outside this file talks to the Qdrant client directly.
"""

import hashlib
import uuid

from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from config import get_settings
from services.embeddings import EMBEDDING_DIM, embed

REGULATORY_DOCUMENTS = "regulatory_documents"
CHANGE_EVENTS = "change_events"

_client: QdrantClient | None = None


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        settings = get_settings()
        _client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
    return _client


def ensure_collections() -> None:
    """Creates both collections if they don't already exist. Idempotent."""
    client = get_client()
    existing = {c.name for c in client.get_collections().collections}

    for name in (REGULATORY_DOCUMENTS, CHANGE_EVENTS):
        if name not in existing:
            client.create_collection(
                collection_name=name,
                vectors_config=qm.VectorParams(size=EMBEDDING_DIM, distance=qm.Distance.COSINE),
            )

    # Qdrant requires an explicit index on any field used in a filter.
    client.create_payload_index(REGULATORY_DOCUMENTS, "source_id", field_schema=qm.PayloadSchemaType.KEYWORD)
    client.create_payload_index(REGULATORY_DOCUMENTS, "is_latest", field_schema=qm.PayloadSchemaType.BOOL)
    client.create_payload_index(REGULATORY_DOCUMENTS, "content_hash", field_schema=qm.PayloadSchemaType.KEYWORD)
    client.create_payload_index(CHANGE_EVENTS, "jurisdiction", field_schema=qm.PayloadSchemaType.KEYWORD)
    client.create_payload_index(CHANGE_EVENTS, "source_id", field_schema=qm.PayloadSchemaType.KEYWORD)


def content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def get_previous(source_id: str) -> dict | None:
    """
    Returns the current-latest stored document for a source, or None if
    this source has never been scraped before. Used by crawler_node to
    know what to diff against.
    """
    client = get_client()
    results, _ = client.scroll(
        collection_name=REGULATORY_DOCUMENTS,
        scroll_filter=qm.Filter(
            must=[
                qm.FieldCondition(key="source_id", match=qm.MatchValue(value=source_id)),
                qm.FieldCondition(key="is_latest", match=qm.MatchValue(value=True)),
            ]
        ),
        limit=1,
        with_payload=True,
    )
    if not results:
        return None
    return results[0].payload


def upsert_document(
    source_id: str,
    jurisdiction: str,
    body: str,
    url: str,
    content: str,
    scraped_at: str,
) -> str:
    """
    Marks the previous latest version (if any) as no longer latest, then
    inserts the new one. Returns the new point's id (the content hash).
    """
    client = get_client()
    new_hash = content_hash(content)

    previous = get_previous(source_id)
    if previous:
        client.set_payload(
            collection_name=REGULATORY_DOCUMENTS,
            payload={"is_latest": False},
            points=qm.Filter(
                must=[qm.FieldCondition(key="content_hash", match=qm.MatchValue(value=previous["content_hash"]))]
            ),
        )

    vector = embed(content[:8000], input_type="document")
    # Qdrant point IDs must be an unsigned int or a UUID — the content
    # hash itself is neither, so we derive a stable UUID from it. The
    # real identifier for lookups is `content_hash` in the payload.
    point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, new_hash))
    client.upsert(
        collection_name=REGULATORY_DOCUMENTS,
        points=[
            qm.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "source_id": source_id,
                    "jurisdiction": jurisdiction,
                    "body": body,
                    "url": url,
                    "content": content,
                    "content_hash": new_hash,
                    "scraped_at": scraped_at,
                    "is_latest": True,
                },
            )
        ],
    )
    return new_hash


def upsert_change_event(
    source_id: str,
    jurisdiction: str,
    change_type: str,
    what_changed: str,
    briefing_id: str,
    detected_at: str,
) -> str:
    client = get_client()
    point_id = str(uuid.uuid4())
    vector = embed(what_changed, input_type="document")
    client.upsert(
        collection_name=CHANGE_EVENTS,
        points=[
            qm.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "source_id": source_id,
                    "jurisdiction": jurisdiction,
                    "change_type": change_type,
                    "what_changed": what_changed,
                    "briefing_id": briefing_id,
                    "detected_at": detected_at,
                },
            )
        ],
    )
    return point_id


def search_other_jurisdictions(query_text: str, exclude_jurisdiction: str, limit: int = 5) -> list[dict]:
    """
    Used by contradiction_node: finds past changes semantically similar
    to `query_text` from any jurisdiction other than the one that just
    changed.
    """
    client = get_client()
    vector = embed(query_text, input_type="query")
    results = client.search(
        collection_name=CHANGE_EVENTS,
        query_vector=vector,
        query_filter=qm.Filter(
            must_not=[qm.FieldCondition(key="jurisdiction", match=qm.MatchValue(value=exclude_jurisdiction))]
        ),
        limit=limit,
    )
    return [{"score": r.score, **r.payload} for r in results]
