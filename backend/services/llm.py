"""
Thin wrapper around the Gemini chat completions API.

Every agent node calls through here rather than instantiating its own
client. That gives us one place to change providers, one place to log
usage, and one place to handle the "model replied with prose around the
JSON" problem that every model does occasionally.

We talk to Gemini through its OpenAI-compatible endpoint
(generativelanguage.googleapis.com/v1beta/openai/) rather than the
google-genai SDK, so this file's shape barely changed when we moved off
Cerebras — same request/response structure, just a different base_url
and key. Was Cerebras until its free credits ran out on 2026-08-22;
Gemini's free tier is a recurring per-day/per-minute quota rather than a
one-time credit pool, so it doesn't have the same dead-end.
"""

import json
import re
import time

from openai import OpenAI, RateLimitError

from config import get_settings

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        settings = get_settings()
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not set in backend/.env")
        _client = OpenAI(api_key=settings.gemini_api_key, base_url=GEMINI_BASE_URL)
    return _client


def _extract_json(raw: str) -> dict:
    """Pull the JSON object out of a model reply, tolerating stray prose."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in model output: {raw[:200]}")
    return json.loads(match.group(0))


MAX_RETRIES = 4
BASE_BACKOFF_SECONDS = 5


def complete(
    system: str,
    user: str,
    model: str,
    temperature: float = 0.2,
    max_tokens: int = 2000,
) -> str:
    """
    Plain text completion. Gemini's free tier occasionally returns 429
    under load — that's not a real failure, so we back off and retry a
    few times before giving up.
    """
    kwargs = dict(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    # Gemini's non-lite models spend part of max_tokens on hidden
    # "thinking" tokens before ever writing output — verified directly:
    # with this off, max_tokens=5 returned the actual word; with it on
    # (the default), the same call burned ~100 tokens on thinking and
    # returned nothing. Our prompts already do the reasoning via explicit
    # gates, so we don't want that budget silently eating into (and
    # truncating) our JSON output. "-lite" models have no thinking mode
    # at all and reject this argument outright, so only send it to the
    # ones that understand it.
    if "lite" not in model:
        kwargs["extra_body"] = {"reasoning_effort": "none"}

    last_error: RateLimitError | None = None
    for attempt in range(MAX_RETRIES):
        try:
            response = get_client().chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except RateLimitError as exc:
            last_error = exc
            if attempt < MAX_RETRIES - 1:
                time.sleep(BASE_BACKOFF_SECONDS * (attempt + 1))

    raise last_error


def complete_json(
    system: str,
    user: str,
    model: str,
    temperature: float = 0.2,
    max_tokens: int = 2000,
) -> dict:
    """
    Completion where the system prompt instructs the model to reply with
    a single JSON object. Gemini doesn't guarantee structured output
    through the OpenAI-compatible endpoint, so we ask firmly and parse
    defensively.
    """
    raw = complete(system=system, user=user, model=model, temperature=temperature, max_tokens=max_tokens)
    return _extract_json(raw)
