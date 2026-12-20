from __future__ import annotations

import os
import shutil
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

FIXTURE = Path(__file__).parent / "fixtures" / "vault"
TODAY = date(2026, 12, 20)
ACME = "trackers/applications/Acme Cloud - Senior Platform Engineer.md"
INITECH = "trackers/applications/Initech - DevOps Lead.md"
UMBRELLA = "trackers/applications/Umbrella - SRE.md"


@pytest.fixture()
def vault(tmp_path: Path) -> Path:
    dst = tmp_path / "vault"
    shutil.copytree(FIXTURE, dst)
    return dst


@pytest.fixture()
def client(vault: Path) -> TestClient:
    settings = Settings(
        vault_dir=vault,
        vault_name="life-os",
        tz=ZoneInfo("Asia/Kolkata"),
        stale_days=7,
        static_dir=None,
        fixed_today=TODAY,
    )
    return TestClient(create_app(settings))


def get_app(client: TestClient, path: str) -> dict:
    items = client.get("/api/applications").json()["items"]
    return next(i for i in items if i["id"] == path)


# ---- reading -------------------------------------------------------------
def test_overview_due_stale_and_funnel(client: TestClient):
    data = client.get("/api/overview").json()
    due = [a["name"] for a in data["due"]]
    assert due == ["Acme Cloud - Senior Platform Engineer", "Initech - DevOps Lead"]
    assert data["due"][0]["overdue_days"] == 5
    assert [a["name"] for a in data["stale_saved"]["items"]] == ["Globex - Staff SRE"]
    f = data["funnel"]
    assert f["by_stage"]["Applied"] == 2 and f["by_stage"]["Interview"] == 1
    # Rejected roles keep their milestones: Umbrella applied, Soylent interviewed.
    assert f["reached"] == {"Applied": 5, "Screen": 2, "Interview": 2, "Offer": 0}
    assert data["latest_shortlist"]["date"] == "2026-12-05"
    assert data["runs"]["today"]["entries"][0]["skill"] == "linkedin-branding"
    assert data["learning"]["streak"] == 2
    assert data["linkedin"]["today_post"]["status"] == "draft"
    assert data["linkedin"]["today_digest"]["count"] == 3
    assert data["certs"][0]["margin"] == 6
    assert data["latest_mock"]["overall"] == 3.4


def test_fit_from_note_and_from_shortlist(client: TestClient):
    acme = get_app(client, ACME)
    assert acme["fit"]["label"] == "High" and acme["fit"]["source"] == "note"
    globex = get_app(client, "trackers/applications/Globex - Staff SRE.md")
    assert globex["fit"] == {
        "label": None,
        "score": 3.0,
        "scale": 5.0,
        "gap": None,
        "scored": "2026-12-05",
        "source": "shortlist",
    }
    initech = get_app(client, INITECH)
    assert initech["next_action"].startswith("Prepare for round 2")
    assert initech["activity"][0]["outcome"] == "Referral | friend"


def test_run_log_parsing(client: TestClient):
    logs = client.get("/api/runs").json()["logs"]
    e = logs[0]["entries"]
    assert e[0] == {
        "time": "08:34",
        "skill": "linkedin-branding",
        "mode": "daily-draft",
        "status": "ok",
        "outcome": "Draft ready for approval",
        "wrote": "trackers/content/linkedin-posts/2026-12-20.md",
        "problems": "",
        "feedback": "kept, minor edit to the hook",
    }
    assert e[1]["skill"] == "career-job-search" and e[1]["mode"] == "nightly"
    assert e[1]["status"] == "problem"


def test_learning_and_certs(client: TestClient):
    data = client.get("/api/learning").json()
    assert data["logs"][1]["minutes"] == 90
    assert data["logs"][1]["postable"].startswith("Token buckets")
    assert data["minutes_7d"] == 135
    assert data["certs"][0]["days_left"] == 26


