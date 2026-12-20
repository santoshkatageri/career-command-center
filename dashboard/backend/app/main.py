"""FastAPI app: JSON API under /api, the built web UI everywhere else."""

from __future__ import annotations

import os
from datetime import date, timedelta
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import insights as I
from . import parsers as P
from .config import Settings, load_settings
from .render import Renderer, obsidian_url
from .vault import Vault, VaultPathError
from .writeback import WriteConflict, WriteRefused, edit_application

ACTIVE_STAGES = {"Saved", "Applied", "Screen", "Interview", "Offer"}


class ActivityRow(BaseModel):
    date: str | None = None
    action: str = Field(max_length=500)
    outcome: str = Field(default="", max_length=500)


class ApplicationEdit(BaseModel):
    mtime_ns: str
    stage: str | None = None
    next_action: str | None = None
    action_date: str | None = None
    applied: str | None = None
    screened: str | None = None
    interviewed: str | None = None
    offered: str | None = None
    closed: str | None = None
    verified: str | None = None
    interview_date: str | None = None
    activity: ActivityRow | None = None


class QueueAction(BaseModel):
    mtime_ns: str
    path: str
    action: Literal["done", "snooze", "drop", "verified"]
    kind: Literal["interview", "follow_up", "outreach", "apply", "triage", "lead"] = "triage"
    days: int = Field(default=3, ge=1, le=60)
    reason: str = Field(default="", max_length=300)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    vault = Vault(settings.vault_dir)
    renderer = Renderer(vault, settings.vault_name)
    app = FastAPI(title="Career dashboard", docs_url="/api/docs", openapi_url="/api/openapi.json")

    def apps_with_links(today: date) -> list[dict[str, Any]]:
        out = P.parse_applications(vault, today)
        for a in out:
            a["obsidian_url"] = obsidian_url(settings.vault_name, a["id"])
        return out

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        apps_dir = settings.vault_dir / P.APPLICATIONS_DIR
        return {
            "ok": settings.vault_dir.is_dir(),
            "vault": str(settings.vault_dir),
            "vault_name": settings.vault_name,
            "writable": apps_dir.is_dir() and os.access(apps_dir, os.W_OK),
            "today": settings.today().isoformat(),
            "tz": str(settings.tz),
        }

    @app.get("/api/overview")
    def overview() -> dict[str, Any]:
        today = settings.today()
        apps = apps_with_links(today)
        active = [a for a in apps if a["stage"] in ACTIVE_STAGES]
        due = sorted(
            (a for a in active if a["action_date"] and a["action_date"] <= today.isoformat()),
            key=lambda a: (a["action_date"], a["name"]),
        )
        for a in due:
            a["overdue_days"] = (today - date.fromisoformat(a["action_date"])).days
        soon_end = (today + timedelta(days=7)).isoformat()
        upcoming = sorted(
            (a for a in active if a["action_date"] and today.isoformat() < a["action_date"] <= soon_end),
            key=lambda a: a["action_date"],
        )
        no_date = [a for a in active if a["stage"] != "Saved" and not a["action_date"]]
        stale = sorted(
            (a for a in apps if a["stage"] == "Saved" and a["age_days"] >= settings.stale_days),
            key=lambda a: -a["age_days"],
        )
        shortlists = P.parse_shortlists(vault)
        runs = P.parse_runs(vault)
        today_log = next((r for r in runs["logs"] if r["date"] == today.isoformat()), None)
        learning = P.parse_learning(vault, today)
        linkedin = P.parse_linkedin(vault, today)
        certs = P.parse_certs(vault, today)
        mocks = P.parse_mocks(vault)
        return {
            "today": today.isoformat(),
            "queue": I.work_queue(apps, today),
            "due": due,
            "upcoming": upcoming,
            "active_without_date": no_date,
            "funnel": I.funnel_counts(apps),
            "stale_saved": {"days": settings.stale_days, "count": len(stale), "items": stale[:8]},
            "latest_shortlist": shortlists[0] if shortlists else None,
            "runs": {
                "has_logs": runs["has_logs"],
                "today": today_log,
                "latest_log": runs["logs"][0] if runs["logs"] else None,
                "latest_capture": runs["captures"][0] if runs["captures"] else None,
            },
            "learning": {
                "has_data": learning["has_data"],
                "streak": learning["streak"],
                "minutes_7d": learning["minutes_7d"],
                "today": learning["today"],
            },
            "linkedin": {
                "has_data": linkedin["has_data"],
                "today_post": linkedin["today_post"],
                "today_digest": linkedin["today_digest"],
                "daily_target": linkedin["daily_target"],
            },
            "certs": certs,
            "latest_mock": mocks["scored"][0] if mocks["scored"] else None,
        }

    @app.get("/api/applications")
    def applications() -> dict[str, Any]:
        today = settings.today()
        return {"stages": P.STAGES, "items": apps_with_links(today), "today": today.isoformat()}

    @app.patch("/api/applications/{note_path:path}")
    def patch_application(note_path: str, edit: ApplicationEdit) -> dict[str, Any]:
        fields = {"stage", "next_action", "action_date", "applied", "screened", "interviewed", "offered", "closed", "verified", "interview_date"}
        changes = {k: v for k, v in edit.model_dump(include=fields).items() if v is not None}
        try:
            edit_application(
                vault,
                note_path,
                edit.mtime_ns,
                changes,
                edit.activity.model_dump() if edit.activity else None,
                settings.today(),
            )
        except WriteConflict as exc:
            raise HTTPException(409, f"{exc}. Reload to see the latest version, then try again.")
        except WriteRefused as exc:
            raise HTTPException(400, str(exc))
        except VaultPathError as exc:
            raise HTTPException(404, str(exc))
        today = settings.today()
        note = vault.get(note_path)
        if note is None:
            raise HTTPException(500, "note vanished after saving")
        item = P.parse_application(note, P.shortlist_fits(vault), today)
        item["obsidian_url"] = obsidian_url(settings.vault_name, item["id"])
        return item

    @app.get("/api/funnel")
    def funnel(weeks: int = Query(12, ge=4, le=52)) -> dict[str, Any]:
        today = settings.today()
        apps = apps_with_links(today)
        start = P.week_start(today) - timedelta(weeks=weeks - 1)
        labels = [(start + timedelta(weeks=i)).isoformat() for i in range(weeks)]
        series = {k: [0] * weeks for k in ("added", "applied", "shortlisted", "activity")}

        def bump(key: str, d: str | None, n: int = 1) -> None:
            if not d:
                return
            dd = date.fromisoformat(d)
            if dd < start or dd > today:
                return
            series[key][(P.week_start(dd) - start).days // 7] += n

        for a in apps:
            bump("added", a["first_seen"])
            bump("applied", (a["milestones"].get("applied") or {}).get("date"))
            for row in a["activity"]:
                bump("activity", row["date"])
        for sl in P.parse_shortlists(vault):
            bump("shortlisted", sl["date"], len(sl["top"]) + sl["maybes"])
        fit_dist: dict[str, int] = {}
        for a in apps:
            f = a["fit"]
            if not f:
                key = "Unscored"
            elif f["label"]:
                key = f["label"]
            else:
                key = f"{f['score']:g}/{f['scale']:g}" if f["scale"] else f"{f['score']:g}"
            fit_dist[key] = fit_dist.get(key, 0) + 1
        return {
            "weeks": labels,
            "series": series,
            "funnel": I.funnel_counts(apps),
            "channels": I.by_channel(apps),
            "discovery": I.by_discovery(apps),
            "fit": fit_dist,
        }

    def save_queue_action(req: QueueAction) -> dict[str, Any]:
        today = settings.today()
        note = vault.get(req.path)
        if note is None:
            raise HTTPException(404, "note not found")
        app_ = P.parse_application(note, {}, today)
        activity = None
        if req.action == "snooze":
            changes: dict[str, Any] = {"action_date": (today + timedelta(days=req.days)).isoformat()}
        elif req.action == "done":
            if req.kind not in I.KIND_LABEL:
                raise HTTPException(400, "done needs a queue kind")
            changes, activity = I.done_changes(req.kind, app_, today)
        elif req.action == "drop":
            changes = {"stage": "Withdrawn", "next_action": "", "action_date": ""}
            activity = {"date": today.isoformat(), "action": "Dropped from the lead inbox", "outcome": req.reason or "No reason given"}
        else:  # verified
            changes = {"verified": today.isoformat()}
            activity = {"date": today.isoformat(), "action": "Checked the apply link is live", "outcome": "Marked verified on the dashboard"}
        try:
            edit_application(vault, req.path, req.mtime_ns, changes, activity, today)
        except WriteConflict as exc:
            raise HTTPException(409, f"{exc}. Reload to see the latest version, then try again.")
        except WriteRefused as exc:
            raise HTTPException(400, str(exc))
        except VaultPathError as exc:
            raise HTTPException(404, str(exc))
        return {"ok": True}

    app.post("/api/queue/action")(save_queue_action)

    @app.get("/api/leads")
    def leads() -> dict[str, Any]:
        today = settings.today()
        return I.lead_inbox(apps_with_links(today), P.parse_shortlists(vault), today, settings.stale_days)

    @app.get("/api/prep")
    def prep() -> dict[str, Any]:
        today = settings.today()
        bank = I.parse_story_bank(vault, settings.story_bank)
        mocks = P.parse_mocks(vault)["scored"]
        cards = I.prep_cards(apps_with_links(today), bank, mocks, today)
        return {"story_bank": bank["path"], "story_count": len(bank["stories"]), "cards": cards}

    @app.get("/api/review")
    def review(weeks: int = Query(8, ge=2, le=26)) -> dict[str, Any]:
        today = settings.today()
        apps = apps_with_links(today)
        logs = [P.parse_learning_log(n) for n in vault.notes(P.LEARNING_DIR)]
        return I.weekly_review(vault, apps, P.parse_linkedin(vault, today), logs, list(settings.evidence_dirs), today, weeks)

    @app.get("/api/runs")
    def runs() -> dict[str, Any]:
        data = P.parse_runs(vault)
        data["shortlists"] = P.parse_shortlists(vault)[:30]
        return data

    @app.get("/api/learning")
    def learning() -> dict[str, Any]:
        today = settings.today()
        data = P.parse_learning(vault, today)
        data["certs"] = P.parse_certs(vault, today)
        return data

    @app.get("/api/mocks")
    def mocks() -> dict[str, Any]:
        return P.parse_mocks(vault)

    @app.get("/api/linkedin")
    def linkedin() -> dict[str, Any]:
        return P.parse_linkedin(vault, settings.today())

    @app.get("/api/note")
    def note(path: str) -> dict[str, Any]:
        n = vault.get(path)
        if n is None:
            raise HTTPException(404, "note not found")
        return renderer.render(n)

    @app.get("/api/search")
    def search(q: str = Query(..., min_length=2, max_length=100)) -> dict[str, Any]:
        return {"q": q, "results": renderer.search(q)}

    static = settings.static_dir
    if static and static.is_dir():
        if (static / "assets").is_dir():
            app.mount("/assets", StaticFiles(directory=static / "assets"), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        def spa(full_path: str):
            if full_path.startswith("api/"):
                raise HTTPException(404)
            candidate = (static / full_path).resolve()
            if full_path and candidate.is_file() and static.resolve() in candidate.parents:
                return FileResponse(candidate)
            return FileResponse(static / "index.html")

    return app


app = create_app()
