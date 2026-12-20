"""Views that combine notes: the Today work queue, triage, the lead inbox,
interview prep cards, conversion by channel and the weekly outcome review.

Everything here is computed from the vault on each request. Rankings are
simple, stated rules (see `queue_candidates`), not a model.
"""

from __future__ import annotations

import hashlib
import re
from datetime import date, timedelta
from typing import Any
from urllib.parse import urlparse

from . import parsers as P
from .vault import Vault, to_date

ACTIVE = {"Saved", "Applied", "Screen", "Interview", "Offer"}
STORY_HEAD_RE = re.compile(r"^(S\d+)\s*[—–-]\s*(.+)$")
WORD_RE = re.compile(r"[a-z][a-z0-9+#.-]{2,}")
STOP = set(
    "the and for with that this from your you are was were have has had will would into over under about their they them our out not but all any can its it's than then what when which who how why also more most very just been being role team work working engineer engineering senior staff lead years experience platform".split()
)
REPLY_RE = re.compile(r"\b(replied|reply|responded|reached out|got back|invited|invitation|sent (a|the)? ?(scheduling|calendar) link|recruiter (sent|called|emailed|messaged)|asked (him|me) to)\b", re.I)
OWN_ACTION_RE = re.compile(r"^(applied|follow-?up done|followed up|messaged|sent|prep|interview prep|dropped|found|review)", re.I)
CALL_RE = re.compile(r"\b(interview|screen call|phone screen|intro call|call held|conversation with|round \d|technical round|hiring manager)\b", re.I)
CALL_NOT_RE = re.compile(r"\b(not yet|awaiting|await|reminder|invite|booked|scheduled for|prep)\b", re.I)


def _fit_strength(fit: dict[str, Any] | None) -> float:
    if not fit:
        return 0.0
    if fit.get("label") == "High":
        return 1.0
    if fit.get("label") == "Medium":
        return 0.6
    if fit.get("label") == "Low":
        return 0.2
    if fit.get("score") is not None and fit.get("scale"):
        return float(fit["score"]) / float(fit["scale"])
    return 0.0


def _days(a: str | None, b: date) -> int | None:
    d = to_date(a)
    return (b - d).days if d else None


# ---- Today work queue -------------------------------------------------------
KIND_LABEL = {
    "interview": "Interview prep",
    "follow_up": "Follow-up",
    "outreach": "Warm outreach",
    "apply": "Verified opening",
}


