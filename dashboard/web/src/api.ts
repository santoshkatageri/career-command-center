import { useCallback, useEffect, useState } from "react";
import type { ActivityRow, Application } from "./types";

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...init });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* keep statusText */
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

export const getJSON = <T,>(url: string) => request<T>(url);

export interface ApplicationEdit {
  mtime_ns: string;
  stage?: string;
  next_action?: string;
  action_date?: string;
  applied?: string;
  screened?: string;
  interviewed?: string;
  offered?: string;
  closed?: string;
  verified?: string;
  interview_date?: string;
  activity?: Partial<ActivityRow> & { action: string };
}

export function saveApplication(id: string, edit: ApplicationEdit): Promise<Application> {
  const path = id.split("/").map(encodeURIComponent).join("/");
  return request<Application>(`/api/applications/${path}`, { method: "PATCH", body: JSON.stringify(edit) });
}

/** Fetch on mount and whenever `url` changes; `reload` refetches. Also
 * refetches when the tab regains focus, so edits made in Obsidian show up. */
export function useApi<T>(url: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [tick, setTick] = useState(0);
  const reload = useCallback(() => setTick((t) => t + 1), []);

  useEffect(() => {
    if (!url) return;
    let alive = true;
    setLoading(true);
    getJSON<T>(url)
      .then((d) => alive && (setData(d), setError(null)))
      .catch((e: Error) => alive && setError(e.message))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [url, tick]);

  useEffect(() => {
    const onFocus = () => reload();
    window.addEventListener("focus", onFocus);
    return () => window.removeEventListener("focus", onFocus);
  }, [reload]);

  return { data, error, loading, reload };
}

export interface QueueActionReq {
  path: string;
  mtime_ns: string;
  action: "done" | "snooze" | "drop" | "verified";
  kind?: string;
  days?: number;
  reason?: string;
}

export function queueAction(req: QueueActionReq): Promise<{ ok: boolean }> {
  return request("/api/queue/action", { method: "POST", body: JSON.stringify(req) });
}
