import { useState } from "react";
import { Link } from "react-router-dom";
import { useApi } from "../api";
import { useEditor } from "../App";
import { QueueActions } from "../components/QueueActions";
import { AppLine, Card, Empty, FitBadge, fmtDate, NoteLink, StageBadge } from "../components/ui";
import type { Overview as OverviewData } from "../types";

const FUNNEL_STEPS = ["Applied", "Screen", "Interview", "Offer"];

export default function Overview() {
  const { data, error, reload } = useApi<OverviewData>("/api/overview");
  const editor = useEditor(reload);
  const [triageLimit, setTriageLimit] = useState(8);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const f = data.funnel;
  const q = data.queue;
  const active = ["Saved", "Applied", "Screen", "Interview", "Offer"].reduce((n, s) => n + (f.by_stage[s] ?? 0), 0);

  return (
    <>
      <h1>Today</h1>
      <div className="muted" style={{ marginBottom: 16 }}>
        {new Date(`${data.today}T00:00:00`).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}
      </div>

      <div className="grid">
        <Card className="span-7" title="Do next" extra="the three highest-value actions right now">
          {q.top.length === 0 ? (
            <Empty>Nothing needs you right now. Roles without an action date are in triage below.</Empty>
          ) : (
            <div style={{ display: "grid", gap: 10 }}>
              {q.top.map((c, i) => (
                <div key={c.app.id} className="qcard">
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                    <div style={{ minWidth: 0 }}>
                      <div className="small muted">
                        {i + 1}. {c.label}
                      </div>
                      <div className="title" style={{ fontWeight: 600 }}>
                        <NoteLink path={c.app.id}>{c.app.company}</NoteLink> <span className="muted">· {c.app.role || c.app.name}</span>
                      </div>
                    </div>
                    <div className="row small" style={{ gap: 4 }}>
                      <StageBadge stage={c.app.stage} />
                      <FitBadge fit={c.app.fit} />
                    </div>
                  </div>
                  <div style={{ margin: "6px 0 8px" }}>
                    <strong>Why now:</strong> {c.why}
                  </div>
                  <div className="row" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
                    <QueueActions app={c.app} kind={c.kind} onChanged={reload} />
                    <button className="link small" onClick={() => editor.open(c.app)}>
                      Edit details
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
          {q.more_count > 0 && (
            <details style={{ marginTop: 10 }}>
              <summary>{q.more_count} more in the queue</summary>
              <ul className="list">
                {q.more.map((c) => (
                  <AppLine key={c.app.id} app={c.app} onEdit={editor.open} right={<span className="badge">{c.label}</span>} />
                ))}
              </ul>
            </details>
          )}
          {q.snoozed_count > 0 && (
            <div className="small muted" style={{ marginTop: 8 }}>
              {q.snoozed_count} snoozed or scheduled. Next: {q.next_up.map((a) => `${a.company} (${fmtDate(a.action_date)})`).join(", ")}
            </div>
          )}
        </Card>

        <div className="span-5" style={{ display: "grid", gap: 16, alignContent: "start" }}>
          <Card title="Funnel" extra={<Link to="/funnel">trends</Link>}>
            <div className="stats">
              <div className="stat">
                <div className="v">{active}</div>
                <div className="l">active</div>
              </div>
              {FUNNEL_STEPS.map((s) => (
                <div className="stat" key={s}>
                  <div className="v">{f.reached[s]}</div>
                  <div className="l">reached {s.toLowerCase()}</div>
                </div>
              ))}
            </div>
            <div className="small muted" style={{ marginTop: 8 }}>
              Saved {f.by_stage.Saved} · Rejected {f.by_stage.Rejected} · Withdrawn {f.by_stage.Withdrawn}
            </div>
          </Card>

          <Card title={`Stale Saved roles (${data.stale_saved.count})`} extra={`Saved ${data.stale_saved.days}+ days ago`}>
            {data.stale_saved.count === 0 ? (
              <Empty>No Saved role is older than {data.stale_saved.days} days.</Empty>
            ) : (
              <ul className="list">
                {data.stale_saved.items.slice(0, 5).map((a) => (
                  <AppLine key={a.id} app={a} onEdit={editor.open} right={<span className="badge">{a.age_days}d</span>} />
                ))}
              </ul>
            )}
            {data.stale_saved.count > 5 && (
              <div className="small muted">
                Apply or drop them on the <Link to="/pipeline?stale=1">pipeline</Link>.
              </div>
            )}
          </Card>
        </div>

        <Card className="span-12" title={`Triage (${q.triage.length})`} extra="active roles with no action date: give each a date, snooze it or drop it">
          {q.triage.length === 0 ? (
            <Empty>Every active role has a next date.</Empty>
          ) : (
            <table className="data">
              <thead>
                <tr>
                  <th>Role</th>
                  <th>Stage</th>
                  <th>Fit</th>
                  <th className="num">Age</th>
                  <th>Last activity</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {q.triage.slice(0, triageLimit).map((a) => (
                  <tr key={a.id}>
                    <td>
                      <NoteLink path={a.id}>{a.company}</NoteLink> <span className="muted">· {a.role}</span>
                    </td>
                    <td>
                      <StageBadge stage={a.stage} />
                    </td>
                    <td>
                      <FitBadge fit={a.fit} />
                    </td>
                    <td className="num">{a.age_days}d</td>
                    <td className="small muted">{a.last_activity ? fmtDate(a.last_activity) : "none"}</td>
                    <td>
                      <div className="row" style={{ gap: 6, justifyContent: "flex-end" }}>
                        <button className="small" onClick={() => editor.open(a)}>
                          Set next step
                        </button>
                        <QueueActions app={a} onChanged={reload} done={false} />
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          {q.triage.length > triageLimit && (
            <button className="link small" style={{ marginTop: 8 }} onClick={() => setTriageLimit(q.triage.length)}>
              Show all {q.triage.length}
            </button>
          )}
        </Card>

        <Card className="span-6" title="Latest shortlist" extra={data.latest_shortlist && fmtDate(data.latest_shortlist.date)}>
          {!data.latest_shortlist ? (
            <Empty folder="wiki/career/agent-shortlists/" />
          ) : (
            <>
              <p style={{ marginTop: 0 }}>{data.latest_shortlist.summary}</p>
              <ul className="list">
                {data.latest_shortlist.top.map((t) => (
                  <li key={t.name}>
                    <div className="grow">{t.name}</div>
                    {t.score !== null && <span className="badge">{`fit ${t.score}/${t.scale}`}</span>}
                  </li>
                ))}
              </ul>
              <div className="small muted" style={{ marginTop: 6 }}>
                {data.latest_shortlist.read !== null && `${data.latest_shortlist.read} postings read, ${data.latest_shortlist.skipped} skipped. `}
                <NoteLink path={data.latest_shortlist.path}>Open shortlist</NoteLink>
              </div>
            </>
          )}
        </Card>

        <Card className="span-6" title="Agent runs" extra={<Link to="/runs">all runs</Link>}>
          {data.runs.today ? (
            <ul className="list">
              {data.runs.today.entries.map((e, i) => (
                <li key={i}>
                  <span className="small muted nowrap">{e.time}</span>
                  <div className="grow">
                    <div className="title">
                      {e.skill} {e.mode && <span className="muted">· {e.mode}</span>}
                    </div>
                    <div className="small muted">{e.outcome || e.problems}</div>
                  </div>
                  <span className={`badge ${e.status === "ok" ? "good" : "bad"}`}>{e.status}</span>
                </li>
              ))}
            </ul>
          ) : (
            <Empty folder="trackers/runs/">
              No run log for today yet.
              {data.runs.latest_log && (
                <>
                  {" "}
                  Last log: <NoteLink path={data.runs.latest_log.path}>{fmtDate(data.runs.latest_log.date)}</NoteLink>.
                </>
              )}
            </Empty>
          )}
          {data.runs.latest_capture && (
            <div className="small muted" style={{ marginTop: 8 }}>
              Latest raw run capture: <NoteLink path={data.runs.latest_capture.path}>{data.runs.latest_capture.title}</NoteLink>
            </div>
          )}
        </Card>

        <Card className="span-4" title="Learning" extra={<Link to="/learning">details</Link>}>
          {!data.learning.has_data ? (
            <Empty folder="trackers/learning/">No learning log yet. The learning-schedule skill writes one note a day.</Empty>
          ) : (
            <>
              <div className="stats">
                <div className="stat">
                  <div className="v">{data.learning.streak}</div>
                  <div className="l">day streak</div>
                </div>
                <div className="stat">
                  <div className="v">{Math.round(data.learning.minutes_7d / 60 * 10) / 10}</div>
                  <div className="l">hours, last 7 days</div>
                </div>
              </div>
              <div className="small muted" style={{ marginTop: 8 }}>
                {data.learning.today ? `Today: ${data.learning.today.blocks.map((b) => b.title).join(", ")}` : "Nothing logged today yet."}
              </div>
            </>
          )}
          {data.certs.length > 0 && (
            <ul className="list" style={{ marginTop: 8 }}>
              {data.certs.map((c) => (
                <li key={c.path}>
                  <div className="grow">
                    <NoteLink path={c.path}>{c.exam}</NoteLink>
                    <div className="small muted">
                      {c.latest_mock !== null ? `last mock ${c.latest_mock}` : "no mock yet"}
                      {c.pass_mark !== null && ` · pass ${c.pass_mark}`}
                    </div>
                  </div>
                  {c.days_left !== null && <span className={`badge ${c.days_left < 14 ? "warn" : ""}`}>{c.days_left}d</span>}
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card className="span-4" title="LinkedIn" extra={<Link to="/linkedin">details</Link>}>
          {!data.linkedin.has_data ? (
            <Empty folder="trackers/content/">No drafts or engagement digests yet. The linkedin-branding skill writes them.</Empty>
          ) : (
            <ul className="list">
              <li>
                <div className="grow">
                  <div className="title">Today's post</div>
                  <div className="small muted">{data.linkedin.today_post?.hook || "No draft for today."}</div>
                </div>
                {data.linkedin.today_post && <span className="badge info">{data.linkedin.today_post.status}</span>}
              </li>
              <li>
                <div className="grow">
                  <div className="title">Comment suggestions</div>
                  <div className="small muted">
                    {data.linkedin.today_digest?.count ?? 0} today (target {data.linkedin.daily_target.min}–{data.linkedin.daily_target.max})
                  </div>
                </div>
              </li>
            </ul>
          )}
        </Card>

        <Card className="span-4" title="Mock interviews" extra={<Link to="/mocks">details</Link>}>
          {!data.latest_mock ? (
            <Empty folder="wiki/career/mock-interviews/">No scored mock yet. New debriefs carry their scores in frontmatter.</Empty>
          ) : (
            <>
              <div className="stats">
                <div className="stat">
                  <div className="v">{data.latest_mock.overall}</div>
                  <div className="l">overall (1–5)</div>
                </div>
                <div className="stat">
                  <div className="v" style={{ fontSize: 16 }}>{data.latest_mock.verdict ?? "–"}</div>
                  <div className="l">verdict</div>
                </div>
              </div>
              <div className="small muted" style={{ marginTop: 8 }}>
                <NoteLink path={data.latest_mock.path}>{data.latest_mock.title}</NoteLink>
              </div>
            </>
          )}
        </Card>
      </div>
      {editor.drawer}
    </>
  );
}
