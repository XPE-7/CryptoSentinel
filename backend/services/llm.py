"""
Thin wrapper around the Cerebras chat completions API.

Every agent node calls through here rather than instantiating its own
client. That gives us one place to change providers, one place to log
usage, and one place to handle the "model replied with prose around the
JSON" problem that every open-weight model does occasionally.
"""

import json
import re
import time

from cerebras.cloud.sdk import Cerebras, RateLimitError

from config import get_settings

_client: Cerebras | None = None


def get_client() -> Cerebras:
    global _client
    if _client is None:
        settings = get_settings()
        if not settings.cerebras_api_key:
            raise RuntimeError("CEREBRAS_API_KEY is not set in backend/.env")
        _client = Cerebras(api_key=settings.cerebras_api_key)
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
    Plain text completion. Cerebras's shared capacity occasionally
    returns 429 "queue_exceeded" under load — that's not a real failure,
    so we back off and retry a few times before giving up.
    """
    last_error: RateLimitError | None = None
    for attempt in range(MAX_RETRIES):
        try:
            response = get_client().chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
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
    a single JSON object. Cerebras models don't have Anthropic-style
    guaranteed structured output, so we ask firmly and parse defensively.
    """
    raw = complete(system=system, user=user, model=model, temperature=temperature, max_tokens=max_tokens)
    return _extract_json(raw)
