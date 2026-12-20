import { useState } from "react";
import { useApi } from "../api";
import { BarChart } from "../components/charts";
import { Card, weekLabel } from "../components/ui";
import type { FunnelData } from "../types";

const STEPS = ["Applied", "Screen", "Interview", "Offer"];

export default function FunnelPage() {
  const [weeks, setWeeks] = useState(12);
  const { data, error } = useApi<FunnelData>(`/api/funnel?weeks=${weeks}`);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const labels = data.weeks.map(weekLabel);
  const reached = data.funnel.reached;
  const pct = (v: number | null) => (v === null ? "–" : `${Math.round(v * 100)}%`);
  const fit = Object.entries(data.fit).sort((a, b) => b[1] - a[1]);

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1>Funnel</h1>
        <div className="row">
          {[8, 12, 26].map((w) => (
            <button key={w} onClick={() => setWeeks(w)} className={w === weeks ? "primary" : ""}>
              {w} weeks
            </button>
          ))}
        </div>
      </div>
      <div className="grid" style={{ marginTop: 12 }}>
        <Card className="span-5" title="Conversion">
          <table className="data">
            <thead>
              <tr>
                <th>Stage reached</th>
                <th className="num">Roles</th>
                <th className="num">From previous</th>
              </tr>
            </thead>
            <tbody>
              {STEPS.map((s, i) => {
                const prev = i === 0 ? null : reached[STEPS[i - 1]];
                return (
                  <tr key={s}>
                    <td>{s}</td>
                    <td className="num">{reached[s]}</td>
                    <td className="num">{prev ? `${Math.round((reached[s] / prev) * 100)}%` : "–"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <p className="small muted">
            {data.funnel.note} Dated in the note: {STEPS.map((st) => `${st} ${data.funnel.dated_in_note[st]}/${reached[st]}`).join(", ")}.
          </p>
        </Card>
        <Card className="span-7" title="Roles by current stage">
          <BarChart labels={Object.keys(data.funnel.by_stage)} series={[{ label: "Roles", data: Object.values(data.funnel.by_stage), slot: 1 }]} height={200} />
        </Card>
        <Card className="span-12" title="Weekly activity" extra="weeks start Monday">
          <BarChart
            labels={labels}
            series={[
              { label: "Shortlisted by agents", data: data.series.shortlisted, slot: 1 },
              { label: "Added to tracker", data: data.series.added, slot: 2 },
              { label: "Applied", data: data.series.applied, slot: 3 },
            ]}
            height={260}
          />
        </Card>
        <Card className="span-7" title="Conversion by application channel" extra="how you applied">
          {data.channels.length === 0 ? (
            <p className="muted">No applications yet.</p>
          ) : (
            <table className="data">
              <thead>
                <tr>
                  <th>Channel</th>
                  <th className="num">Applied</th>
                  <th className="num">Screen</th>
                  <th className="num">Interview</th>
                  <th className="num">Applied → screen</th>
                  <th className="num">Applied → interview</th>
                </tr>
              </thead>
              <tbody>
                {data.channels.map((c) => (
                  <tr key={c.channel}>
                    <td>{c.channel}</td>
                    <td className="num">{c.applied}</td>
                    <td className="num">{c.screen}</td>
                    <td className="num">{c.interview}</td>
                    <td className="num">{pct(c.to_screen)}</td>
                    <td className="num">{pct(c.to_interview)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <p className="small muted">
            From each note's <code>application_channel</code> (referral, recruiter or agency, anything else counts as direct). Small numbers: treat a rate on fewer than
            10 applications as a hint, not a finding.
          </p>
        </Card>
        <Card className="span-12" title="Where roles were found" extra="discovery, kept separate from the application channel">
          <table className="data">
            <thead>
              <tr>
                <th>Found via</th>
                <th className="num">Roles</th>
                <th className="num">Applied</th>
                <th className="num">Screen</th>
                <th className="num">Interview</th>
              </tr>
            </thead>
            <tbody>
              {data.discovery.map((d) => (
                <tr key={d.source}>
                  <td>{d.source}</td>
                  <td className="num">{d.found}</td>
                  <td className="num">{d.applied}</td>
                  <td className="num">{d.screen}</td>
                  <td className="num">{d.interview}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="small muted">From each note's <code>source</code> field.</p>
        </Card>
        <Card className="span-5" title="Fit scores">
          <BarChart labels={fit.map(([k]) => k)} series={[{ label: "Roles", data: fit.map(([, v]) => v), slot: 1 }]} horizontal height={Math.max(120, fit.length * 34)} />
        </Card>
      </div>
    </>
  );
}
