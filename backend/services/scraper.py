"""
Fetches a source URL as clean markdown/text.

Firecrawl handles the hard cases — JS-rendered pages, anti-bot walls,
messy government site markup — and hands back markdown directly. If
Firecrawl fails or isn't configured, we fall back to a plain requests +
BeautifulSoup fetch. That fallback won't render JavaScript, but most of
the regulator sites in sources.yaml are plain server-rendered HTML, so
it's a reasonable safety net rather than a second-class citizen.
"""

import logging

import requests
from bs4 import BeautifulSoup
from firecrawl import FirecrawlApp

from config import get_settings

logger = logging.getLogger(__name__)

USER_AGENT = "CryptoSentinelBot/1.0 (+https://github.com/; regulatory monitoring research tool)"


class ScrapeError(Exception):
    pass


# Minimum content length below which a "successful" fetch is almost
# certainly a WAF block page, a maintenance page, or a 404 in disguise
# rather than real regulatory text.
MIN_CONTENT_LENGTH = 300

# Phrases seen on the block/error pages government and regulator sites
# serve instead of real content. Checked case-insensitively.
BLOCK_SIGNATURES = [
    "request rejected",
    "access denied",
    "are you a robot",
    "captcha",
    "page not found",
    "404 not found",
    "under maintenance",
    "site is currently unavailable",
]


def _looks_blocked(content: str) -> str | None:
    """Returns a reason string if content looks like a block/error page, else None."""
    if len(content) < MIN_CONTENT_LENGTH:
        return f"content is only {len(content)} chars, below the {MIN_CONTENT_LENGTH} minimum"

    lowered = content.lower()
    for signature in BLOCK_SIGNATURES:
        if signature in lowered:
            return f"content contains block/error signature: {signature!r}"

    return None


def _fetch_with_firecrawl(url: str) -> str:
    settings = get_settings()
    app = FirecrawlApp(api_key=settings.firecrawl_api_key)
    result = app.scrape_url(url, params={"formats": ["markdown"]})
    markdown = result.get("markdown") if isinstance(result, dict) else getattr(result, "markdown", None)
    if not markdown or not markdown.strip():
        raise ScrapeError(f"Firecrawl returned empty content for {url}")

    markdown = markdown.strip()
    blocked_reason = _looks_blocked(markdown)
    if blocked_reason:
        raise ScrapeError(f"Firecrawl result for {url} looks blocked: {blocked_reason}")
    return markdown


def _fetch_with_requests(url: str) -> str:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)

    blocked_reason = _looks_blocked(cleaned)
    if blocked_reason:
        raise ScrapeError(f"requests fallback for {url} looks blocked: {blocked_reason}")
    return cleaned


def fetch(url: str) -> str:
    """
    Returns clean text content for a URL. Tries Firecrawl first, falls
    back to requests + BeautifulSoup if Firecrawl fails or comes back
    looking like a block/maintenance/404 page. Raises ScrapeError if
    both paths fail — callers should treat that as "this source is
    currently unreachable," not as an empty diff.
    """
    try:
        return _fetch_with_firecrawl(url)
    except Exception as exc:
        logger.warning("Firecrawl failed for %s (%s), falling back to requests", url, exc)
        return _fetch_with_requests(url)
