import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import type { Application, Fit } from "../types";

export function Card({ title, extra, children, className = "" }: { title?: ReactNode; extra?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`card ${className}`}>
      {(title || extra) && (
        <div className="card-head">
          {title && <h2>{title}</h2>}
          {extra && <div className="small muted">{extra}</div>}
        </div>
      )}
      {children}
    </section>
  );
}

/** Shown where a skill hasn't written anything yet. Names the folder it reads. */
export function Empty({ children, folder }: { children?: ReactNode; folder?: string }) {
  return (
    <div className="empty">
      {children ?? "No data yet."}
      {folder && (
        <div className="small">
          Reads <code>{folder}</code>
        </div>
      )}
    </div>
  );
}

const STAGE_TONE: Record<string, string> = {
  Saved: "",
  Applied: "info",
  Screen: "warn",
  Interview: "warn",
  Offer: "good",
  Rejected: "bad",
  Withdrawn: "",
};

export function StageBadge({ stage }: { stage: string }) {
  return <span className={`badge ${STAGE_TONE[stage] ?? ""}`}>{stage}</span>;
}

export function fitText(fit: Fit | null): string | null {
  if (!fit) return null;
  const parts: string[] = [];
  if (fit.label) parts.push(fit.label);
  if (fit.score !== null) parts.push(fit.scale ? `${fit.score}/${fit.scale}` : `${fit.score}`);
  return parts.join(" · ");
}

export function FitBadge({ fit }: { fit: Fit | null }) {
  const t = fitText(fit);
  if (!t || !fit) return null;
  const strong = fit.label === "High" || (fit.score !== null && fit.scale !== null && fit.score / fit.scale >= 0.8);
  const title = fit.source === "shortlist" ? `From the ${fit.scored} shortlist (not in the note yet)` : fit.gap ? `Gap: ${fit.gap}` : "Fit from the note";
  return (
    <span className={`badge ${strong ? "good" : ""}`} title={title}>
      fit {t}
      {fit.source === "shortlist" ? "*" : ""}
    </span>
  );
}

export function NoteLink({ path, children }: { path: string; children: ReactNode }) {
  return <Link to={`/note?path=${encodeURIComponent(path)}`}>{children}</Link>;
}

export function fmtDate(iso: string | null | undefined): string {
  if (!iso) return "";
  const d = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString(undefined, { day: "numeric", month: "short" });
}

export function weekLabel(iso: string): string {
  return fmtDate(iso);
}

export function AppLine({ app, onEdit, right }: { app: Application; onEdit?: (a: Application) => void; right?: ReactNode }) {
  return (
    <li>
      <div className="grow">
        <div className="title">
          <NoteLink path={app.id}>{app.company}</NoteLink> <span className="muted">· {app.role || app.name}</span>
        </div>
        {app.next_action && <div className="small muted">{app.next_action}</div>}
        <div className="row small" style={{ marginTop: 3, flexWrap: "wrap" }}>
          <StageBadge stage={app.stage} />
          <FitBadge fit={app.fit} />
          {right}
        </div>
      </div>
      {onEdit && (
        <button onClick={() => onEdit(app)} className="small">
          Update
        </button>
      )}
    </li>
  );
}
