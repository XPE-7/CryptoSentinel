"""
Fetches a source URL as clean text.

Three tiers, cheapest first:
  1. Plain requests + BeautifulSoup — free, instant, works for the
     server-rendered gov sites that make up most of sources.yaml.
  2. Playwright (a real, local headless Chromium) — free, handles
     JS-rendered pages and looks more like an actual browser than a
     bare requests call, so it clears some bot walls requests can't.
  3. Firecrawl — kept as a last-resort option if it's configured and
     still has quota, but nothing here depends on it being funded.
     (It was tier 1 originally; moved down once the free 500-credit
     allowance ran out — see the Sources page 402 errors from
     2026-08-22. Free-tier crawling shouldn't have a single point of
     failure that costs money to keep working.)
"""

import logging

import requests
from bs4 import BeautifulSoup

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


def _clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _fetch_with_requests(url: str) -> str:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    response.raise_for_status()

    cleaned = _clean_html(response.text)
    blocked_reason = _looks_blocked(cleaned)
    if blocked_reason:
        raise ScrapeError(f"requests fallback for {url} looks blocked: {blocked_reason}")
    return cleaned


def _fetch_with_playwright(url: str) -> str:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(user_agent=USER_AGENT)
            page.goto(url, timeout=30_000, wait_until="networkidle")
            html = page.content()
        finally:
            browser.close()

    cleaned = _clean_html(html)
    blocked_reason = _looks_blocked(cleaned)
    if blocked_reason:
        raise ScrapeError(f"Playwright result for {url} looks blocked: {blocked_reason}")
    return cleaned


def _fetch_with_firecrawl(url: str) -> str:
    from firecrawl import FirecrawlApp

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


def fetch(url: str) -> str:
    """
    Returns clean text content for a URL, trying the free options first.
    Raises ScrapeError only if every tier fails — callers should treat
    that as "this source is currently unreachable," not as an empty diff.
    """
    settings = get_settings()
    last_error: Exception | None = None

    try:
        return _fetch_with_requests(url)
    except Exception as exc:
        last_error = exc
        logger.info("requests fetch failed for %s (%s), trying Playwright", url, exc)

    try:
        return _fetch_with_playwright(url)
    except Exception as exc:
        last_error = exc
        logger.info("Playwright fetch failed for %s (%s)", url, exc)

    if settings.firecrawl_api_key:
        try:
            return _fetch_with_firecrawl(url)
        except Exception as exc:
            last_error = exc
            logger.warning("Firecrawl fetch failed for %s (%s)", url, exc)

    raise ScrapeError(f"all fetch methods failed for {url}: {last_error}")
