// Mirrors backend/models/schemas.py. Keep these two in sync by hand —
// the project is small enough that generating one from the other isn't
// worth the build-step complexity.

export type ChangeType =
  | "tightened"
  | "new_requirement"
  | "relaxed"
  | "removed"
  | "clarified"
  | "new_definition";

export type ImpactLevel = "critical" | "high" | "medium" | "low" | "not_applicable";

export type Profile = "cex" | "defi" | "custodian";

export type SourceStatus = "live" | "warning" | "error";

export interface ImpactAssessment {
  profile: Profile;
  level: ImpactLevel;
  level_plain: string;
  why_it_matters: string;
  action_required: string;
  deadline: string | null;
}

export interface Source {
  id: string;
  display_name: string;
  jurisdiction: string;
  regulator_body: string;
  url: string;
  crawl_every_hrs: number;
  affects_cex: boolean;
  affects_defi: boolean;
  affects_custody: boolean;
  is_active: boolean;
  last_crawled_at: string | null;
  last_changed_at: string | null;
  last_crawl_error: string | null;
  status: SourceStatus;
}

export interface BriefingSummary {
  id: string;
  source_id: string;
  jurisdiction: string;
  regulator_body: string;
  detected_at: string;
  change_type: ChangeType;
  change_type_plain: string;
  plain_summary: string;
  impact_cex_level: ImpactLevel | null;
  impact_defi_level: ImpactLevel | null;
  impact_custodian_level: ImpactLevel | null;
  has_contradictions: boolean;
  langfuse_trace_url: string | null;
}

export interface Contradiction {
  id: string;
  topic: string;
  jurisdiction_a: string;
  jurisdiction_b: string;
  source_a_id: string | null;
  source_b_id: string | null;
  briefing_id: string | null;
  description: string;
  is_resolved: boolean;
  detected_at: string;
}

export interface BriefingDetail {
  id: string;
  source_id: string;
  source_display_name: string;
  source_url: string;
  jurisdiction: string;
  regulator_body: string;
  detected_at: string;
  effective_date: string | null;
  change_type: ChangeType;
  change_type_plain: string;
  plain_summary: string;
  what_changed: string;
  old_obligation: string | null;
  new_obligation: string | null;
  impact_cex: ImpactAssessment | null;
  impact_defi: ImpactAssessment | null;
  impact_custodian: ImpactAssessment | null;
  has_contradictions: boolean;
  contradictions: Contradiction[];
  related_briefings: BriefingSummary[];
  langfuse_trace_url: string | null;
}

export interface CalendarEvent {
  id: string;
  title: string;
  plain_summary: string;
  jurisdiction: string | null;
  event_type: "regulatory_deadline" | "token_event" | "governance" | "audit" | "economic_data";
  impact_level: "critical" | "high" | "medium" | "low";
  event_date: string;
  source_url: string | null;
  affects_cex: boolean;
  affects_defi: boolean;
  affects_custody: boolean;
}

export interface Paginated<T> {
  items: T[];
  page: number;
  page_size: number;
  total: number;
}

export interface Stats {
  total_sources: number;
  total_changes: number;
  agent_runs_today: number;
  avg_diff_latency_seconds: number | null;
}

export interface NewBriefingEvent {
  id: string;
  source_id: string;
  jurisdiction: string;
  regulator: string;
  plain_summary: string;
  impact_level: ImpactLevel;
  change_type: ChangeType;
  change_type_plain: string;
  detected_at: string;
}
