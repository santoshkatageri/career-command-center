import { useState } from "react";
import { queueAction, type QueueActionReq } from "../api";
import { useHealth } from "../App";
import type { Application } from "../types";

/** Open / Done / Snooze buttons. Each writes to the note (see the API's
 * done_changes) and then reloads the page's data. */
export function QueueActions({
  app,
  kind,
  onChanged,
  done = true,
  extra,
}: {
  app: Application;
  kind?: string;
  onChanged: () => void;
  done?: boolean;
  extra?: (run: (req: Omit<QueueActionReq, "path" | "mtime_ns">) => Promise<void>, busy: boolean) => React.ReactNode;
}) {
  const health = useHealth();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const writable = health?.writable ?? false;

  async function run(req: Omit<QueueActionReq, "path" | "mtime_ns">) {
    setBusy(true);
    setError(null);
    try {
      await queueAction({ path: app.id, mtime_ns: app.mtime_ns, ...req });
      onChanged();
    } catch (e) {
      setError((e as Error).message);
      onChanged();
    } finally {
      setBusy(false);
    }
  }

  const link = app.apply_url || app.job_url;
  return (
    <div>
      <div className="row small" style={{ flexWrap: "wrap", gap: 6 }}>
        {link ? (
          <a className="btn" href={link} target="_blank" rel="noopener noreferrer">
            Open job
          </a>
        ) : (
          <a className="btn" href={app.obsidian_url}>
            Open note
          </a>
        )}
        {done && kind && (
          <button disabled={!writable || busy} onClick={() => run({ action: "done", kind })} title="Records it in the note's activity log">
            Mark done
          </button>
        )}
        <select
          aria-label="Snooze"
          disabled={!writable || busy}
          value=""
          onChange={(e) => e.target.value && run({ action: "snooze", days: Number(e.target.value) })}
          style={{ width: "auto", padding: "5px 6px" }}
        >
          <option value="">Snooze…</option>
          <option value="1">1 day</option>
          <option value="3">3 days</option>
          <option value="7">1 week</option>
          <option value="14">2 weeks</option>
        </select>
        {extra?.(run, busy || !writable)}
      </div>
      {error && <div className="error small">{error}</div>}
    </div>
  );
}
