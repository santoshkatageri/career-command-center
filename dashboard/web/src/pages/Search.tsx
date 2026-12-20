import { useSearchParams } from "react-router-dom";
import { useApi } from "../api";
import { Empty, NoteLink } from "../components/ui";

export default function SearchPage() {
  const [params] = useSearchParams();
  const q = params.get("q") ?? "";
  const { data, error } = useApi<{ q: string; results: { path: string; title: string; snippet: string }[] }>(
    q.length >= 2 ? `/api/search?q=${encodeURIComponent(q)}` : null,
  );
  return (
    <>
      <h1>Search: {q}</h1>
      {error && <div className="error">{error}</div>}
      {data && data.results.length === 0 && <Empty>No notes match.</Empty>}
      {data && (
        <ul className="list card">
          {data.results.map((r) => (
            <li key={r.path}>
              <div className="grow">
                <NoteLink path={r.path}>{r.title}</NoteLink>
                <div className="small muted">{r.path}</div>
                {r.snippet && <div className="small">…{r.snippet}…</div>}
              </div>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
