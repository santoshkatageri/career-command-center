export type Stage = "Saved" | "Applied" | "Screen" | "Interview" | "Offer" | "Rejected" | "Withdrawn";

export interface Fit {
  label: string | null;
  score: number | null;
  scale: number | null;
  gap: string | null;
  scored: string | null;
  source: "note" | "shortlist";
}

export interface ActivityRow {
  date: string | null;
  action: string;
  outcome: string;
}

export interface Application {
  id: string;
  name: string;
  company: string;
  role: string;
  stage: Stage | string;
  applied: string | null;
  action_date: string | null;
  next_action: string;
  job_url: string | null;
  location: string;
  work_mode: string;
  compensation: string;
  channel: string;
  contact: string;
  source: string;
  resume_version: string;
  fit: Fit | null;
  first_seen: string;
  age_days: number;
  last_activity: string | null;
  activity: ActivityRow[];
  mtime_ns: string;
  meta_error: string | null;
  obsidian_url: string;
  overdue_days?: number;
}

export interface Funnel {
  by_stage: Record<string, number>;
  reached: Record<string, number>;
  note: string;
}

export interface Shortlist {
  path: string;
  title: string;
  date: string | null;
  summary: string;
  top: { name: string; score: number | null; scale: number | null }[];
  maybes: number;
  read: number | null;
  skipped: number | null;
}

export interface RunEntry {
  time: string | null;
  skill: string | null;
  mode: string | null;
  status: string;
  outcome: string;
  wrote: string;
  problems: string;
  feedback: string;
}

export interface RunLog {
  date: string | null;
  path: string;
  entries: RunEntry[];
}

export interface Capture {
  date: string | null;
  path: string;
  title: string;
}

export interface LearningLog {
  date: string;
  path: string;
  minutes: number;
  blocks: { title: string; minutes: number | null; topic: string; evidence: string }[];
  postable: string;
}

export interface Cert {
  path: string;
  exam: string;
  status: string;
  exam_date: string | null;
  days_left: number | null;
  pass_mark: number | null;
  latest_mock: number | null;
  margin: number | null;
  mocks: { date: string | null; score: number }[];
  diagnostic: Record<string, number | null>;
  result: string | null;
}

export interface Mock {
  path: string;
  title: string;
  date: string | null;
  company: string | null;
  format: string | null;
  overall: number | null;
  verdict: string | null;
  self_verdict: string | null;
  dimensions: Record<string, number>;
  priority_move: string | null;
  scored: boolean;
}

export interface Post {
  path: string;
  date: string | null;
  status: string;
  kind: string | null;
  chars: number | null;
  buffer_id: string | null;
  post_url: string | null;
  scheduled_for: string | null;
  hook: string;
}

export interface Digest {
  path: string;
  date: string | null;
  count: number;
  items: { score: number; title: string; url: string | null; author: string | null; lower_scoring: boolean; posted: boolean }[];
}

export interface Overview {
  today: string;
  due: Application[];
  upcoming: Application[];
  active_without_date: Application[];
  funnel: Funnel;
  stale_saved: { days: number; count: number; items: Application[] };
  latest_shortlist: Shortlist | null;
  runs: { has_logs: boolean; today: RunLog | null; latest_log: RunLog | null; latest_capture: Capture | null };
  learning: { has_data: boolean; streak: number; minutes_7d: number; today: LearningLog | null };
  linkedin: { has_data: boolean; today_post: Post | null; today_digest: Digest | null; daily_target: { min: number; max: number } };
  certs: Cert[];
  latest_mock: Mock | null;
}

export interface FunnelData {
  weeks: string[];
  series: { added: number[]; applied: number[]; shortlisted: number[]; activity: number[] };
  funnel: Funnel;
  sources: Record<string, { total: number; applied: number; screen_plus: number }>;
  fit: Record<string, number>;
}

export interface Health {
  ok: boolean;
  vault: string;
  vault_name: string;
  writable: boolean;
  today: string;
  tz: string;
}

export interface NoteView {
  path: string;
  title: string;
  meta: Record<string, unknown>;
  html: string;
  obsidian_url: string;
  meta_error: string | null;
}
