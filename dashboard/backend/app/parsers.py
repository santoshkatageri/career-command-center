"""Turn vault notes into plain dicts for the API.

Each parser prefers structured frontmatter (the fields the career skills write,
see dashboard/README.md) and falls back to the prose formats older notes use.
A parser never guesses a value it can't find: missing data comes back as None
so the UI can say "no data yet" instead of showing a made-up number.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import PurePosixPath
from typing import Any, Iterable

from .vault import Note, Vault, to_date, to_number, text

# ---- vault layout (paths the career skills write) -------------------------
APPLICATIONS_DIR = "trackers/applications"
SHORTLISTS_DIR = "wiki/career/agent-shortlists"
RUNS_DIR = "trackers/runs"
RAW_RUNS_DIR = "raw/career/agent-runs"
LEARNING_DIR = "trackers/learning"
CERTS_DIR = "wiki/learning/certs"
MOCKS_DIR = "wiki/career/mock-interviews"
POSTS_DIR = "trackers/content/linkedin-posts"
ENGAGEMENT_DIR = "trackers/content/engagement"

STAGES = ["Saved", "Applied", "Screen", "Interview", "Offer", "Rejected", "Withdrawn"]
CLOSED_STAGES = {"Rejected", "Withdrawn"}
MOCK_DIMENSIONS = [
    "substance",
    "structure",
    "relevance",
    "credibility",
    "differentiation",
    "technical",
]
POST_STATUSES = ["draft", "approved", "scheduled", "posted", "skipped"]

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
BULLET_KV_RE = re.compile(r"^\s*[-*]\s+\*{0,2}([A-Za-z][A-Za-z0-9 /_-]{0,30}?)\*{0,2}\s*:\s*(.*)$")
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
FIT_RE = re.compile(r"fit\s*(\d+(?:\.\d+)?)\s*/\s*(\d+)", re.I)
DATE_IN_TEXT_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


# ---- small markdown helpers -----------------------------------------------
def sections(body: str) -> list[tuple[int, str, list[str]]]:
    """Split a body into (level, heading, lines). Text before the first
    heading is returned with level 0 and an empty heading."""
    out: list[tuple[int, str, list[str]]] = [(0, "", [])]
    in_code = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = None if in_code else HEADING_RE.match(line)
        if m:
            out.append((len(m.group(1)), m.group(2).strip(), []))
        else:
            out[-1][2].append(line)
    return out


def find_section(body: str, name: str) -> list[str] | None:
    want = name.lower()
    for _level, heading, lines in sections(body):
        if heading.lower() == want:
            return lines
    return None


def split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells = re.split(r"(?<!\\)\|", s)
    return [c.strip().replace("\\|", "|") for c in cells]


def parse_table(lines: Iterable[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in lines:
        if not line.strip().startswith("|"):
            if rows:
                break
            continue
        cells = split_row(line)
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows[1:] if rows else []  # drop the header row


def bullets_kv(lines: Iterable[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in lines:
        m = BULLET_KV_RE.match(line)
        if m:
            key = m.group(1).strip().lower()
            out.setdefault(key, m.group(2).strip())
    return out


def first_paragraph(body: str) -> str:
    para: list[str] = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            if para:
                break
            continue
        if s.startswith(("#", ">", "|", "[[", "---", "<!--")):
            if para:
                break
            continue
        para.append(s)
    return " ".join(para)


def date_from_name(note: Note) -> date | None:
    return to_date(note.stem)


def iso(d: date | None) -> str | None:
    return d.isoformat() if d else None


def week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


# ---- applications ---------------------------------------------------------
def parse_activity(body: str) -> list[dict[str, Any]]:
    lines = find_section(body, "Activity log")
    if lines is None:
        return []
    out = []
    for cells in parse_table(lines):
        cells = cells + [""] * (3 - len(cells))
        d = to_date(cells[0])
        out.append(
            {
                "date": d.isoformat() if d else None,
                "action": cells[1],
                "outcome": cells[2],
            }
        )
    return out


def fit_from_meta(meta: dict[str, Any]) -> dict[str, Any] | None:
    raw = meta.get("fit")
    label = None
    score = to_number(meta.get("fit_score"))
    if isinstance(raw, str) and raw.strip().capitalize() in {"High", "Medium", "Low", "Skip"}:
        label = raw.strip().capitalize()
    elif raw not in (None, ""):
        score = score if score is not None else to_number(raw)
    if label is None and score is None:
        return None
    scale = to_number(meta.get("fit_scale")) or (5.0 if score is not None and score <= 5 else 100.0 if score is not None else None)
    return {
        "label": label,
        "score": score,
        "scale": scale,
        "gap": text(meta.get("fit_gap")) or None,
        "scored": text(meta.get("fit_date") or meta.get("scored")) or None,
        "source": "note",
    }


def shortlist_fits(vault: Vault) -> dict[str, dict[str, Any]]:
    """Latest fit score each role got in an agent shortlist, by note name."""
    fits: dict[str, dict[str, Any]] = {}
    for sl in sorted(parse_shortlists(vault), key=lambda s: s["date"] or ""):
        for item in sl["top"]:
            if item["score"] is not None:
                fits[item["name"]] = {
                    "label": None,
                    "score": item["score"],
                    "scale": item["scale"],
                    "gap": None,
                    "scored": sl["date"],
                    "source": "shortlist",
                }
    return fits


MILESTONES = [("applied", "Applied"), ("screened", "Screen"), ("interviewed", "Interview"), ("offered", "Offer")]
STAGE_RANK = {"Saved": 0, "Applied": 1, "Screen": 2, "Interview": 3, "Offer": 4}
ACTIVITY_HINTS = {
    "screened": re.compile(r"\b(screen|screening|recruiter call|phone call|intro call|first conversation)\b", re.I),
    "interviewed": re.compile(r"\b(interview|round \d|technical round|onsite|hiring manager|panel)\b", re.I),
    "offered": re.compile(r"\boffer (received|made|letter|extended)\b", re.I),
}
NOT_HAPPENED = re.compile(r"\b(not yet|no next round|awaiting|await|scheduled for|invit|booked|reminder|archived)\b", re.I)


def milestones(meta: dict[str, Any], stage: str, activity: list[dict[str, Any]]) -> dict[str, dict[str, Any] | None]:
    """Dated milestones, so an interview still counts after a rejection.

    Order of trust: a date in the note's frontmatter; then an Activity log row
    that says it happened; then the current stage (date unknown)."""
    out: dict[str, dict[str, Any] | None] = {}
    for key, stage_name in MILESTONES:
        d = to_date(meta.get(key))
        if d:
            out[key] = {"date": d.isoformat(), "source": "note"}
            continue
        hit = None
        pattern = ACTIVITY_HINTS.get(key)
        if pattern:
            for row in activity:
                blob = f"{row['action']} {row['outcome']}"
                if row["date"] and pattern.search(blob) and not NOT_HAPPENED.search(row["action"]):
                    hit = row["date"]
                    break
        if hit:
            out[key] = {"date": hit, "source": "activity"}
        elif STAGE_RANK.get(stage, -1) >= STAGE_RANK[stage_name]:
            out[key] = {"date": None, "source": "stage"}
        else:
            out[key] = None
    # A later milestone implies the earlier ones happened.
    keys = [k for k, _ in MILESTONES]
    for i in range(len(keys) - 1, 0, -1):
        if out[keys[i]] and not out[keys[i - 1]]:
            out[keys[i - 1]] = {"date": None, "source": "implied"}
    closed = to_date(meta.get("closed") or meta.get("rejection_date"))
    out["closed"] = {"date": closed.isoformat(), "source": "note"} if closed else None
    return out


def channel_bucket(channel: str, source: str) -> str:
    """How the application went in (not where the job was found)."""
    c = channel.lower()
    if "referr" in c:
        return "Referral"
    if "recruit" in c or "agency" in c or "inbound" in c or "headhunt" in c:
        return "Recruiter"
    if c:
        return "Direct"
    s = source.lower()
    if "referr" in s:
        return "Referral"
    if "recruit" in s:
        return "Recruiter"
    return "Unknown"


def discovery_bucket(source: str) -> str:
    """Where the job was found."""
    s = source.lower()
    for needle, label in (
        ("naukri", "Naukri"),
        ("ashby", "Ashby"),
        ("instahyre", "Instahyre"),
        ("wellfound", "Wellfound"),
        ("job-skill", "job-skill run"),
        ("agent", "Daily job agent"),
        ("shortlist", "Daily job agent"),
        ("linkedin", "LinkedIn"),
        ("referr", "Referral"),
        ("recruit", "Recruiter message"),
        ("gmail", "Recruiter message"),
        ("email", "Recruiter message"),
    ):
        if needle in s:
            return label
    return "Other / manual"


def _as_list(value: Any) -> list[str]:
    if value in (None, ""):
        return []
    if isinstance(value, list):
        return [text(v) for v in value if text(v)]
    return [text(value)]


def parse_application(note: Note, fallback_fits: dict[str, dict[str, Any]], today: date) -> dict[str, Any]:
    m = note.meta
    activity = parse_activity(note.body)
    applied = to_date(m.get("applied"))
    action_date = to_date(m.get("action_date"))
    act_dates = [to_date(a["date"]) for a in activity if a["date"]]
    act_dates = [d for d in act_dates if d]
    source_dates = [to_date(s) for s in DATE_IN_TEXT_RE.findall(text(m.get("source")))]
    candidates = [d for d in act_dates + [applied] + source_dates if d]
    first_seen = min(candidates) if candidates else note.mtime_date
    last_activity = max(act_dates) if act_dates else None
    stage = text(m.get("stage")).capitalize() or "Saved"
    if stage not in STAGES:
        stage = text(m.get("stage")) or "Saved"
    fit = fit_from_meta(m) or fallback_fits.get(note.stem)
    channel = text(m.get("application_channel"))
    source = text(m.get("source"))
    verified = to_date(m.get("verified"))
    return {
        "id": note.path,
        "name": note.stem,
        "company": text(m.get("company")) or note.stem.split(" - ")[0],
        "role": text(m.get("role")),
        "stage": stage,
        "applied": applied.isoformat() if applied else None,
        "action_date": action_date.isoformat() if action_date else None,
        "next_action": text(m.get("next_action")),
        "job_url": text(m.get("job_url")) or None,
        "location": text(m.get("location")),
        "work_mode": text(m.get("work_mode")),
        "compensation": text(m.get("compensation")),
        "channel": channel,
        "channel_bucket": channel_bucket(channel, source),
        "discovery": discovery_bucket(source),
        "contact": text(m.get("contact")),
        "source": source,
        "req_id": text(m.get("req_id")) or None,
        "apply_url": text(m.get("apply_url")) or text(m.get("job_url")) or None,
        "verified": verified.isoformat() if verified else None,
        "blocker": text(m.get("blocker")) or (fit or {}).get("gap") or None,
        "conflicts": _as_list(m.get("conflicts")),
        "milestones": milestones(m, stage, activity),
        "interview_date": iso(to_date(m.get("interview_date"))),
        "jd": jd_excerpt(note.body),
        "resume_version": text(m.get("resume_version")),
        "fit": fit,
        "first_seen": first_seen.isoformat(),
        "age_days": (today - first_seen).days,
        "last_activity": last_activity.isoformat() if last_activity else None,
        "activity": activity,
        "mtime_ns": str(note.mtime_ns),
        "meta_error": note.meta_error,
    }


def parse_applications(vault: Vault, today: date) -> list[dict[str, Any]]:
    fits = shortlist_fits(vault)
    return [parse_application(n, fits, today) for n in vault.notes(APPLICATIONS_DIR)]


JD_SECTIONS = ("job description", "role details", "requirements", "key requirements", "about the role", "why this role")


def jd_excerpt(body: str, limit: int = 900) -> str:
    for want in JD_SECTIONS:
        for _level, heading, lines in sections(body):
            if heading.lower().startswith(want):
                t = "\n".join(l for l in lines if l.strip()).strip()
                if t:
                    return t[:limit]
    return ""


# ---- shortlists -----------------------------------------------------------
def parse_shortlist(note: Note) -> dict[str, Any]:
    d = to_date(note.meta.get("updated")) or date_from_name(note)
    top: list[dict[str, Any]] = []
    maybes = 0
    section = ""
    for line in note.body.splitlines():
        h = HEADING_RE.match(line)
        if h:
            section = h.group(2).lower()
            continue
        s = line.strip()
        if not s.startswith(("- ", "* ")):
            continue
        if section.startswith("maybe"):
            maybes += 1
            continue
        # Only the "Top roles" section (or a note with no sections) lists roles.
        if section and not section.startswith(("top", "shortlist", "roles")):
            continue
        link = WIKILINK_RE.search(s)
        fit = FIT_RE.search(s)
        if link:
            top.append(
                {
                    "name": link.group(1).strip(),
                    "score": float(fit.group(1)) if fit else None,
                    "scale": float(fit.group(2)) if fit else None,
                }
            )
    counts = re.search(r"(\d+)\s+postings?\s+read:\s*(\d+)\s+notes?,\s*(\d+)\s+maybes?,\s*(\d+)\s+skipped", note.body, re.I)
    return {
        "path": note.path,
        "title": text(note.meta.get("title")) or note.stem,
        "date": d.isoformat() if d else None,
        "summary": first_paragraph(note.body),
        "top": top,
        "maybes": maybes,
        "read": int(counts.group(1)) if counts else None,
        "skipped": int(counts.group(4)) if counts else None,
    }


def parse_shortlists(vault: Vault) -> list[dict[str, Any]]:
    out = [parse_shortlist(n) for n in vault.notes(SHORTLISTS_DIR)]
    out.sort(key=lambda s: s["date"] or "", reverse=True)
    return out


# ---- run logs ---------------------------------------------------------------
RUN_HEAD_RE = re.compile(r"^(\d{1,2})[:.](\d{2})\s*(?:IST)?\s*[·|—–-]?\s*(.*)$")
PROBLEM_RE = re.compile(r"\b(fail(?:ed|ure)?|blocked|error|could not|couldn't)\b", re.I)


def parse_run_heading(heading: str) -> dict[str, str | None]:
    m = RUN_HEAD_RE.match(heading)
    time, rest = (f"{int(m.group(1)):02d}:{m.group(2)}", m.group(3)) if m else (None, heading)
    parts = [p.strip() for p in re.split(r"\s+[·|—–]\s+|\s+-\s+|\s*·\s*", rest) if p.strip()]
    skill = parts[0] if parts else None
    mode = " ".join(parts[1:]) or None
    if skill:
        pm = re.match(r"^([a-z][a-z0-9-]*)\b\s*(.*)$", skill)
        if pm and pm.group(2):
            extra = pm.group(2).strip()
            extra = re.sub(r"^\((.*)\)$", r"\1", extra)
            skill, mode = pm.group(1), " ".join(x for x in (extra, mode) if x) or None
    return {"time": time, "skill": skill, "mode": mode}


KNOWN_SKILLS = ("career-job-search", "linkedin-branding", "learning-schedule", "cert-exam-prep", "mock-interview", "career-retro", "job-skill")
BULLET_RUN_RE = re.compile(r"^[-*]\s+(\d{1,2})[:.](\d{2})\s*(?:IST)?\s*[:·-]?\s*(.+)$")


def bullet_runs(lines: list[str]) -> list[dict[str, Any]]:
    """Older one-line entries such as '- 09:05 IST: Naukri search. 4 roles saved.'"""
    out = []
    for i, line in enumerate(lines):
        m = BULLET_RUN_RE.match(line.strip())
        if not m:
            continue
        body = m.group(3).strip()
        skill = next((k for k in KNOWN_SKILLS if k in body), None)
        feedback = ""
        if i + 1 < len(lines) and lines[i + 1].strip().lower().startswith("feedback:"):
            feedback = lines[i + 1].split(":", 1)[1].strip()
        out.append(
            {
                "time": f"{int(m.group(1)):02d}:{m.group(2)}",
                "skill": skill or "manual",
                "mode": None,
                "status": "problem" if PROBLEM_RE.search(body) else "ok",
                "outcome": body,
                "wrote": "",
                "problems": "",
                "feedback": feedback,
            }
        )
    return out


def parse_run_log(note: Note) -> dict[str, Any]:
    d = to_date(note.meta.get("date")) or date_from_name(note)
    entries = []
    for level, heading, lines in sections(note.body):
        entries.extend(bullet_runs(lines))
        if level != 2:
            continue
        head = parse_run_heading(heading)
        kv = bullets_kv(lines)
        status = (kv.get("status") or "").lower()
        if not status:
            blob = " ".join(v for k, v in kv.items() if k not in {"feedback", "read"})
            status = "problem" if PROBLEM_RE.search(blob) or "failed" in kv or "blocked" in kv else "ok"
        entries.append(
            {
                **head,
                "status": status,
                "outcome": kv.get("outcome") or kv.get("result") or "",
                "wrote": kv.get("wrote") or kv.get("written") or kv.get("files") or "",
                "problems": kv.get("failed") or kv.get("blocked") or kv.get("problems") or "",
                "feedback": kv.get("feedback") or "",
            }
        )
    entries.sort(key=lambda e: e["time"] or "")
    return {"date": d.isoformat() if d else None, "path": note.path, "entries": entries}


def parse_runs(vault: Vault) -> dict[str, Any]:
    logs = [parse_run_log(n) for n in vault.notes(RUNS_DIR)]
    logs.sort(key=lambda r: r["date"] or "", reverse=True)
    captures = []
    for n in vault.notes(RAW_RUNS_DIR):
        d = date_from_name(n)
        title = next((h for lvl, h, _ in sections(n.body) if lvl == 1), n.stem)
        captures.append({"date": d.isoformat() if d else None, "path": n.path, "title": title})
    captures.sort(key=lambda r: (r["date"] or "", r["path"]), reverse=True)
    return {"logs": logs, "captures": captures, "has_logs": vault.exists(RUNS_DIR)}


# ---- learning ---------------------------------------------------------------
MINUTES_RE = re.compile(r"\((\d+(?:\.\d+)?)\s*(min|mins|minutes|m|h|hr|hrs|hours)\)", re.I)


def parse_learning_log(note: Note) -> dict[str, Any]:
    d = to_date(note.meta.get("date")) or date_from_name(note)
    blocks = []
    postable = ""
    for level, heading, lines in sections(note.body):
        if level != 2:
            continue
        if heading.lower().startswith("postable"):
            postable = " ".join(l.strip("-* ").strip() for l in lines if l.strip()).strip()
            continue
        mm = MINUTES_RE.search(heading)
        minutes = None
        if mm:
            val = float(mm.group(1))
            minutes = val * 60 if mm.group(2).lower().startswith("h") else val
        kv = bullets_kv(lines)
        title = MINUTES_RE.sub("", heading).strip()
        title = re.sub(r"^\d{1,2}[:.]\d{2}\s*", "", title)
        blocks.append(
            {
                "title": title,
                "minutes": minutes,
                "topic": kv.get("topic") or kv.get("task") or "",
                "evidence": kv.get("evidence") or "",
            }
        )
    meta_minutes = to_number(note.meta.get("minutes"))
    total = meta_minutes if meta_minutes is not None else sum(b["minutes"] or 0 for b in blocks)
    return {
        "date": d.isoformat() if d else None,
        "path": note.path,
        "minutes": total,
        "blocks": blocks,
        "postable": postable,
    }


def parse_learning(vault: Vault, today: date, weeks: int = 12) -> dict[str, Any]:
    logs = [parse_learning_log(n) for n in vault.notes(LEARNING_DIR)]
    logs = [l for l in logs if l["date"]]
    logs.sort(key=lambda l: l["date"], reverse=True)
    by_day = {}
    for l in logs:
        by_day[l["date"]] = by_day.get(l["date"], 0) + (l["minutes"] or 0)
    start = week_start(today) - timedelta(weeks=weeks - 1)
    days = []
    d = start
    while d <= today:
        key = d.isoformat()
        days.append({"date": key, "minutes": by_day.get(key), "logged": key in by_day})
        d += timedelta(days=1)
    # Streak: consecutive logged days ending today (or yesterday, if today is empty so far).
    streak = 0
    cursor = today if today.isoformat() in by_day else today - timedelta(days=1)
    while cursor.isoformat() in by_day:
        streak += 1
        cursor -= timedelta(days=1)
    last7 = sum(by_day.get((today - timedelta(days=i)).isoformat(), 0) for i in range(7))
    return {
        "has_data": vault.exists(LEARNING_DIR) and bool(logs),
        "logs": logs[:30],
        "heatmap": days,
        "streak": streak,
        "minutes_7d": last7,
        "today": next((l for l in logs if l["date"] == today.isoformat()), None),
    }


# ---- certs ------------------------------------------------------------------
def _score_list(value: Any) -> list[dict[str, Any]]:
    out = []
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                d = to_date(item.get("date"))
                s = to_number(item.get("score"))
                if s is not None:
                    out.append({"date": d.isoformat() if d else None, "score": s})
    out.sort(key=lambda x: x["date"] or "")
    return out


def parse_cert(note: Note, today: date) -> dict[str, Any]:
    m = note.meta
    exam_date = to_date(m.get("exam_date") or m.get("target_date"))
    pass_mark = to_number(m.get("pass_mark"))
    mocks = _score_list(m.get("mocks"))
    latest = mocks[-1]["score"] if mocks else to_number(m.get("last_mock"))
    diagnostic = m.get("diagnostic") if isinstance(m.get("diagnostic"), dict) else {}
    return {
        "path": note.path,
        "exam": text(m.get("exam")) or note.stem,
        "status": text(m.get("status")).lower() or "preparing",
        "exam_date": exam_date.isoformat() if exam_date else None,
        "days_left": (exam_date - today).days if exam_date else None,
        "pass_mark": pass_mark,
        "latest_mock": latest,
        "margin": (latest - pass_mark) if latest is not None and pass_mark is not None else None,
        "mocks": mocks,
        "diagnostic": {str(k): to_number(v) for k, v in diagnostic.items()},
        "result": text(m.get("result")) or None,
    }


def parse_certs(vault: Vault, today: date) -> list[dict[str, Any]]:
    certs = [parse_cert(n, today) for n in vault.notes(CERTS_DIR)]
    certs.sort(key=lambda c: (c["exam_date"] is None, c["exam_date"] or ""))
    return certs


# ---- mock interviews ----------------------------------------------------------
def parse_mock(note: Note) -> dict[str, Any] | None:
    m = note.meta
    if note.stem.lower() == "coaching-state":
        return None
    scores_src = m.get("scores") if isinstance(m.get("scores"), dict) else m
    dims = {k: to_number(scores_src.get(k)) for k in MOCK_DIMENSIONS if to_number(scores_src.get(k)) is not None}
    overall = to_number(m.get("overall"))
    if overall is None and dims:
        overall = round(sum(dims.values()) / len(dims), 2)
    d = to_date(m.get("date")) or date_from_name(note)
    return {
        "path": note.path,
        "title": note.stem,
        "date": d.isoformat() if d else None,
        "company": text(m.get("company")) or None,
        "format": text(m.get("format")) or None,
        "overall": overall,
        "verdict": text(m.get("verdict")) or None,
        "self_verdict": text(m.get("self_verdict")) or None,
        "dimensions": dims,
        "priority_move": text(m.get("priority_move")) or None,
        "scored": overall is not None,
    }


def parse_mocks(vault: Vault) -> dict[str, Any]:
    items = [x for x in (parse_mock(n) for n in vault.notes(MOCKS_DIR)) if x]
    items.sort(key=lambda x: x["date"] or "", reverse=True)
    coaching = vault.get(f"{MOCKS_DIR}/coaching-state.md")
    return {
        "scored": [x for x in items if x["scored"]],
        "unscored": [x for x in items if not x["scored"]],
        "coaching_state": coaching.path if coaching else None,
        "dimensions": MOCK_DIMENSIONS,
    }


# ---- LinkedIn -----------------------------------------------------------------
SCORE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*/\s*10")


def parse_post(note: Note) -> dict[str, Any]:
    m = note.meta
    d = to_date(m.get("date")) or date_from_name(note)
    status = text(m.get("status")).lower() or "draft"
    title = text(m.get("hook")) or first_paragraph(note.body)
    return {
        "path": note.path,
        "date": d.isoformat() if d else None,
        "status": status,
        "kind": text(m.get("kind")) or None,
        "chars": to_number(m.get("chars")),
        "buffer_id": text(m.get("buffer_id") or m.get("buffer_post_id")) or None,
        "source": text(m.get("source")) or None,
        "evidence": text(m.get("evidence")) or (text(m.get("source")) if re.search(r"trackers/learning|wiki/projects|learnwithsk|github\.com", text(m.get("source")), re.I) else None),
        "post_url": text(m.get("post_url")) or None,
        "scheduled_for": text(m.get("scheduled_for")) or None,
        "hook": title[:220],
    }


def parse_engagement_digest(note: Note) -> dict[str, Any]:
    m = note.meta
    d = to_date(m.get("date")) or date_from_name(note)
    items = []
    for level, heading, lines in sections(note.body):
        if level < 2:
            continue
        sm = SCORE_RE.search(heading)
        if not sm:
            continue
        kv = bullets_kv(lines)
        title = SCORE_RE.sub("", heading)
        title = re.sub(r"lower-scoring\s*\(\s*\)", "", title, flags=re.I).strip(" -·|:()")
        items.append(
            {
                "score": float(sm.group(1)),
                "title": title,
                "url": kv.get("url") or None,
                "author": kv.get("author") or None,
                "lower_scoring": "lower-scoring" in heading.lower(),
                "posted": (kv.get("posted") or kv.get("commented") or "").lower() in {"yes", "true", "posted"},
            }
        )
    count = int(to_number(m.get("items")) or len(items))
    return {"path": note.path, "date": d.isoformat() if d else None, "count": count, "items": items}


def parse_linkedin(vault: Vault, today: date) -> dict[str, Any]:
    posts = [parse_post(n) for n in vault.notes(POSTS_DIR)]
    posts.sort(key=lambda p: p["date"] or "", reverse=True)
    digests = [parse_engagement_digest(n) for n in vault.notes(ENGAGEMENT_DIR) if n.stem.lower() != "seen"]
    digests.sort(key=lambda p: p["date"] or "", reverse=True)
    seen = vault.get(f"{ENGAGEMENT_DIR}/seen.md")
    seen_count = sum(1 for l in seen.body.splitlines() if l.strip().startswith("- ")) if seen else 0
    status_counts = {s: 0 for s in POST_STATUSES}
    for p in posts:
        status_counts[p["status"]] = status_counts.get(p["status"], 0) + 1
    t = today.isoformat()
    return {
        "has_data": bool(posts or digests),
        "posts": posts[:60],
        "status_counts": status_counts,
        "digests": digests[:30],
        "seen_count": seen_count,
        "today_post": next((p for p in posts if p["date"] == t), None),
        "today_digest": next((d for d in digests if d["date"] == t), None),
        "daily_target": {"min": 5, "max": 10},
    }


def note_title(path: str) -> str:
    return PurePosixPath(path).stem
