import { useEffect, useState } from "react";
import { ApiError, saveApplication } from "../api";
import type { Application } from "../types";
import { NoteLink, StageBadge } from "./ui";

const STAGES = ["Saved", "Applied", "Screen", "Interview", "Offer", "Rejected", "Withdrawn"];

interface Props {
  app: Application;
  writable: boolean;
  today: string;
  onClose: () => void;
  onSaved: (a: Application) => void;
  onConflict: () => void;
}

/** The only editing surface: stage, next action, action date, and one new
 * Activity log row. Everything else is edited in Obsidian. */
export function EditDrawer({ app, writable, today, onClose, onSaved, onConflict }: Props) {
  const [stage, setStage] = useState(app.stage);
  const [nextAction, setNextAction] = useState(app.next_action);
  const [actionDate, setActionDate] = useState(app.action_date ?? "");
  const [logAction, setLogAction] = useState("");
  const [logOutcome, setLogOutcome] = useState("");
  const [logDate, setLogDate] = useState(today);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const changed =
    stage !== app.stage || nextAction !== app.next_action || actionDate !== (app.action_date ?? "") || logAction.trim() !== "";

  async function save() {
    setSaving(true);
    setError(null);
    try {
      const edit: Parameters<typeof saveApplication>[1] = { mtime_ns: app.mtime_ns };
      if (stage !== app.stage) edit.stage = stage;
      if (nextAction !== app.next_action) edit.next_action = nextAction;
      if (actionDate !== (app.action_date ?? "")) edit.action_date = actionDate;
      if (logAction.trim()) edit.activity = { date: logDate, action: logAction, outcome: logOutcome };
      const saved = await saveApplication(app.id, edit);
      onSaved(saved);
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) {
        setError(e.message);
        onConflict();
      } else {
        setError((e as Error).message);
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <div className="drawer-bg" onClick={onClose} />
      <aside className="drawer" role="dialog" aria-label={`Update ${app.name}`}>
        <div className="row" style={{ justifyContent: "space-between" }}>
          <h2 style={{ margin: 0 }}>{app.company}</h2>
          <button className="link" onClick={onClose}>
            Close
          </button>
        </div>
        <div className="muted">{app.role}</div>
        <div className="row small" style={{ margin: "8px 0", flexWrap: "wrap" }}>
          <StageBadge stage={app.stage} />
          {app.job_url && (
            <a href={app.job_url} target="_blank" rel="noopener noreferrer">
              Posting
            </a>
          )}
          <NoteLink path={app.id}>Note</NoteLink>
          <a href={app.obsidian_url}>Open in Obsidian</a>
        </div>
        {!writable && <div className="notice">The applications folder is mounted read-only, so saving is off.</div>}

        <label htmlFor="stage">Stage</label>
        <select id="stage" value={stage} onChange={(e) => setStage(e.target.value)}>
          {STAGES.map((s) => (
            <option key={s}>{s}</option>
          ))}
        </select>

        <label htmlFor="next">Next action</label>
        <input id="next" value={nextAction} maxLength={500} onChange={(e) => setNextAction(e.target.value)} />

        <label htmlFor="adate">Action date</label>
        <div className="row">
          <input id="adate" type="date" value={actionDate} onChange={(e) => setActionDate(e.target.value)} />
          <button onClick={() => setActionDate("")} disabled={!actionDate}>
            Clear
          </button>
        </div>

        <h3 style={{ marginTop: 18 }}>Add to the activity log</h3>
        <div className="row">
          <input type="date" value={logDate} onChange={(e) => setLogDate(e.target.value)} style={{ width: 150 }} aria-label="Activity date" />
          <input placeholder="Action, e.g. Recruiter replied" value={logAction} maxLength={500} onChange={(e) => setLogAction(e.target.value)} aria-label="Activity action" />
        </div>
        <input style={{ marginTop: 6 }} placeholder="Outcome (optional)" value={logOutcome} maxLength={500} onChange={(e) => setLogOutcome(e.target.value)} aria-label="Activity outcome" />

        {error && <div className="error">{error}</div>}
        <div className="row" style={{ marginTop: 14 }}>
          <button className="primary" onClick={save} disabled={!writable || !changed || saving}>
            {saving ? "Saving…" : "Save to vault"}
          </button>
          <span className="small muted">Only these fields change; the rest of the note is untouched.</span>
        </div>

        {app.activity.length > 0 && (
          <>
            <h3 style={{ marginTop: 20 }}>Activity log</h3>
            <table className="data">
              <tbody>
                {[...app.activity].reverse().map((r, i) => (
                  <tr key={i}>
                    <td className="nowrap">{r.date}</td>
                    <td>
                      {r.action}
                      {r.outcome && <div className="small muted">{r.outcome}</div>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </aside>
    </>
  );
}
