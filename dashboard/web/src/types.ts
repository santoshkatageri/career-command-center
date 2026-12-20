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
  channel_bucket: string;
  discovery: string;
  req_id: string | null;
  apply_url: string | null;
  verified: string | null;
  blocker: string | null;
  conflicts: string[];
  milestones: Record<"applied" | "screened" | "interviewed" | "offered" | "closed", Milestone | null>;
  interview_date: string | null;
  jd: string;
}

export interface Milestone {
  date: string | null;
  source: "note" | "activity" | "stage" | "implied";
}

export type QueueKind = "interview" | "follow_up" | "outreach" | "apply";

export interface QueueItem {
  kind: QueueKind;
  label: string;
  score: number;
  why: string;
  app: Application;
}

export interface WorkQueue {
  top: QueueItem[];
  more: QueueItem[];
  more_count: number;
  triage: Application[];
  snoozed_count: number;
  next_up: Application[];
}

export interface Lead {
  key: string;
  app: Application;
  duplicates: string[];
  sources: string[];
  conflicts: string[];
  verification: "verified" | "stale" | "unverified";
  verified_age: number | null;
  snoozed: boolean;
}

export interface PrepCard {
  app: Application;
  jd: string;
  stories: { id: string; title: string; summary: string; matched: string[] }[];
  question: { text: string; answer_with: string } | null;
  last_mock: Mock | null;
}

export interface ReviewWeek {
  week: string;
  applied: number;
  replies: number;
  calls: number;
  posts: number;
  evidence_posts: number;
  comments: number;
  evidence: number;
}

export interface Review {
  weeks: ReviewWeek[];
  evidence: Record<string, { date: string; title: string; detail: string; path: string }[]>;
  replies: { date: string; company: string; text: string; path: string }[];
  evidence_dirs: string[];
  note: string;
}

export interface Funnel {
  by_stage: Record<string, number>;
  reached: Record<string, number>;
  dated_in_note: Record<string, number>;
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
  queue: WorkQueue;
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
  channels: { channel: string; applied: number; screen: number; interview: number; offer: number; to_screen: number | null; to_interview: number | null }[];
  discovery: { source: string; found: number; applied: number; screen: number; interview: number }[];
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