def queue_candidates(apps: list[dict[str, Any]], today: date, verified_days: int = 7, conflicted: set[str] | None = None) -> list[dict[str, Any]]:
    """One candidate action per role, scored by these rules:

    - interview: Interview 100, Screen 85; +20 when the interview date is
      within 3 days.
    - follow_up: action date today or earlier. 50 + stage weight (10 per
      stage past Saved) + 1 per overdue day (max 20).
    - outreach: a named contact and no activity for 7+ days, on a Saved or
      Applied role with no action date. 45 + 10 for a referral.
    - apply: a Saved role whose link was verified in the last 7 days, with
      no blocker and no conflicting details in the lead inbox.
      40 + 30 x fit strength.

    A role with an action date in the future is snoozed and left out.
    """
    t = today.isoformat()
    out = []
    for a in apps:
        if a["stage"] not in ACTIVE:
            continue
        if a["action_date"] and a["action_date"] > t:
            continue
        rank = P.STAGE_RANK.get(a["stage"], 0)
        best: dict[str, Any] | None = None

        def offer(kind: str, score: float, why: str) -> None:
            nonlocal best
            if best is None or score > best["score"]:
                best = {"kind": kind, "label": KIND_LABEL[kind], "score": round(score, 1), "why": why}

        if a["stage"] in ("Interview", "Screen"):
            score = 100 if a["stage"] == "Interview" else 85
            why = f"In {a['stage']}"
            ms = a["milestones"].get("interviewed" if a["stage"] == "Interview" else "screened")
            if ms and ms.get("date"):
                why += f" since {ms['date']}"
            if a.get("interview_date"):
                until = (to_date(a["interview_date"]) - today).days
                if 0 <= until <= 3:
                    score += 20
                    why = f"Interview {'today' if until == 0 else f'in {until} day' + ('s' if until > 1 else '')} ({a['interview_date']})"
            why += ". Keep the prep warm: stories, JD, one mock question."
            offer("interview", score, why)
        if a["action_date"] and a["action_date"] <= t:
            overdue = _days(a["action_date"], today) or 0
            score = 50 + 10 * rank + min(overdue, 20)
            when = "due today" if overdue == 0 else f"{overdue} day{'s' if overdue > 1 else ''} overdue"
            offer("follow_up", score, f"Follow-up {when}: {a['next_action'] or 'no next action written'}")
        if a["contact"] and a["stage"] in ("Saved", "Applied") and not a["action_date"]:
            idle = _days(a["last_activity"], today)
            if idle is None or idle >= 7:
                score = 45 + (10 if a["channel_bucket"] == "Referral" else 0)
                since = f"no activity for {idle} days" if idle is not None else "no activity logged yet"
                offer("outreach", score, f"Warm contact ({a['contact'].split(',')[0]}), {since}.")
        if a["stage"] == "Saved" and a["verified"] and not a["conflicts"] and a["id"] not in (conflicted or set()):
            age = _days(a["verified"], today)
            if age is not None and age <= verified_days and not a["blocker"]:
                strength = _fit_strength(a["fit"])
                offer("apply", 40 + 30 * strength, f"Opening verified {a['verified']}" + (f", fit {P_fit(a['fit'])}" if a["fit"] else "") + ". Apply while it's fresh.")
        if best:
            out.append({**best, "app": a})
    out.sort(key=lambda c: (-c["score"], c["app"]["name"]))
    return out


def P_fit(fit: dict[str, Any] | None) -> str:
    if not fit:
        return ""
    parts = [fit["label"]] if fit.get("label") else []
    if fit.get("score") is not None:
        parts.append(f"{fit['score']:g}/{fit['scale']:g}" if fit.get("scale") else f"{fit['score']:g}")
    return " ".join(parts)


def work_queue(apps: list[dict[str, Any]], today: date, top: int = 3) -> dict[str, Any]:
    leads = lead_inbox(apps, [], today)["leads"]
    conflicted = {i for lead in leads if lead["conflicts"] for i in [lead["app"]["id"], *lead["duplicates"]]}
    duplicates = {i for lead in leads for i in lead["duplicates"]}
    cands = queue_candidates(apps, today, conflicted=conflicted)
    picked = {c["app"]["id"] for c in cands[:top]}
    t = today.isoformat()
    triage = [
        a
        for a in apps
        if a["stage"] in ACTIVE and not a["action_date"] and a["id"] not in picked and a["id"] not in duplicates
    ]
    triage.sort(key=lambda a: (-P.STAGE_RANK.get(a["stage"], 0), -_fit_strength(a["fit"]), -a["age_days"]))
    snoozed = sorted(
        (a for a in apps if a["stage"] in ACTIVE and a["action_date"] and a["action_date"] > t),
        key=lambda a: a["action_date"],
    )
    return {
        "top": cands[:top],
        "more": cands[top : top + 12],
        "more_count": max(0, len(cands) - top),
        "triage": triage,
        "snoozed_count": len(snoozed),
        "next_up": snoozed[:5],
    }


