"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { useLiveBriefings } from "@/lib/sse";

type State = "idle" | "crawling" | "done";

// A crawl that finds a real change fires an SSE event we can watch for.
// A crawl that finds nothing (the common case) never does — so we also
// fall back to a timeout, since Cerebras + embedding latency means a
// real run can take a while.
const FALLBACK_TIMEOUT_MS = 60_000;

export default function CrawlButton({ sourceId, onDone }: { sourceId: string; onDone?: () => void }) {
  const [state, setState] = useState<State>("idle");
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const live = useLiveBriefings();

  useEffect(() => {
    if (state !== "crawling") return;
    const match = live.find((e) => e.source_id === sourceId);
    if (match) {
      finish();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [live, state]);

  function finish() {
    if (timeoutRef.current) clearTimeout(timeoutRef.current);
    setState("done");
    onDone?.();
    setTimeout(() => setState("idle"), 2500);
  }

  async function handleClick() {
    setState("crawling");
    try {
      await api.triggerCrawl(sourceId);
    } catch {
      setState("idle");
      return;
    }
    timeoutRef.current = setTimeout(finish, FALLBACK_TIMEOUT_MS);
  }

  return (
    <button
      onClick={handleClick}
      disabled={state === "crawling"}
      className="whitespace-nowrap rounded-md border border-border px-3 py-1.5 text-xs font-medium text-mist transition-colors hover:border-live/50 hover:text-live disabled:cursor-not-allowed disabled:opacity-60"
    >
      {state === "idle" && "Crawl now"}
      {state === "crawling" && "Crawling…"}
      {state === "done" && "Done"}
    </button>
  );
}
