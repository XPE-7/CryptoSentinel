export function timeAgo(isoDate: string): string {
  const seconds = Math.floor((Date.now() - new Date(isoDate).getTime()) / 1000);

  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(isoDate).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
}

export function formatDate(isoDate: string): string {
  // Full timestamps ("...T...") carry real timezone info and parse
  // correctly with `new Date()`. Bare "YYYY-MM-DD" dates (effective
  // dates, deadlines, event dates) don't — they need parseDateKey so a
  // negative-offset timezone doesn't read them as the previous day.
  const date = isoDate.includes("T") ? new Date(isoDate) : parseDateKey(isoDate);
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export function daysUntil(isoDate: string): number {
  const target = parseDateKey(isoDate).getTime();
  const today = new Date().setHours(0, 0, 0, 0);
  return Math.round((target - today) / (1000 * 60 * 60 * 24));
}

export function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength - 1).trimEnd() + "…";
}

export function cn(...classes: (string | false | null | undefined)[]): string {
  return classes.filter(Boolean).join(" ");
}

/**
 * "YYYY-MM-DD" built from a Date object's LOCAL calendar fields — never
 * use `.toISOString().slice(0, 10)` for this. toISOString() converts to
 * UTC first, which silently shifts the date by a day for any user whose
 * local offset crosses midnight (e.g. IST, or any negative-offset zone
 * in the other direction). Our event dates are plain calendar dates
 * with no time-of-day meaning, so this needs to stay timezone-free.
 */
export function localDateKey(d: Date): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

/**
 * Inverse of localDateKey: builds a Date at LOCAL midnight from a plain
 * "YYYY-MM-DD" string. `new Date("2026-08-17")` parses as UTC midnight,
 * which reads back as the previous day in any negative-offset timezone
 * (e.g. US) — this avoids that entirely.
 */
export function parseDateKey(s: string): Date {
  const [y, m, d] = s.split("-").map(Number);
  return new Date(y, m - 1, d);
}

/** Monday of the week containing `date`, at local midnight. */
export function mondayOf(date: Date): Date {
  const d = new Date(date);
  const day = d.getDay(); // 0 = Sunday
  const diff = day === 0 ? -6 : 1 - day;
  d.setDate(d.getDate() + diff);
  d.setHours(0, 0, 0, 0);
  return d;
}

/**
 * A page section shouldn't take the whole page down if its data fails
 * to load — but a silently swallowed error is how a broken sidebar
 * chart goes unnoticed for a week. Log it, then fall back.
 */
export function withFallback<T>(promise: Promise<T>, fallback: T, context: string): Promise<T> {
  return promise.catch((err) => {
    console.error(`[${context}] failed to load, falling back:`, err);
    return fallback;
  });
}