def done_changes(kind: str, app: dict[str, Any], today: date) -> tuple[dict[str, Any], dict[str, Any]]:
    """Frontmatter changes and the activity row that 'mark done' writes."""
    t = today.isoformat()
    if kind == "follow_up":
        return {"next_action": "", "action_date": ""}, {"date": t, "action": f"Follow-up done: {app['next_action'] or 'follow-up'}", "outcome": "Marked done on the dashboard"}
    if kind == "interview":
        return {"action_date": (today + timedelta(days=1)).isoformat()}, {"date": t, "action": "Interview prep session", "outcome": "Marked done on the dashboard"}
    if kind == "outreach":
        who = (app["contact"] or "contact").split(",")[0]
        return (
            {"next_action": f"Follow up with {who}", "action_date": (today + timedelta(days=5)).isoformat()},
            {"date": t, "action": f"Messaged {who}", "outcome": "Marked done on the dashboard"},
        )
    if kind == "apply":
        host = urlparse(app["apply_url"] or "").netloc or "the posting"
        return (
            {"stage": "Applied", "applied": t, "next_action": "Follow up on the application", "action_date": (today + timedelta(days=7)).isoformat()},
            {"date": t, "action": f"Applied via {host}", "outcome": "Marked done on the dashboard"},
        )
    raise ValueError(f"unknown kind {kind}")


# ---- conversion by channel --------------------------------------------------
def funnel_counts(apps: list[dict[str, Any]]) -> dict[str, Any]:
    by_stage = {s: 0 for s in P.STAGES}
    for a in apps:
        by_stage[a["stage"]] = by_stage.get(a["stage"], 0) + 1
    reached = {}
    dated = {}
    for key, name in P.MILESTONES:
        hits = [a["milestones"][key] for a in apps if a["milestones"].get(key)]
        reached[name] = len(hits)
        dated[name] = sum(1 for h in hits if h["source"] == "note")
    return {
        "by_stage": by_stage,
        "reached": reached,
        "dated_in_note": dated,
        "note": "Counts every role that ever reached the step, using the dated milestone in the note, else an Activity log row, else the current stage. A role rejected after an interview still counts as interviewed.",
    }


