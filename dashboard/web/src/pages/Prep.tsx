import { useApi } from "../api";
import { useEditor } from "../App";
import { Card, Empty, fmtDate, NoteLink, StageBadge } from "../components/ui";
import type { PrepCard } from "../types";

export default function Prep() {
  const { data, error, reload } = useApi<{ story_bank: string | null; story_count: number; cards: PrepCard[] }>("/api/prep");
  const editor = useEditor(reload);
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;

  return (
    <>
      <h1>Interview prep</h1>
      <p className="small muted">
        One card per role in Screen or Interview. Stories are ranked by how many words they share with the role and its job description
        {data.story_bank ? (
          <>
            {" "}
            from <NoteLink path={data.story_bank}>your story bank</NoteLink> ({data.story_count} stories).
          </>
        ) : (
          ". No story bank found; set STORY_BANK in .env."
        )}
      </p>
      {data.cards.length === 0 ? (
        <Empty>No role is in Screen or Interview right now.</Empty>
      ) : (
        <div className="grid">
          {data.cards.map((c) => (
            <Card
              key={c.app.id}
              className="span-6"
              title={
                <>
                  <NoteLink path={c.app.id}>{c.app.company}</NoteLink> <span className="muted" style={{ fontWeight: 400 }}>· {c.app.role}</span>
                </>
              }
              extra={
                <span className="row" style={{ gap: 6 }}>
                  <StageBadge stage={c.app.stage} />
                  {c.app.interview_date && <span className="badge warn">interview {fmtDate(c.app.interview_date)}</span>}
                </span>
              }
            >
              <h3>Job description</h3>
              {c.jd ? (
                <div className="small" style={{ whiteSpace: "pre-wrap", maxHeight: 160, overflow: "auto" }}>
                  {c.jd}
                </div>
              ) : (
                <div className="small muted">
                  No JD in the note. Paste it under a <code>## Job description</code> heading.
                </div>
              )}
              {c.app.job_url && (
                <div className="small" style={{ marginTop: 4 }}>
                  <a href={c.app.job_url} target="_blank" rel="noopener noreferrer">
                    Posting
                  </a>
                </div>
              )}

              <h3 style={{ marginTop: 12 }}>Strongest stories for this role</h3>
              {c.stories.length === 0 ? (
                <div className="small muted">No stories found.</div>
              ) : (
                c.stories.map((s) => (
                  <div key={s.id} className="story small">
                    <strong>
                      {s.id}: {s.title}
                    </strong>
                    {s.matched.length > 0 && <span className="muted"> · matches {s.matched.join(", ")}</span>}
                    {s.summary && <div style={{ marginTop: 3 }}>{s.summary}</div>}
                  </div>
                ))
              )}

              <h3 style={{ marginTop: 12 }}>Practice question</h3>
              {c.question ? (
                <div className="small">
                  <div>{c.question.text}</div>
                  <div className="muted">Answer with: {c.question.answer_with}</div>
                </div>
              ) : (
                <div className="small muted">No question map in the story bank.</div>
              )}
              {c.last_mock && (
                <div className="small muted" style={{ marginTop: 8 }}>
                  Last mock for {c.app.company}: {c.last_mock.overall}/5 on <NoteLink path={c.last_mock.path}>{fmtDate(c.last_mock.date)}</NoteLink>
                  {c.last_mock.priority_move && `. Priority move: ${c.last_mock.priority_move}`}
                </div>
              )}
              <div style={{ marginTop: 10 }}>
                <button className="small" onClick={() => editor.open(c.app)}>
                  Update stage or interview date
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}
      {editor.drawer}
    </>
  );
}
