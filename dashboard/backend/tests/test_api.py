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
    assert data["stale_saved"]["count"] == 1
    assert data["stale_saved"]["items"][0]["name"] == "Globex - Staff SRE"
    f = data["funnel"]
    assert f["by_stage"]["Applied"] == 1 and f["by_stage"]["Interview"] == 1
    # Umbrella was rejected but has an applied date, so it counts as applied.
    assert f["reached"] == {"Applied": 3, "Screen": 1, "Interview": 1, "Offer": 0}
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
    assert sum(data["series"]["applied"]) == 2  # Umbrella applied 1 Oct, before the 8-week window
    assert sum(data["series"]["shortlisted"]) == 3
    assert data["sources"]["Referral"]["screen_plus"] == 1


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
    assert len(changed) == 7  # 3 old field lines, 3 new ones, 1 new row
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
