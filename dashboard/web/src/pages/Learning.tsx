import { useApi } from "../api";
import { LineChart } from "../components/charts";
import { Card, Empty, fmtDate, NoteLink } from "../components/ui";
import type { Cert, LearningLog } from "../types";

interface LearningData {
  has_data: boolean;
  logs: LearningLog[];
  heatmap: { date: string; minutes: number | null; logged: boolean }[];
  streak: number;
  minutes_7d: number;
  certs: Cert[];
}

// Sequential steps (one hue, light to dark) for minutes studied.
const STEPS: [number, string][] = [
  [1, "var(--seq-1)"],
  [30, "var(--seq-2)"],
  [60, "var(--seq-3)"],
  [120, "var(--seq-4)"],
  [180, "var(--seq-5)"],
];

function cellColor(d: { minutes: number | null; logged: boolean }) {
  if (!d.logged) return undefined;
  let c = STEPS[0][1];
  for (const [min, color] of STEPS) if ((d.minutes ?? 0) >= min) c = color;
  return c;
}

export default function Learning() {
  const { data, error } = useApi<LearningData>("/api/learning");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;

  return (
    <>
      <h1>Learning &amp; certs</h1>
      <div className="grid" style={{ marginTop: 12 }}>
        <Card className="span-7" title="Study log" extra={data.has_data ? `${data.streak}-day streak · ${Math.round(data.minutes_7d / 6) / 10} h in 7 days` : undefined}>
          {!data.has_data ? (
            <Empty folder="trackers/learning/">No learning logs yet. The learning-schedule skill writes one note per day.</Empty>
          ) : (
            <>
              <div className="legend">
                <span>
                  <i style={{ background: "var(--surface-2)" }} />
                  not logged
                </span>
                {STEPS.map(([m, c], i) => (
                  <span key={m}>
                    <i style={{ background: c }} />
                    {i === 0 ? "logged" : `${m}+ min`}
                  </span>
                ))}
              </div>
              <div className="heat" role="img" aria-label="Minutes studied per day over the last 12 weeks">
                {data.heatmap.map((d) => (
                  <div key={d.date} style={{ background: cellColor(d) }} title={`${d.date}: ${d.logged ? `${d.minutes ?? 0} min` : "not logged"}`} />
                ))}
              </div>
              <table className="data" style={{ marginTop: 14 }}>
                <tbody>
                  {data.logs.slice(0, 10).map((l) => (
                    <tr key={l.path}>
                      <td className="nowrap">
                        <NoteLink path={l.path}>{fmtDate(l.date)}</NoteLink>
                      </td>
                      <td>
                        {l.blocks.map((b) => b.title).join(", ")}
                        {l.postable && <div className="small muted">Postable: {l.postable}</div>}
                      </td>
                      <td className="num nowrap">{l.minutes} min</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
        </Card>
        <Card className="span-5" title="Certifications" extra="wiki/learning/certs/">
          {data.certs.length === 0 ? (
            <Empty folder="wiki/learning/certs/">No cert notes yet. The cert-exam-prep skill creates one per exam.</Empty>
          ) : (
            data.certs.map((c) => (
              <div key={c.path} style={{ marginBottom: 16 }}>
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <h3 style={{ margin: 0 }}>
                    <NoteLink path={c.path}>{c.exam}</NoteLink>
                  </h3>
                  <span className={`badge ${c.status === "passed" ? "good" : c.status === "failed" ? "bad" : "info"}`}>{c.status}</span>
                </div>
                <div className="stats" style={{ marginTop: 8 }}>
                  <div className="stat">
                    <div className="v">{c.days_left ?? "–"}</div>
                    <div className="l">days to exam{c.exam_date ? ` (${fmtDate(c.exam_date)})` : ""}</div>
                  </div>
                  <div className="stat">
                    <div className="v">{c.latest_mock ?? "–"}</div>
                    <div className="l">last mock{c.pass_mark !== null ? ` · pass ${c.pass_mark}` : ""}</div>
                  </div>
                  <div className="stat">
                    <div className="v">{c.margin === null ? "–" : `${c.margin > 0 ? "+" : ""}${c.margin}`}</div>
                    <div className="l">margin (book at +10)</div>
                  </div>
                </div>
                {c.mocks.length > 1 && (
                  <div style={{ marginTop: 8 }}>
                    <LineChart labels={c.mocks.map((m) => fmtDate(m.date))} series={[{ label: "Mock score", data: c.mocks.map((m) => m.score), slot: 1 }]} height={140} yMax={100} />
                  </div>
                )}
                {Object.keys(c.diagnostic).length > 0 && (
                  <table className="data" style={{ marginTop: 6 }}>
                    <tbody>
                      {Object.entries(c.diagnostic).map(([k, v]) => (
                        <tr key={k}>
                          <td>{k}</td>
                          <td className="num">{v ?? "–"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            ))
          )}
        </Card>
      </div>
    </>
  );
}
