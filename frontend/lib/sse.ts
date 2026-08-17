"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import type { NewBriefingEvent } from "./types";

/**
 * Subscribes to the backend's SSE stream and keeps a running list of
 * new_briefing events as they arrive. Reconnects automatically — the
 * native EventSource does this itself on a dropped connection, we just
 * need to not fight it.
 */
export function useLiveBriefings(maxItems = 20) {
  const [events, setEvents] = useState<NewBriefingEvent[]>([]);
  const sourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    const source = new EventSource(api.streamUrl());
    sourceRef.current = source;

    source.addEventListener("new_briefing", (e: MessageEvent) => {
      const data: NewBriefingEvent = JSON.parse(e.data);
      setEvents((prev) => [data, ...prev].slice(0, maxItems));
    });

    return () => {
      source.close();
    };
  }, [maxItems]);

  return events;
}