def by_channel(apps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: dict[str, dict[str, int]] = {}
    for a in apps:
        ms = a["milestones"]
        if not ms.get("applied"):
            continue
        r = rows.setdefault(a["channel_bucket"], {"applied": 0, "screen": 0, "interview": 0, "offer": 0})
        r["applied"] += 1
        r["screen"] += 1 if ms.get("screened") else 0
        r["interview"] += 1 if ms.get("interviewed") else 0
        r["offer"] += 1 if ms.get("offered") else 0
    out = []
    for ch in ("Referral", "Direct", "Recruiter", "Unknown"):
        if ch in rows:
            r = rows[ch]
            out.append(
                {
                    "channel": ch,
                    **r,
                    "to_screen": round(r["screen"] / r["applied"], 3) if r["applied"] else None,
                    "to_interview": round(r["interview"] / r["applied"], 3) if r["applied"] else None,
                }
            )
    return out


def by_discovery(apps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: dict[str, dict[str, int]] = {}
    for a in apps:
        r = rows.setdefault(a["discovery"], {"found": 0, "applied": 0, "screen": 0, "interview": 0})
        r["found"] += 1
        ms = a["milestones"]
        r["applied"] += 1 if ms.get("applied") else 0
        r["screen"] += 1 if ms.get("screened") else 0
        r["interview"] += 1 if ms.get("interviewed") else 0
    return sorted(({"source": k, **v} for k, v in rows.items()), key=lambda r: -r["found"])


# ---- lead inbox ---------------------------------------------------------------
def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def lead_inbox(apps: list[dict[str, Any]], shortlists: list[dict[str, Any]], today: date, stale_days: int = 7) -> dict[str, Any]:
    """Saved roles grouped by employer + requisition ID (or employer + title
    when there is no ID). Details that disagree inside a group, or that a
    note lists under `conflicts:`, are flagged."""
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for a in apps:
        if a["stage"] != "Saved":
            continue
        key = (_norm(a["company"]), _norm(a["req_id"]) if a["req_id"] else "role:" + _norm(a["role"]))
        groups.setdefault(key, []).append(a)
    leads = []
    for members in groups.values():
        members.sort(key=lambda a: (a["verified"] or "", a["first_seen"]), reverse=True)
        lead = members[0]
        conflicts = list(dict.fromkeys(c for m in members for c in m["conflicts"]))
        for field, label in (("compensation", "Pay"), ("location", "Location"), ("work_mode", "Work setup"), ("apply_url", "Apply link")):
            values = list(dict.fromkeys(m[field] for m in members if m[field]))
            if len(values) > 1:
                conflicts.append(f"{label} differs between notes: " + " vs ".join(values))
        age = _days(lead["verified"], today)
        if lead["verified"] is None:
            verification = "unverified"
        elif age is not None and age > stale_days:
            verification = "stale"
        else:
            verification = "verified"
        leads.append(
            {
                "key": f"{lead['company']} · {lead['req_id'] or lead['role']}",
                "app": lead,
                "duplicates": [m["id"] for m in members[1:]],
                "sources": list(dict.fromkeys(m["discovery"] for m in members)),
                "conflicts": conflicts,
                "verification": verification,
                "verified_age": age,
                "snoozed": bool(lead["action_date"] and lead["action_date"] > today.isoformat()),
            }
        )
    order = {"verified": 0, "stale": 1, "unverified": 2}
    leads.sort(key=lambda l: (l["snoozed"], not l["conflicts"], order[l["verification"]], -_fit_strength(l["app"]["fit"])))
    known = {(_norm(a["company"])) for a in apps}
    maybes = []
    for sl in shortlists[:7]:
        for item in sl["top"]:
            if not any(_norm(item["name"]).startswith(k) for k in known if k):
                maybes.append({"name": item["name"], "date": sl["date"], "shortlist": sl["path"]})
    return {"leads": leads, "unconfirmed": maybes[:20], "stale_days": stale_days}


# ---- interview prep -----------------------------------------------------------
def _tokens(s: str) -> set[str]:
    return {w for w in WORD_RE.findall(s.lower()) if w not in STOP}


def parse_story_bank(vault: Vault, path: str) -> dict[str, Any]:
    note = vault.get(path)
    if not note:
        return {"path": None, "stories": [], "questions": []}
    stories = []
    questions = []
    in_bank = False
    for level, heading, lines in P.sections(note.body):
        h = re.sub(r"^[^\w]+", "", heading).strip()
        if level == 2:
            in_bank = "story bank" in h.lower()
            if "question" in h.lower() and "story" in h.lower():
                for row in P.parse_table(lines):
                    if len(row) >= 2 and row[0]:
                        questions.append({"question": row[0], "answer": row[1]})
            continue
        if level == 3 and in_bank:
            m = STORY_HEAD_RE.match(h)
            if not m:
                continue
            body = "\n".join(lines)
            paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip() and not p.strip().startswith(("**", "|"))]
            stories.append({"id": m.group(1), "title": m.group(2).strip(), "summary": paras[0][:400] if paras else "", "_tokens": _tokens(heading + " " + body)})
    return {"path": note.path, "stories": stories, "questions": questions}


def _question_text(q: str) -> str:
    q = q.strip().rstrip("?")
    if q.lower().startswith(("tell me", "why", "what", "how", "describe")):
        return q + "?"
    q = q[0].lower() + q[1:]
    if not re.match(r"^(a|an|the|your|you|one|some|how|why|what|when)\b", q):
        q = f"a {q}"
    return f"Tell me about {q}."


def prep_cards(apps: list[dict[str, Any]], bank: dict[str, Any], mocks: list[dict[str, Any]], today: date) -> list[dict[str, Any]]:
    cards = []
    active = [a for a in apps if a["stage"] in ("Interview", "Screen")]
    active.sort(key=lambda a: (a["interview_date"] or "9999", 0 if a["stage"] == "Interview" else 1))
    for a in active:
        want = _tokens(" ".join([a["role"], a["company"], a["jd"], a["next_action"]]))
        ranked = sorted(bank["stories"], key=lambda s: (-len(want & s["_tokens"]), s["id"]))
        top = [
            {"id": s["id"], "title": s["title"], "summary": s["summary"], "matched": sorted(want & s["_tokens"])[:6]}
            for s in ranked[:3]
        ]
        # One mock question: prefer one that the top stories answer; rotate daily.
        top_ids = {s["id"] for s in top}
        pool = [q for q in bank["questions"] if any(i in q["answer"] for i in top_ids)] or [
            q for q in bank["questions"] if "FILL" in q["answer"]
        ] or bank["questions"]
        question = None
        if pool:
            h = int(hashlib.sha1(f"{a['id']}{today.isoformat()}".encode()).hexdigest(), 16)
            q = pool[h % len(pool)]
            question = {"text": _question_text(q["question"]), "answer_with": q["answer"]}
        mock = next((m for m in mocks if m["company"] and _norm(m["company"]) == _norm(a["company"])), None)
        cards.append(
            {
                "app": a,
                "jd": a["jd"],
                "stories": top,
                "question": question,
                "last_mock": mock,
            }
        )
    return cards


# ---- weekly outcome review ----------------------------------------------------
def weekly_review(
    vault: Vault,
    apps: list[dict[str, Any]],
    linkedin: dict[str, Any],
    learning_logs: list[dict[str, Any]],
    evidence_dirs: list[str],
    today: date,
    weeks: int = 8,
) -> dict[str, Any]:
    start = P.week_start(today) - timedelta(weeks=weeks - 1)
    keys = [(start + timedelta(weeks=i)).isoformat() for i in range(weeks)]
    rows = {k: {"week": k, "applied": 0, "replies": 0, "calls": 0, "posts": 0, "evidence_posts": 0, "comments": 0, "evidence": 0} for k in keys}
    evidence_items: dict[str, list[dict[str, str]]] = {k: [] for k in keys}

    def wk(d: str | None) -> str | None:
        dd = to_date(d)
        if not dd or dd < start or dd > today:
            return None
        return P.week_start(dd).isoformat()

    reply_rows = []
    for a in apps:
        w = wk((a["milestones"].get("applied") or {}).get("date"))
        if w:
            rows[w]["applied"] += 1
        for r in a["activity"]:
            w = wk(r["date"])
            if not w:
                continue
            blob = f"{r['action']} {r['outcome']}"
            if REPLY_RE.search(blob) and not OWN_ACTION_RE.match(r["action"]):
                rows[w]["replies"] += 1
                reply_rows.append({"date": r["date"], "company": a["company"], "text": r["action"], "path": a["id"]})
            if CALL_RE.search(r["action"]) and not CALL_NOT_RE.search(r["action"]):
                rows[w]["calls"] += 1
    for p in linkedin["posts"]:
        w = wk(p["date"])
        if w and p["status"] == "posted":
            rows[w]["posts"] += 1
            if p.get("evidence"):
                rows[w]["evidence_posts"] += 1
    for d in linkedin["digests"]:
        w = wk(d["date"])
        if w:
            rows[w]["comments"] += sum(1 for i in d["items"] if i["posted"])
    for log in learning_logs:
        w = wk(log["date"])
        if not w:
            continue
        for b in log["blocks"]:
            if b["evidence"]:
                rows[w]["evidence"] += 1
                evidence_items[w].append({"date": log["date"], "title": b["title"], "detail": b["evidence"], "path": log["path"]})
    for folder in evidence_dirs:
        for n in vault.notes(folder, recursive=True):
            d = to_date(n.meta.get("date") or n.meta.get("updated")) or n.mtime_date
            w = wk(d.isoformat())
            if w:
                rows[w]["evidence"] += 1
                evidence_items[w].append({"date": d.isoformat(), "title": n.stem, "detail": folder, "path": n.path})
    for k in keys:
        evidence_items[k].sort(key=lambda e: e["date"], reverse=True)
    reply_rows.sort(key=lambda r: r["date"], reverse=True)
    return {
        "weeks": [rows[k] for k in keys],
        "evidence": {k: v[:12] for k, v in evidence_items.items()},
        "replies": reply_rows[:30],
        "evidence_dirs": evidence_dirs,
        "note": "Replies and calls are read from Activity log rows (rows you wrote, such as 'Applied' or 'Messaged', are not counted as replies). Evidence counts learning-log Evidence lines and notes updated in the evidence folders.",
    }
