import { useApi } from "../api";
import { LineChart } from "../components/charts";
import { Card, Empty, fmtDate, NoteLink } from "../components/ui";
import type { Mock } from "../types";

export default function Mocks() {
  const { data, error } = useApi<{ scored: Mock[]; unscored: Mock[]; coaching_state: string | null; dimensions: string[] }>("/api/mocks");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const chrono = [...data.scored].reverse();
  const dims = data.dimensions.filter((d) => data.scored.some((m) => m.dimensions[d] !== undefined));

  return (
    <>
      <h1>Mock interviews</h1>
      {data.coaching_state && (
        <div className="small muted">
          Coaching state: <NoteLink path={data.coaching_state}>coaching-state</NoteLink>
        </div>
      )}
      <div className="grid" style={{ marginTop: 12 }}>
        <Card className="span-12" title="Overall score over time" extra="1–5, from each debrief's frontmatter">
          {chrono.length === 0 ? (
            <Empty folder="wiki/career/mock-interviews/">No scored debriefs yet. The mock-interview skill records overall and per-dimension scores at the top of each debrief.</Empty>
          ) : (
            <LineChart labels={chrono.map((m) => `${fmtDate(m.date)} ${m.company ?? ""}`.trim())} series={[{ label: "Overall", data: chrono.map((m) => m.overall), slot: 1 }]} yMax={5} />
          )}
        </Card>
        {data.scored.length > 0 && (
          <Card className="span-12" title="Scorecards">
            <div style={{ overflowX: "auto" }}>
              <table className="data">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Company · format</th>
                    <th className="num">Overall</th>
                    {dims.map((d) => (
                      <th key={d} className="num" style={{ textTransform: "capitalize" }}>
                        {d}
                      </th>
                    ))}
                    <th>Verdict (you said)</th>
                  </tr>
                </thead>
                <tbody>
                  {data.scored.map((m) => (
                    <tr key={m.path}>
                      <td className="nowrap">
                        <NoteLink path={m.path}>{fmtDate(m.date)}</NoteLink>
                      </td>
                      <td>
                        {m.company ?? "–"} {m.format && <span className="muted">· {m.format}</span>}
                      </td>
                      <td className="num">{m.overall}</td>
                      {dims.map((d) => (
                        <td key={d} className="num">
                          {m.dimensions[d] ?? "–"}
                        </td>
                      ))}
                      <td>
                        {m.verdict ?? "–"}
                        {m.self_verdict && <span className="muted"> ({m.self_verdict})</span>}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
        {data.unscored.length > 0 && (
          <Card className="span-12" title="Prep notes without scores">
            <ul className="list">
              {data.unscored.map((m) => (
                <li key={m.path}>
                  <NoteLink path={m.path}>{m.title}</NoteLink>
                </li>
              ))}
            </ul>
          </Card>
        )}
      </div>
    </>
  );
}