def test_mocks_and_linkedin(client: TestClient):
    m = client.get("/api/mocks").json()
    assert len(m["scored"]) == 1 and m["scored"][0]["dimensions"]["technical"] == 3.5
    assert [u["title"] for u in m["unscored"]] == ["old-prep-notes"]
    li = client.get("/api/linkedin").json()
    assert li["status_counts"]["posted"] == 1
    assert li["seen_count"] == 2
    items = li["today_digest"]["items"]
    assert items[0]["score"] == 8 and items[0]["url"] == "https://example.com/k8s"
    assert items[2]["lower_scoring"] is True and items[2]["title"] == "Some blog"
    assert items[0]["title"] == "Kubernetes 1.36 release notes"


def test_funnel_series(client: TestClient):
    data = client.get("/api/funnel?weeks=8").json()
    assert len(data["weeks"]) == 8
    assert sum(data["series"]["applied"]) == 4  # Umbrella applied 1 Oct, before the 8-week window
    assert sum(data["series"]["shortlisted"]) == 3
    ch = {c["channel"]: c for c in data["channels"]}
    assert ch["Referral"]["interview"] == 1 and ch["Referral"]["to_interview"] == 0.5  # Initech of Initech + Vandelay


def test_note_render_links_and_no_raw_html(client: TestClient, vault: Path):
    (vault / "wiki" / "x.md").write_text("<script>alert(1)</script>\n\n[[Initech - DevOps Lead|Initech]]\n")
    data = client.get("/api/note", params={"path": "wiki/x.md"}).json()
    assert "<script>" not in data["html"]
    assert "#/note?path=trackers/applications/Initech%20-%20DevOps%20Lead.md" in data["html"]
    n = client.get("/api/note", params={"path": INITECH}).json()
    assert "#/note?path=raw/career/agent-runs/2026-12-05-job-agent-run.md" in n["html"]


def test_note_refuses_escape_and_hidden(client: TestClient):
    assert client.get("/api/note", params={"path": "../etc/passwd.md"}).status_code == 404
    assert client.get("/api/note", params={"path": ".obsidian/app.json"}).status_code == 404


def test_search(client: TestClient):
    r = client.get("/api/search", params={"q": "token bucket"}).json()["results"]
    assert any(x["path"] == "trackers/learning/2026-12-19.md" for x in r)


# ---- writing -------------------------------------------------------------
def test_edit_changes_only_named_fields(client: TestClient, vault: Path):
    path = vault / ACME
    before = path.read_text()
    a = get_app(client, ACME)
    r = client.patch(
        f"/api/applications/{ACME}",
        json={
            "mtime_ns": a["mtime_ns"],
            "stage": "Screen",
            "next_action": 'Prep for "intro" call',
            "action_date": "2026-12-22",
            "activity": {"action": "Recruiter replied | booked", "outcome": "Call on 22 Dec"},
        },
    )
    assert r.status_code == 200, r.text
    after = path.read_text()
    assert "stage: Screen\n" in after
    assert 'next_action: "Prep for \\"intro\\" call"\n' in after
    assert "action_date: 2026-12-22\n" in after
    assert "| 2026-12-20 | Recruiter replied \\| booked | Call on 22 Dec |" in after
    # Everything else is unchanged.
    changed = {l for l in after.splitlines()} ^ {l for l in before.splitlines()}
    assert "screened: 2026-12-20\n" in after  # moving to Screen stamps the milestone
    assert len(changed) == 8  # 3 old field lines, 3 new ones, the milestone, 1 new row
    body = r.json()
    assert body["stage"] == "Screen" and body["activity"][-1]["action"] == "Recruiter replied | booked"


def test_edit_multiline_value_and_clear_date(client: TestClient, vault: Path):
    a = get_app(client, INITECH)
    r = client.patch(f"/api/applications/{INITECH}", json={"mtime_ns": a["mtime_ns"], "next_action": "Round 2 on Monday", "action_date": ""})
    assert r.status_code == 200, r.text
    text = (vault / INITECH).read_text()
    assert 'next_action: "Round 2 on Monday"\njob_url:' in text
    assert "action_date:\n" in text
    assert "with the hiring manager" not in text


