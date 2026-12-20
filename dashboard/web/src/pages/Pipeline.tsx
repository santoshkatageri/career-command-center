import { useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useApi } from "../api";
import { useEditor, useHealth } from "../App";
import { FitBadge, fmtDate } from "../components/ui";
import type { Application, Stage } from "../types";

const STAGES: Stage[] = ["Saved", "Applied", "Screen", "Interview", "Offer", "Rejected", "Withdrawn"];

export default function Pipeline() {
  const { data, error, reload } = useApi<{ stages: Stage[]; items: Application[]; today: string }>("/api/applications");
  const editor = useEditor(reload);
  const health = useHealth();
  const [params, setParams] = useSearchParams();
  const [q, setQ] = useState("");
  const [showClosed, setShowClosed] = useState(false);
  const dueOnly = params.get("due") === "1";
  const staleOnly = params.get("stale") === "1";
  const staleDays = 7;

  const items = useMemo(() => {
    if (!data) return [];
    const needle = q.trim().toLowerCase();
    return data.items.filter((a) => {
      if (needle && !`${a.company} ${a.role} ${a.location} ${a.next_action}`.toLowerCase().includes(needle)) return false;
      if (dueOnly && !(a.action_date && a.action_date <= data.today)) return false;
      if (staleOnly && !(a.stage === "Saved" && a.age_days >= staleDays)) return false;
      return true;
    });
  }, [data, q, dueOnly, staleOnly]);

  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;

  const toggle = (key: string, on: boolean) => {
    const p = new URLSearchParams(params);
    if (on) p.set(key, "1");
    else p.delete(key);
    setParams(p, { replace: true });
  };
  const stages = showClosed ? STAGES : STAGES.filter((s) => s !== "Rejected" && s !== "Withdrawn");
  const closedCount = data.items.filter((a) => a.stage === "Rejected" || a.stage === "Withdrawn").length;

  return (
    <>
      <h1>Pipeline</h1>
      <div className="row" style={{ margin: "10px 0 14px", flexWrap: "wrap", gap: 14 }}>
        <input placeholder="Filter by company, role, location" value={q} onChange={(e) => setQ(e.target.value)} style={{ maxWidth: 320 }} />
        <label className="row" style={{ margin: 0 }}>
          <input type="checkbox" checked={dueOnly} onChange={(e) => toggle("due", e.target.checked)} style={{ width: "auto" }} /> Due or overdue
        </label>
        <label className="row" style={{ margin: 0 }}>
          <input type="checkbox" checked={staleOnly} onChange={(e) => toggle("stale", e.target.checked)} style={{ width: "auto" }} /> Saved {staleDays}+ days
        </label>
        <label className="row" style={{ margin: 0 }}>
          <input type="checkbox" checked={showClosed} onChange={(e) => setShowClosed(e.target.checked)} style={{ width: "auto" }} /> Show closed ({closedCount})
        </label>
        <span className="small muted">
          {items.length} of {data.items.length} roles{health?.writable ? " · click a card to update it" : ""}
        </span>
      </div>
      <div className="board" style={{ gridTemplateColumns: `repeat(${stages.length}, minmax(190px, 1fr))` }}>
        {stages.map((stage) => {
          const col = items
            .filter((a) => a.stage === stage)
            .sort((a, b) => (a.action_date ?? "9999").localeCompare(b.action_date ?? "9999") || b.age_days - a.age_days);
          return (
            <div className="col" key={stage}>
              <h3>
                <span>{stage}</span>
                <span className="muted">{col.length}</span>
              </h3>
              {col.map((a) => {
                const overdue = a.action_date && a.action_date < data.today;
                return (
                  <button key={a.id} className="kcard" onClick={() => editor.open(a)}>
                    <div className="co">{a.company}</div>
                    <div className="ro">{a.role}</div>
                    <div className="row small" style={{ flexWrap: "wrap", gap: 4 }}>
                      <FitBadge fit={a.fit} />
                      {a.action_date && <span className={`badge ${overdue ? "bad" : a.action_date === data.today ? "warn" : ""}`}>{fmtDate(a.action_date)}</span>}
                      {a.stage === "Saved" && a.age_days >= staleDays && <span className="badge">{a.age_days}d old</span>}
                    </div>
                    {a.next_action && (
                      <div className="small muted" style={{ marginTop: 4, display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                        {a.next_action}
                      </div>
                    )}
                  </button>
                );
              })}
            </div>
          );
        })}
      </div>
      <div className="small muted" style={{ marginTop: 8 }}>
        * fit taken from a shortlist; the note itself has no fit fields yet.
      </div>
      {editor.drawer}
    </>
  );
}
