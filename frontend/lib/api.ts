import type {
  BriefingDetail,
  BriefingSummary,
  CalendarEvent,
  Contradiction,
  Paginated,
  Source,
  Stats,
} from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`${path} failed with ${res.status}`);
  }
  return res.json();
}

export interface FeedFilters {
  jurisdiction?: string; // comma-separated codes
  profile?: string;
  impact?: string;
  date_from?: string;
  date_to?: string;
  source_id?: string;
  page?: number;
  page_size?: number;
}

function toQuery<T extends object>(params: T): string {
  const parts = Object.entries(params)
    .filter(([, v]) => v !== undefined && v !== null && v !== "")
    .map(([k, v]) => `${k}=${encodeURIComponent(String(v))}`);
  return parts.length ? `?${parts.join("&")}` : "";
}

export const api = {
  health: () => getJSON<{ status: string }>("/api/health"),

  latestBriefings: () => getJSON<BriefingSummary[]>("/api/briefings/latest"),

  briefing: (id: string) => getJSON<BriefingDetail>(`/api/briefings/${id}`),

  feed: (filters: FeedFilters = {}) =>
    getJSON<Paginated<BriefingSummary>>(`/api/feed${toQuery(filters)}`),

  contradictions: (topic?: string) =>
    getJSON<Contradiction[]>(`/api/contradictions${toQuery({ topic })}`),

  calendar: (params: {
    jurisdiction?: string;
    impact?: string;
    type?: string;
    date_from?: string;
    date_to?: string;
  } = {}) => getJSON<CalendarEvent[]>(`/api/calendar${toQuery(params)}`),

  sources: () => getJSON<Source[]>("/api/sources"),

  triggerCrawl: (sourceId: string) =>
    fetch(`${API_URL}/api/sources/${sourceId}/crawl`, { method: "POST" }).then((r) => r.json()),

  stats: () => getJSON<Stats>("/api/stats"),

  streamUrl: () => `${API_URL}/api/stream`,
};
