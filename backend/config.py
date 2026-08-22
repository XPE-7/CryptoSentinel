"""
App settings, loaded from environment variables (or a local .env file).

Nothing here is required to boot the app in dev mode with no keys set —
individual services check for their own keys and raise a clear error only
when something actually tries to use them. This keeps `GET /api/health`
working even before any account has been created.
"""

from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# pydantic-settings reads .env into our own Settings object below, but a
# couple of SDKs (Langfuse, notably) read credentials straight out of
# os.environ instead of taking them as constructor arguments. Loading
# .env here too means both styles see the same values.
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "development"
    cors_origins: str = "http://localhost:3000"

    qdrant_url: str = ""
    qdrant_api_key: str = ""

    database_url: str = ""

    gemini_api_key: str = ""
    # Both roles point at the same model on purpose. gemini-3.5-flash's
    # free tier caps at 20 requests *per day* project-wide — a single
    # pass over 21 sources blows through that on diff calls alone, since
    # diff runs on every crawl regardless of whether anything changed.
    # gemini-3.5-flash-lite's cap is 15 requests *per minute* instead, a
    # recurring quota that resets constantly rather than a hard daily
    # ceiling, and it matched flash exactly on the diff test suite
    # (4/5 both, same case missed) — so there's no quality tradeoff for
    # using it everywhere. See services/llm.py for the Cerebras history.
    gemini_reasoning_model: str = "gemini-3.5-flash-lite"
    gemini_fast_model: str = "gemini-3.5-flash-lite"

    firecrawl_api_key: str = ""

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    voyage_api_key: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def sources_yaml_path(self) -> Path:
        return BASE_DIR / "data" / "sources.yaml"

    @property
    def events_yaml_path(self) -> Path:
        return BASE_DIR / "data" / "events.yaml"


@lru_cache
def get_settings() -> Settings:
    return Settings()


def load_source_registry() -> list[dict]:
    """
    Reads backend/data/sources.yaml and returns the list of source dicts.
    This is the single place that knows the file's shape — anything that
    needs the registry (the DB sync on startup, the scheduler, tests)
    calls this instead of parsing YAML itself.
    """
    settings = get_settings()
    with open(settings.sources_yaml_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return raw["sources"]


def load_event_seed() -> list[dict]:
    """Reads backend/data/events.yaml — the seed events for the calendar page."""
    settings = get_settings()
    with open(settings.events_yaml_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return raw["events"]
