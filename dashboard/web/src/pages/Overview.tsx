import { Link } from "react-router-dom";
import { useApi } from "../api";
import { useEditor } from "../App";
import { AppLine, Card, Empty, fmtDate, NoteLink } from "../components/ui";
import type { Overview as OverviewData } from "../types";

const FUNNEL_STEPS = ["Applied", "Screen", "Interview", "Offer"];

export default function Overview() {
  const { data, error, reload } = useApi<OverviewData>("/api/overview");
  const editor = useEditor(reload);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const f = data.funnel;
  const active = ["Saved", "Applied", "Screen", "Interview", "Offer"].reduce((n, s) => n + (f.by_stage[s] ?? 0), 0);

  return (
    <>
      <h1>Today</h1>
      <div className="muted" style={{ marginBottom: 16 }}>
        {new Date(`${data.today}T00:00:00`).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}
      </div>

      <div className="grid">
        <Card className="span-7" title={`Follow-ups due (${data.due.length})`} extra="action date today or earlier">
          {data.due.length === 0 ? (
            <Empty>Nothing due. Set an action date on a role to see it here.</Empty>
          ) : (
            <ul className="list">
              {data.due.slice(0, 12).map((a) => (
                <AppLine
                  key={a.id}
                  app={a}
                  onEdit={editor.open}
                  right={
                    <span className={`badge ${a.overdue_days ? "bad" : "warn"}`}>
                      {a.overdue_days ? `${a.overdue_days}d overdue` : "due today"}
                    </span>
                  }
                />
              ))}
            </ul>
          )}
          {data.due.length > 12 && (
            <div className="small muted" style={{ marginTop: 6 }}>
              {data.due.length - 12} more on the <Link to="/pipeline?due=1">pipeline</Link>.
            </div>
          )}
          {data.upcoming.length > 0 && (
            <div className="small muted" style={{ marginTop: 8 }}>
              Next 7 days: {data.upcoming.map((a) => `${a.company} (${fmtDate(a.action_date)})`).join(", ")}
            </div>
          )}
          {data.active_without_date.length > 0 && (
            <div className="small muted" style={{ marginTop: 4 }}>
              {data.active_without_date.length} active role{data.active_without_date.length > 1 ? "s" : ""} past Saved have no action date.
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
