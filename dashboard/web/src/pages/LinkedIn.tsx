import { useApi } from "../api";
import { Card, Empty, fmtDate, NoteLink } from "../components/ui";
import type { Digest, Post } from "../types";

interface LinkedInData {
  has_data: boolean;
  posts: Post[];
  status_counts: Record<string, number>;
  digests: Digest[];
  seen_count: number;
  daily_target: { min: number; max: number };
}

const TONE: Record<string, string> = { draft: "", approved: "info", scheduled: "warn", posted: "good", skipped: "" };

export default function LinkedIn() {
  const { data, error } = useApi<LinkedInData>("/api/linkedin");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const drafted = Object.values(data.status_counts).reduce((a, b) => a + b, 0);
  const approved = (data.status_counts.approved ?? 0) + (data.status_counts.scheduled ?? 0) + (data.status_counts.posted ?? 0);

  return (
    <>
      <h1>LinkedIn</h1>
      <p className="small muted">Read-only. Nothing is posted from here; approvals stay in the skill's own flow.</p>
      <div className="grid">
        <Card className="span-12" title="Post pipeline">
          <div className="stats">
            {Object.entries(data.status_counts).map(([k, v]) => (
              <div className="stat" key={k}>
                <div className="v">{v}</div>
                <div className="l">{k}</div>
              </div>
            ))}
            <div className="stat">
              <div className="v">{drafted ? `${Math.round((approved / drafted) * 100)}%` : "–"}</div>
              <div className="l">approval rate</div>
            </div>
          </div>
        </Card>
        <Card className="span-6" title="Posts" extra="trackers/content/linkedin-posts/">
          {data.posts.length === 0 ? (
            <Empty folder="trackers/content/linkedin-posts/">No drafts yet. The daily-draft run writes one file a day.</Empty>
          ) : (
            <ul className="list">
              {data.posts.map((p) => (
                <li key={p.path}>
                  <span className="small muted nowrap">{fmtDate(p.date)}</span>
                  <div className="grow">
                    <NoteLink path={p.path}>{p.hook || "(no text)"}</NoteLink>
                    <div className="small muted">
                      {[p.kind, p.chars ? `${p.chars} chars` : null, p.scheduled_for ? `scheduled ${p.scheduled_for}` : null].filter(Boolean).join(" · ")}
                      {p.post_url && (
                        <>
                          {" · "}
                          <a href={p.post_url} target="_blank" rel="noopener noreferrer">
                            live post
                          </a>
                        </>
                      )}
                    </div>
                  </div>
                  <span className={`badge ${TONE[p.status] ?? ""}`}>{p.status}</span>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card className="span-6" title="Comment suggestions" extra={`target ${data.daily_target.min}–${data.daily_target.max} a day · ${data.seen_count} seen`}>
          {data.digests.length === 0 ? (
            <Empty folder="trackers/content/engagement/">No engagement digests yet. The hourly scan writes one file a day.</Empty>
          ) : (
            data.digests.slice(0, 7).map((d) => (
              <div key={d.path} style={{ marginBottom: 12 }}>
                <h3 className="row" style={{ justifyContent: "space-between" }}>
                  <NoteLink path={d.path}>{fmtDate(d.date)}</NoteLink>
                  <span className={`badge ${d.count < data.daily_target.min ? "warn" : "good"}`}>{d.count} suggestions</span>
                </h3>
                <ul className="list">
                  {d.items.map((it, i) => (
                    <li key={i}>
                      <span className={`badge ${it.score >= 6 ? "good" : ""}`}>{it.score}/10</span>
                      <div className="grow">
                        {it.url ? (
                          <a href={it.url} target="_blank" rel="noopener noreferrer">
                            {it.title}
                          </a>
                        ) : (
                          it.title
                        )}
                        <div className="small muted">
                          {[it.author, it.lower_scoring ? "lower-scoring top-up" : null, it.posted ? "you commented" : null].filter(Boolean).join(" · ")}
                        </div>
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
