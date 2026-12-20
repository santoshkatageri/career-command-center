import { useState } from "react";
import { useApi } from "../api";
import { BarChart } from "../components/charts";
import { Card, Empty, fmtDate, NoteLink } from "../components/ui";
import type { Review as ReviewData } from "../types";

export default function Review() {
  const [weeks, setWeeks] = useState(8);
  const { data, error } = useApi<ReviewData>(`/api/review?weeks=${weeks}`);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const labels = data.weeks.map((w) => fmtDate(w.week));
  const latest = [...data.weeks].reverse();

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1>Weekly review</h1>
        <div className="row">
          {[4, 8, 12].map((w) => (
            <button key={w} onClick={() => setWeeks(w)} className={w === weeks ? "primary" : ""}>
              {w} weeks
            </button>
          ))}
        </div>
      </div>
      <p className="small muted">
        Outcomes first: recruiter replies and interview calls, next to what you applied to, posted and built. Post count is shown for context, not as a goal.
      </p>
      <div className="grid">
        <Card className="span-12" title="Outcomes by week">
          <BarChart
            labels={labels}
            series={[
              { label: "Recruiter replies", data: data.weeks.map((w) => w.replies), slot: 1 },
              { label: "Interview calls", data: data.weeks.map((w) => w.calls), slot: 2 },
              { label: "Applications", data: data.weeks.map((w) => w.applied), slot: 3 },
            ]}
            height={220}
          />
        </Card>
        <Card className="span-12" title="Week by week">
          <table className="data">
            <thead>
              <tr>
                <th>Week of</th>
                <th className="num">Replies</th>
                <th className="num">Calls</th>
                <th className="num">Applied</th>
                <th className="num">Evidence items</th>
                <th className="num">Posts (with evidence)</th>
                <th className="num">Comments</th>
              </tr>
            </thead>
            <tbody>
              {latest.map((w) => (
                <tr key={w.week}>
                  <td>{fmtDate(w.week)}</td>
                  <td className="num">{w.replies}</td>
                  <td className="num">{w.calls}</td>
                  <td className="num">{w.applied}</td>
                  <td className="num">{w.evidence}</td>
                  <td className="num">
                    {w.posts} ({w.evidence_posts})
                  </td>
                  <td className="num">{w.comments}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="small muted">{data.note}</p>
        </Card>
        <Card className="span-6" title="Recent replies from employers">
          {data.replies.length === 0 ? (
            <Empty>No replies logged in this window.</Empty>
          ) : (
            <ul className="list">
              {data.replies.slice(0, 12).map((r, i) => (
                <li key={i}>
                  <span className="small muted nowrap">{fmtDate(r.date)}</span>
                  <div className="grow">
                    <NoteLink path={r.path}>{r.company}</NoteLink>
                    <div className="small muted">{r.text}</div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card className="span-6" title="Evidence of work" extra={data.evidence_dirs.join(", ")}>
          {latest.every((w) => (data.evidence[w.week] ?? []).length === 0) ? (
            <Empty folder={`trackers/learning/ and ${data.evidence_dirs.join(", ")}`}>No evidence logged in this window.</Empty>
          ) : (
            latest
              .filter((w) => (data.evidence[w.week] ?? []).length > 0)
              .slice(0, 4)
              .map((w) => (
                <div key={w.week} style={{ marginBottom: 10 }}>
                  <h3>Week of {fmtDate(w.week)}</h3>
                  <ul className="list">
                    {data.evidence[w.week].map((e, i) => (
                      <li key={i}>
                        <span className="small muted nowrap">{fmtDate(e.date)}</span>
                        <div className="grow">
                          <NoteLink path={e.path}>{e.title}</NoteLink>
                          <div className="small muted">{e.detail}</div>
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              ))
          )}
        </Card>
      </div>
    </>
  );
}
