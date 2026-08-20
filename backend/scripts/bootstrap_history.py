"""
Pulls ~24 months of historical snapshots for the 6 highest-value sources
from the Wayback Machine, runs each adjacent pair through the diff/
impact/contradiction pipeline, and populates the database with real
historical change data instead of starting from an empty feed.

This is a manual, developer-run step (see the build brief's Stop 2) —
it takes a while and makes a real number of LLM calls, so it's not
something that should run silently as part of an automated flow.

    cd backend
    python scripts/bootstrap_history.py

Options:
    --sources in-fiu,us-sec     only bootstrap these source ids
    --months 24                 how far back to look (default 24)
    --interval-days 45          spacing between snapshots (default 45)
"""

import argparse
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup

sys.stdout.reconfigure(errors="replace", line_buffering=True)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import load_source_registry  # noqa: E402
from agents.graph import run_pipeline_from_content  # noqa: E402

# The highest-change-velocity sources, per sources.yaml's own comments —
# these are the ones worth spending bootstrap budget on.
DEFAULT_SOURCE_IDS = ["in-fiu", "in-sebi", "in-rbi", "in-mof", "us-sec", "eu-esma"]

CDX_API = "http://web.archive.org/cdx/search/cdx"
USER_AGENT = "CryptoSentinelBot/1.0 (regulatory monitoring research tool; historical bootstrap)"


def fetch_snapshot_timestamps(url: str, months_back: int, interval_days: int) -> list[str]:
    """
    Returns a list of YYYYMMDDhhmmss timestamps, roughly interval_days
    apart, going back months_back.

    Deliberately doesn't filter by status code, for two reasons: asking
    the CDX API to filter server-side (filter=statuscode:200) is
    dramatically slower and times out on some URLs, and a "301" capture
    here just means archive.org recorded a redirect at that instant —
    requests.get() follows it to the real archived page just fine when
    we actually fetch the snapshot. Anything genuinely broken gets
    caught and skipped in fetch_snapshot_content's caller instead.
    """
    from_date = (datetime.now() - timedelta(days=months_back * 30)).strftime("%Y%m%d")
    params = {
        "url": url,
        "from": from_date,
        "output": "json",
        "fl": "timestamp",
    }

    # archive.org's CDX API is a free public service and noticeably
    # flaky under repeated queries — worth a couple of retries with a
    # generous timeout rather than treating a stall as "no history".
    # A 200 OK with an empty/malformed body counts as a failure too:
    # that's a real thing archive.org does under load, and resp.json()
    # needs to happen inside the retry loop or a bad body here crashes
    # the whole batch instead of just this one source.
    rows = None
    for attempt in range(3):
        try:
            resp = requests.get(CDX_API, params=params, headers={"User-Agent": USER_AGENT}, timeout=60)
            resp.raise_for_status()
            rows = resp.json()
            break
        except (requests.exceptions.RequestException, ValueError) as exc:
            if attempt == 2:
                raise
            print(f"  CDX API request failed ({exc}), retrying...")
            time.sleep(10)
    if len(rows) <= 1:
        return []

    timestamps = [r[0] for r in rows[1:]]  # first row is the header

    # Thin the list out to roughly one snapshot per interval_days.
    selected = []
    last_kept = None
    for ts in timestamps:
        dt = datetime.strptime(ts, "%Y%m%d%H%M%S")
        if last_kept is None or (dt - last_kept).days >= interval_days:
            selected.append(ts)
            last_kept = dt
    return selected


def fetch_snapshot_content(url: str, timestamp: str) -> str:
    archive_url = f"http://web.archive.org/web/{timestamp}/{url}"

    resp = None
    for attempt in range(3):
        try:
            resp = requests.get(archive_url, headers={"User-Agent": USER_AGENT}, timeout=60)
            resp.raise_for_status()
            break
        except requests.exceptions.RequestException:
            if attempt == 2:
                raise
            time.sleep(10)

    soup = BeautifulSoup(resp.text, "html.parser")
    # Strip the Wayback Machine's own injected toolbar/banner along with
    # the usual noise, so we're diffing the source page, not archive.org.
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript"]):
        tag.decompose()
    banner = soup.find(id="wm-ipp-base")
    if banner:
        banner.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def bootstrap_source(source: dict, months_back: int, interval_days: int) -> int:
    print(f"\n{'=' * 60}\n{source['id']} — {source['url']}\n{'=' * 60}")

    timestamps = fetch_snapshot_timestamps(source["url"], months_back, interval_days)
    print(f"  found {len(timestamps)} snapshots")
    if len(timestamps) < 2:
        print("  not enough snapshots to diff — skipping")
        return 0

    changes_found = 0
    previous_content = None
    for i, ts in enumerate(timestamps):
        try:
            content = fetch_snapshot_content(source["url"], ts)
        except Exception as exc:  # noqa: BLE001
            print(f"  [{i + 1}/{len(timestamps)}] {ts}: failed to fetch ({exc}), skipping")
            continue

        if previous_content is not None and content != previous_content:
            print(f"  [{i + 1}/{len(timestamps)}] {ts}: content differs from previous snapshot, running pipeline...")
            try:
                result = run_pipeline_from_content(source, previous_content, content)
                if result["has_changed"]:
                    changes_found += 1
                    print(f"    -> real change found: {result['diff'].change_type} — {result['diff'].what_changed}")
                else:
                    print("    -> cosmetic difference, ignored")
            except Exception as exc:  # noqa: BLE001
                print(f"    -> pipeline failed: {exc}")
        else:
            print(f"  [{i + 1}/{len(timestamps)}] {ts}: no difference")

        previous_content = content
        time.sleep(1)  # be polite to archive.org

    return changes_found


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", type=str, default=",".join(DEFAULT_SOURCE_IDS))
    parser.add_argument("--months", type=int, default=24)
    parser.add_argument("--interval-days", type=int, default=45)
    args = parser.parse_args()

    requested_ids = [s.strip() for s in args.sources.split(",") if s.strip()]
    registry = {s["id"]: s for s in load_source_registry()}

    total_changes = 0
    failed_sources = []
    for source_id in requested_ids:
        if source_id not in registry:
            print(f"unknown source id: {source_id}, skipping")
            continue
        try:
            total_changes += bootstrap_source(registry[source_id], args.months, args.interval_days)
        except Exception as exc:  # noqa: BLE001
            # One source's history being unreachable shouldn't cost us
            # the results already found for every other source in this
            # run — log it, keep going, report it at the end.
            print(f"  {source_id}: FAILED ENTIRELY ({exc}), moving to next source")
            failed_sources.append(source_id)

    if failed_sources:
        print(f"\nSources that failed entirely and may need a retry: {', '.join(failed_sources)}")

    print(f"\n{'=' * 60}\nDone. {total_changes} real historical changes added across {len(requested_ids)} sources.\n{'=' * 60}")


if __name__ == "__main__":
    main()
