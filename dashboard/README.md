# Career dashboard

A local web UI over the life-os vault. It reads what the career skills write and shows it in one place. The vault's markdown stays the source of truth: there is no database, and the container holds no data of its own.

## Run it

Docker Desktop on the Mac, from this folder:

```sh
cp .env.example .env          # set VAULT_PATH if the vault isn't at ~/workspace/life-os
docker compose up -d --build
open http://127.0.0.1:8787
```

The port is bound to `127.0.0.1` only. Stop it with `docker compose down`.

## What it can change

The whole vault is mounted read-only. One folder, `trackers/applications/`, is mounted again with write access. The dashboard can change only these frontmatter fields on an application note, and add one row to its `## Activity log`:

- `stage`, `next_action`, `action_date`
- dated milestones: `applied`, `screened`, `interviewed`, `offered`, `closed`, plus `interview_date` and `verified`

Changing the stage fills in that step's milestone date when it's empty (and dates the step being left from the latest activity row, for older notes), so an interview still counts after a rejection.

The buttons on Today and the lead inbox are shortcuts for the same edits:

| Button | Writes |
|---|---|
| Mark done, follow-up | Activity row "Follow-up done: …"; clears `next_action` and `action_date` so the role goes to triage for a new date |
| Mark done, interview prep | Activity row "Interview prep session"; `action_date` tomorrow |
| Mark done, warm outreach | Activity row "Messaged …"; next action "Follow up with …" in 5 days |
| Mark done, verified opening | `stage: Applied`, `applied: today`, activity row "Applied via …"; follow-up in 7 days |
| Snooze | `action_date` 1, 3, 7 or 14 days out |
| I checked the link | `verified: today` and an activity row |
| Drop | `stage: Withdrawn`, `closed: today`, activity row with your reason |

Nothing is sent, submitted or posted from the dashboard. "Open job" only opens the link.

Everything else in the note stays byte for byte as it was: the edit replaces those lines and nothing else. If the note changed after the page loaded it (you edited it in Obsidian, or an agent did), the save is refused and the page reloads, so neither edit is lost. The new file is written next to the old one as a hidden temp file and renamed into place.

For a fully read-only dashboard, delete the second `volumes:` line in `docker-compose.yml`.

## Pages

| Page | Shows | Reads |
|---|---|---|
| Today | The three highest-value actions (interviews, follow-ups due, warm outreach, verified openings), each with why now and Open / Mark done / Snooze; a triage queue of active roles with no action date; shortlist, runs, learning, LinkedIn and mock tiles | all of the below |
| Lead inbox | Saved roles merged by employer + requisition ID: official apply link, last verified date, work setup, pay, fit or blocker, and conflicting details flagged | `trackers/applications/`, shortlists |
| Interview prep | A card per role in Screen or Interview: JD, the three stories that best match it, one practice question, last mock | applications, the story bank (`STORY_BANK`), mock debriefs |
| Pipeline | Kanban by current stage | `trackers/applications/` |
| Funnel | Steps reached from dated milestones, applied → screen and applied → interview rates by application channel (referral, direct, recruiter), and where roles were found, kept separate | applications, `wiki/career/agent-shortlists/` |
| Weekly review | Recruiter replies and interview calls by week, next to applications, evidence of work and LinkedIn activity | applications, `trackers/learning/`, `EVIDENCE_DIRS`, `trackers/content/` |
| Agent runs | Run logs with status and feedback, shortlists, raw run captures | `trackers/runs/`, shortlists, `raw/career/agent-runs/` |
| Learning & certs | Study heatmap and streak, cert countdown, mock scores vs pass mark | `trackers/learning/`, `wiki/learning/certs/` |
| Mock interviews | Overall and per-dimension scores over time | `wiki/career/mock-interviews/` |
| LinkedIn | Post statuses, comment suggestions per day against the 5–10 range | `trackers/content/linkedin-posts/`, `trackers/content/engagement/` |

How Today ranks actions is written out in `backend/app/insights.py` (`queue_candidates`): fixed points per kind, plus stage, overdue days and fit. It's a rule, not a model, so you can change it.

Any note opens in the built-in viewer (wikilinks work), with an **Open in Obsidian** link. A page whose folder is empty says so and names the folder; it never fills in numbers.

## The fields it reads

The skills in `../skills/` write these. Older notes without them still show up; they just have less detail.

- **Application notes:** the template's frontmatter, plus `fit`, `fit_score`, `fit_scale`, `fit_gap`, `fit_date`; lead fields `req_id`, `apply_url`, `verified`, `blocker`, `conflicts`; milestones `applied`, `screened`, `interviewed`, `offered`, `closed`, `interview_date`. `application_channel` is how you applied (referral, direct, recruiter); `source` is where the role was found. Until a note has fit fields, the dashboard borrows the latest `fit N/5` from a shortlist and marks it with `*`. Until it has milestone dates, it infers them from Activity log rows and the current stage, and says so.
- **Story bank** (`STORY_BANK`, default `wiki/career/career-ops-second-brain.md`): `### S1 — Title` headings under a "Story bank" section, and a "question → story" table.
- **Run logs** (`trackers/runs/YYYY-MM-DD.md`): one `## HH:MM IST · skill · mode` heading per run with `- Status:`, `- Outcome:`, `- Problems:`, `- Feedback:` bullets.
- **Learning logs:** `## HH:MM Title (N min)` headings and a `## Postable` section.
- **Cert notes:** `exam`, `status`, `exam_date`, `pass_mark`, `diagnostic`, `mocks` (list of `date`/`score`).
- **Mock debriefs:** `type: mock-debrief`, `date`, `company`, `format`, `overall`, `verdict`, `self_verdict`, `scores` (substance, structure, relevance, credibility, differentiation, technical).
- **LinkedIn posts:** `status`, `kind`, `chars`, `hook`, `buffer_id`, `scheduled_for`, `post_url`. Engagement digests: one `### N/10 · title` heading per suggestion.

## Settings (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `VAULT_PATH` | `$HOME/workspace/life-os` | The vault folder on the Mac |
| `VAULT_NAME` | `life-os` | Vault name in Obsidian, for Open in Obsidian links |
| `DASHBOARD_PORT` | `8787` | Local port |
| `DASHBOARD_TZ` | `Asia/Kolkata` | Decides what "today" is |
| `STALE_DAYS` | `7` | A Saved role older than this is stale; a verified link older than this is stale |
| `STORY_BANK` | `wiki/career/career-ops-second-brain.md` | Note holding your story bank and question map |
| `EVIDENCE_DIRS` | `wiki/projects/learnwithskdotdev` | Comma-separated folders whose updated notes count as evidence of work |

## Develop

```sh
# API (Python 3.12+)
cd backend && python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
VAULT_DIR=tests/fixtures/vault DASHBOARD_TODAY=2026-12-20 .venv/bin/uvicorn app.main:app --port 8787

# UI, in another terminal (proxies /api to :8787)
cd web && npm install && npm run dev
```

`tests/fixtures/vault` is a small made-up vault used by the tests and for demos. It holds no real data.
