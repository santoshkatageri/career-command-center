import { useSearchParams } from "react-router-dom";
import { useApi } from "../api";
import type { NoteView } from "../types";

function show(v: unknown): string {
  if (v === null || v === undefined) return "";
  if (typeof v === "object") return JSON.stringify(v);
  return String(v);
}

export default function NotePage() {
  const [params] = useSearchParams();
  const path = params.get("path");
  const { data, error } = useApi<NoteView>(path ? `/api/note?path=${encodeURIComponent(path)}` : null);
  if (!path) return <div className="muted">No note selected.</div>;
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const meta = Object.entries(data.meta).filter(([, v]) => show(v) !== "");

  return (
    <article>
      <div className="row" style={{ justifyContent: "space-between", alignItems: "baseline" }}>
        <div>
          <div className="small muted">{data.path}</div>
          <h1>{data.title}</h1>
        </div>
        <a href={data.obsidian_url}>Open in Obsidian</a>
      </div>
      {data.meta_error && <div className="notice">This note's frontmatter doesn't parse: {data.meta_error}</div>}
      {meta.length > 0 && (
        <table className="meta-table small" style={{ margin: "10px 0 16px" }}>
          <tbody>
            {meta.map(([k, v]) => (
              <tr key={k}>
                <td>{k}</td>
                <td>{show(v)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {/* The server renders markdown with raw HTML disabled. */}
      <div className="note-body card" dangerouslySetInnerHTML={{ __html: data.html }} />
    </article>
  );
}
