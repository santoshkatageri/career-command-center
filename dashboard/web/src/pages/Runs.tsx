import { useApi } from "../api";
import { Card, Empty, fmtDate, NoteLink } from "../components/ui";
import type { Capture, RunLog, Shortlist } from "../types";

export default function Runs() {
  const { data, error } = useApi<{ logs: RunLog[]; captures: Capture[]; has_logs: boolean; shortlists: Shortlist[] }>("/api/runs");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  return (
    <>
      <h1>Agent runs</h1>
      <div className="grid" style={{ marginTop: 12 }}>
        <Card className="span-7" title="Run logs" extra="trackers/runs/">
          {data.logs.length === 0 ? (
            <Empty folder="trackers/runs/">No run logs yet. Every career skill appends an entry here when it runs.</Empty>
          ) : (
            data.logs.map((log) => (
              <div key={log.path} style={{ marginBottom: 14 }}>
                <h3>
                  <NoteLink path={log.path}>{fmtDate(log.date)}</NoteLink>
                </h3>
                <table className="data">
                  <tbody>
                    {log.entries.map((e, i) => (
                      <tr key={i}>
                        <td className="nowrap small muted">{e.time}</td>
                        <td>
                          <strong>{e.skill}</strong> {e.mode && <span className="muted">· {e.mode}</span>}
                          {e.outcome && <div className="small">{e.outcome}</div>}
                          {e.problems && <div className="small" style={{ color: "var(--critical)" }}>{e.problems}</div>}
                          {e.feedback && <div className="small muted">Feedback: {e.feedback}</div>}
                        </td>
                        <td>
                          <span className={`badge ${e.status === "ok" ? "good" : "bad"}`}>{e.status}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ))
          )}
        </Card>
        <div className="span-5" style={{ display: "grid", gap: 16, alignContent: "start" }}>
          <Card title="Shortlists" extra="wiki/career/agent-shortlists/">
            {data.shortlists.length === 0 ? (
              <Empty folder="wiki/career/agent-shortlists/" />
            ) : (
              <table className="data">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th className="num">Top</th>
                    <th className="num">Maybes</th>
                    <th className="num">Read</th>
                  </tr>
                </thead>
                <tbody>
                  {data.shortlists.map((s) => (
                    <tr key={s.path}>
                      <td>
                        <NoteLink path={s.path}>{fmtDate(s.date)}</NoteLink>
                      </td>
                      <td className="num">{s.top.length}</td>
                      <td className="num">{s.maybes}</td>
                      <td className="num">{s.read ?? "–"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </Card>
          <Card title="Raw run captures" extra="raw/career/agent-runs/">
            {data.captures.length === 0 ? (
              <Empty folder="raw/career/agent-runs/" />
            ) : (
              <ul className="list">
                {data.captures.slice(0, 20).map((c) => (
                  <li key={c.path}>
                    <span className="small muted nowrap">{fmtDate(c.date)}</span>
                    <div className="grow">
                      <NoteLink path={c.path}>{c.title}</NoteLink>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      </div>
    </>
  );
}