def test_edit_adds_missing_keys_and_activity_section(client: TestClient, vault: Path):
    a = get_app(client, UMBRELLA)
    r = client.patch(
        f"/api/applications/{UMBRELLA}",
        json={"mtime_ns": a["mtime_ns"], "stage": "Withdrawn", "activity": {"date": "2026-12-19", "action": "Closed out"}},
    )
    assert r.status_code == 200, r.text
    text = (vault / UMBRELLA).read_text()
    assert "stage: Withdrawn" in text
    assert text.index("## Activity log") < text.index("## Next step")
    assert "| 2026-12-19 | Closed out |  |" in text


def test_conflict_when_file_changed(client: TestClient, vault: Path):
    a = get_app(client, ACME)
    path = vault / ACME
    path.write_text(path.read_text() + "\nEdited in Obsidian.\n")
    os.utime(path, ns=(int(a["mtime_ns"]) + 10**9, int(a["mtime_ns"]) + 10**9))
    r = client.patch(f"/api/applications/{ACME}", json={"mtime_ns": a["mtime_ns"], "stage": "Screen"})
    assert r.status_code == 409
    assert "stage: Applied" in path.read_text()


@pytest.mark.parametrize(
    "payload",
    [
        {"stage": "Hired"},
        {"action_date": "20-12-2026"},
        {"activity": {"action": ""}},
        {},
    ],
)
def test_invalid_edits_refused(client: TestClient, vault: Path, payload: dict):
    a = get_app(client, ACME)
    before = (vault / ACME).read_text()
    r = client.patch(f"/api/applications/{ACME}", json={"mtime_ns": a["mtime_ns"], **payload})
    assert r.status_code == 400
    assert (vault / ACME).read_text() == before


def test_cannot_edit_outside_applications(client: TestClient):
    r = client.patch("/api/applications/wiki/career/agent-shortlists/Agent Shortlist 2026-12-05.md", json={"mtime_ns": "0", "stage": "Saved"})
    assert r.status_code == 404
    r = client.patch("/api/applications/../../outside.md", json={"mtime_ns": "0", "stage": "Saved"})
    assert r.status_code == 404


def test_read_only_mount_refuses_writes(client: TestClient, vault: Path):
    apps = vault / "trackers" / "applications"
    a = get_app(client, ACME)
    apps.chmod(0o555)
    try:
        if os.access(apps, os.W_OK):  # running as root ignores modes
            pytest.skip("cannot simulate a read-only folder as root")
        r = client.patch(f"/api/applications/{ACME}", json={"mtime_ns": a["mtime_ns"], "stage": "Screen"})
        assert r.status_code == 400 and "read-only" in r.json()["detail"]
    finally:
        apps.chmod(0o755)


def test_no_temp_files_left(client: TestClient, vault: Path):
    a = get_app(client, ACME)
    client.patch(f"/api/applications/{ACME}", json={"mtime_ns": a["mtime_ns"], "stage": "Screen"})
    assert not [p for p in (vault / "trackers" / "applications").iterdir() if p.name.startswith(".")]


# ---- queue, leads, prep, review -------------------------------------------
def test_work_queue_top_three_and_triage(client: TestClient):
    q = client.get("/api/overview").json()["queue"]
    kinds = [(c["kind"], c["app"]["company"]) for c in q["top"]]
    assert kinds[0] == ("interview", "Initech")  # interview in 2 days beats everything
    assert "Interview in 2 days" in q["top"][0]["why"]
    assert ("follow_up", "Acme Cloud") in kinds
    assert ("outreach", "Vandelay") in kinds or any(c["kind"] == "outreach" for c in q["more"])
    triage_names = [a["company"] for a in q["triage"]]
    assert "Globex" in triage_names  # active, no action date
    assert triage_names.count("Hooli") == 1  # duplicate lead notes show once


