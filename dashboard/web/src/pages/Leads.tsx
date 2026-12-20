import { useState } from "react";
import { useApi } from "../api";
import { useEditor } from "../App";
import { QueueActions } from "../components/QueueActions";
import { Card, Empty, FitBadge, fmtDate, NoteLink } from "../components/ui";
import type { Lead } from "../types";

interface LeadsData {
  leads: Lead[];
  unconfirmed: { name: string; date: string | null; shortlist: string }[];
  stale_days: number;
}

const VERIFY_TONE = { verified: "good", stale: "warn", unverified: "bad" } as const;

function LeadCard({ lead, onChanged, onEdit }: { lead: Lead; onChanged: () => void; onEdit: () => void }) {
  const a = lead.app;
  const [dropping, setDropping] = useState(false);
  const [reason, setReason] = useState("");
  return (
    <div className="qcard" style={{ opacity: lead.snoozed ? 0.6 : 1 }}>
      <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
        <div style={{ minWidth: 0 }}>
          <div style={{ fontWeight: 600 }}>
            <NoteLink path={a.id}>{a.company}</NoteLink> <span className="muted">· {a.role}</span>
          </div>
          <div className="small muted">
            {a.req_id ? `Req ${a.req_id} · ` : ""}
            {[a.location, a.work_mode].filter(Boolean).join(" · ") || "Work setup not stated"}
            {a.compensation ? ` · ${a.compensation}` : ""}
          </div>
        </div>
        <div className="row small" style={{ gap: 4, flexWrap: "wrap", justifyContent: "flex-end" }}>
          <span className={`badge ${VERIFY_TONE[lead.verification]}`}>
            {lead.verification === "unverified" ? "link not verified" : `${lead.verification} ${fmtDate(a.verified)}`}
          </span>
          <FitBadge fit={a.fit} />
        </div>
      </div>
      <div className="small" style={{ marginTop: 6 }}>
        {a.apply_url ? (
          <>
            Official apply link:{" "}
            <a href={a.apply_url} target="_blank" rel="noopener noreferrer">
              {(() => {
                try {
                  return new URL(a.apply_url).host;
                } catch {
                  return a.apply_url;
                }
              })()}
            </a>
          </>
        ) : (
          <span className="muted">No apply link recorded.</span>
        )}
        <span className="muted"> · found via {lead.sources.join(", ")}</span>
        {lead.duplicates.length > 0 && <span className="muted"> · merged {lead.duplicates.length + 1} notes</span>}
      </div>
      {a.blocker && (
        <div className="small" style={{ marginTop: 4 }}>
          <strong>Blocker:</strong> {a.blocker}
        </div>
      )}
      {lead.conflicts.length > 0 && (
        <div className="conflict">
          <strong>Check before tailoring:</strong>
          <ul style={{ margin: "4px 0 0 16px", padding: 0 }}>
            {lead.conflicts.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="row" style={{ marginTop: 8, justifyContent: "space-between", flexWrap: "wrap" }}>
        <QueueActions
          app={a}
          onChanged={onChanged}
          done={false}
          extra={(run, disabled) => (
            <>
              <button disabled={disabled} onClick={() => run({ action: "verified" })} title="You opened the link and it's live">
                I checked the link
              </button>
              {!dropping ? (
                <button disabled={disabled} onClick={() => setDropping(true)}>
                  Drop
                </button>
              ) : (
                <span className="row" style={{ gap: 4 }}>
                  <input placeholder="Why? (optional)" value={reason} onChange={(e) => setReason(e.target.value)} style={{ width: 170 }} />
                  <button disabled={disabled} onClick={() => run({ action: "drop", reason })}>
                    Drop it
                  </button>
                  <button className="link" onClick={() => setDropping(false)}>
                    Cancel
                  </button>
                </span>
              )}
            </>
          )}
        />
        <button className="link small" onClick={onEdit}>
          Edit details
        </button>
      </div>
    </div>
  );
}

export default function Leads() {
  const { data, error, reload } = useApi<LeadsData>("/api/leads");
  const editor = useEditor(reload);
  const [show, setShow] = useState<"all" | "verified" | "conflicts">("all");
  if (error) return <div className="error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;
  const leads = data.leads.filter((l) => (show === "all" ? true : show === "verified" ? l.verification === "verified" : l.conflicts.length > 0));
  const counts = {
    verified: data.leads.filter((l) => l.verification === "verified").length,
    conflicts: data.leads.filter((l) => l.conflicts.length > 0).length,
  };

  return (
    <>
      <h1>Lead inbox</h1>
      <p className="small muted">
        Saved roles from the job agents and recruiter messages, merged by employer and requisition ID. Nothing is applied for or sent from here: "Open job" only opens the
        link, and the buttons only record what you did in the note.
      </p>
      <div className="row" style={{ margin: "8px 0 14px" }}>
        {(
          [
            ["all", `All (${data.leads.length})`],
            ["verified", `Verified in ${data.stale_days} days (${counts.verified})`],
            ["conflicts", `Conflicting details (${counts.conflicts})`],
          ] as const
        ).map(([k, label]) => (
          <button key={k} className={show === k ? "primary" : ""} onClick={() => setShow(k)}>
            {label}
          </button>
        ))}
      </div>
      <div className="grid">
        <div className="span-8" style={{ display: "grid", gap: 10, alignContent: "start" }}>
          {leads.length === 0 ? (
            <Empty folder="trackers/applications/ (stage Saved)">No leads match.</Empty>
          ) : (
            leads.map((l) => <LeadCard key={l.app.id} lead={l} onChanged={reload} onEdit={() => editor.open(l.app)} />)
          )}
        </div>
        <Card className="span-4" title="In shortlists, no note yet">
          {data.unconfirmed.length === 0 ? (
            <Empty>Every recent shortlisted role has a note.</Empty>
          ) : (
            <ul className="list">
              {data.unconfirmed.map((u) => (
                <li key={u.name + u.date}>
                  <div className="grow">
                    {u.name}
                    <div className="small muted">
                      <NoteLink path={u.shortlist}>shortlist {fmtDate(u.date)}</NoteLink>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
      {editor.drawer}
    </>
  );
}