def test_queue_done_and_snooze(client: TestClient, vault: Path):
    a = get_app(client, ACME)
    r = client.post("/api/queue/action", json={"path": ACME, "mtime_ns": a["mtime_ns"], "action": "done", "kind": "follow_up"})
    assert r.status_code == 200, r.text
    text = (vault / ACME).read_text()
    assert "action_date:\n" in text and "next_action:\n" in text
    assert "| 2026-12-20 | Follow-up done: Follow up with the recruiter | Marked done on the dashboard |" in text
    g = get_app(client, "trackers/applications/Globex - Staff SRE.md")
    r = client.post("/api/queue/action", json={"path": g["id"], "mtime_ns": g["mtime_ns"], "action": "snooze", "days": 3})
    assert r.status_code == 200
    q = client.get("/api/overview").json()["queue"]
    assert "Globex" not in [a["company"] for a in q["triage"]]
    assert q["snoozed_count"] >= 1


def test_queue_apply_done_sets_applied_milestone(client: TestClient, vault: Path):
    path = "trackers/applications/Hooli - Cloud Engineer (REQ-1).md"
    a = get_app(client, path)
    r = client.post("/api/queue/action", json={"path": path, "mtime_ns": a["mtime_ns"], "action": "done", "kind": "apply"})
    assert r.status_code == 200, r.text
    text = (vault / path).read_text()
    assert "stage: Applied" in text and "applied: 2026-12-20" in text
    assert "Applied via careers.example.com" in text


def test_lead_inbox_merges_by_req_id_and_flags_conflicts(client: TestClient):
    data = client.get("/api/leads").json()
    hooli = [l for l in data["leads"] if l["app"]["company"] == "Hooli"]
    assert len(hooli) == 1
    lead = hooli[0]
    assert lead["verification"] == "verified" and lead["verified_age"] == 1
    assert len(lead["duplicates"]) == 1
    assert any(c.startswith("Pay differs") for c in lead["conflicts"])
    assert any("contract-to-hire" in c for c in lead["conflicts"])
    assert lead["app"]["apply_url"] == "https://careers.example.com/hooli/REQ-1"
    assert set(lead["sources"]) == {"Naukri", "Recruiter message"}
    # a lead with conflicts is never pushed as a verified opening in Today
    q = client.get("/api/overview").json()["queue"]
    assert not any(c["kind"] == "apply" for c in q["top"] + q["more"])


def test_milestones_survive_rejection_and_channel_rates(client: TestClient):
    f = client.get("/api/funnel").json()
    assert f["funnel"]["reached"]["Interview"] == 2  # Initech (current) + Soylent (rejected later)
    ch = {c["channel"]: c for c in f["channels"]}
    assert ch["Recruiter"]["interview"] == 1 and ch["Recruiter"]["applied"] == 2  # Soylent, Umbrella
    assert ch["Referral"]["applied"] == 2
    disc = {d["source"]: d for d in f["discovery"]}
    assert disc["Naukri"]["found"] == 1


def test_stage_change_to_rejected_stamps_closed(client: TestClient, vault: Path):
    a = get_app(client, INITECH)
    r = client.patch(f"/api/applications/{INITECH}", json={"mtime_ns": a["mtime_ns"], "stage": "Rejected"})
    assert r.status_code == 200
    body = r.json()
    assert body["milestones"]["closed"]["date"] == "2026-12-20"
    assert body["milestones"]["interviewed"] is not None


def test_prep_cards_rank_stories_by_jd(client: TestClient):
    data = client.get("/api/prep").json()
    assert data["story_count"] == 3
    card = next(c for c in data["cards"] if c["app"]["company"] == "Initech")
    assert card["jd"].startswith("Own Terraform modules")
    ids = [s["id"] for s in card["stories"]]
    assert ids[:2] == ["S1", "S2"] or ids[:2] == ["S2", "S1"]
    assert card["question"]["text"].startswith("Tell me about a ") or card["question"]["text"].endswith("?")


def test_weekly_review(client: TestClient):
    data = client.get("/api/review?weeks=4").json()
    weeks = {w["week"]: w for w in data["weeks"]}
    assert weeks["2026-11-30"]["replies"] == 1  # Vandelay recruiter replied on 3 Dec
    assert weeks["2026-12-14"]["evidence"] >= 2  # learning log evidence + project note
    assert weeks["2026-12-14"]["posts"] == 1
    assert data["replies"][0]["company"] == "Vandelay"
