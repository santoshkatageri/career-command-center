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

The whole vault is mounted read-only. One folder, `trackers/applications/`, is mounted again with write access. From an application's **Update** button you can change three frontmatter fields and add one row to its Activity log:

- `stage` (Saved, Applied, Screen, Interview, Offer, Rejected, Withdrawn)
- `next_action`
- `action_date`
- a new `| date | action | outcome |` row in `## Activity log`

Everything else in the note stays byte for byte as it was: the edit replaces those lines and nothing else. If the note changed after the page loaded it (you edited it in Obsidian, or an agent did), the save is refused and the page reloads, so neither edit is lost. The new file is written next to the old one as a hidden temp file and renamed into place.

For a fully read-only dashboard, delete the second `volumes:` line in `docker-compose.yml`.

## Pages

| Page | Shows | Reads |
|---|---|---|
| Overview | Follow-ups due, funnel counts, stale Saved roles, latest shortlist and runs, learning, LinkedIn and mock tiles | all of the below |
| Pipeline | Kanban by stage, with filters for due, stale and closed roles | `trackers/applications/` |
| Funnel | Conversion by stage, weekly shortlisted / added / applied, sources, fit spread | applications, `wiki/career/agent-shortlists/` |
| Agent runs | Run logs with status and feedback, shortlists, raw run captures | `trackers/runs/`, shortlists, `raw/career/agent-runs/` |
| Learning & certs | Study heatmap and streak, cert countdown, mock scores vs pass mark | `trackers/learning/`, `wiki/learning/certs/` |
| Mock interviews | Overall and per-dimension scores over time | `wiki/career/mock-interviews/` |
| LinkedIn | Post statuses, comment suggestions per day against the 5–10 range | `trackers/content/linkedin-posts/`, `trackers/content/engagement/` |

Any note opens in the built-in viewer (wikilinks work), with an **Open in Obsidian** link. A page whose folder is empty says so and names the folder; it never fills in numbers.

## The fields it reads

The skills in `../skills/` write these. Older notes without them still show up; they just have less detail.

- **Application notes:** the template's frontmatter, plus `fit`, `fit_score`, `fit_scale`, `fit_gap`, `fit_date`. Until a note has fit fields, the dashboard borrows the latest `fit N/5` from a shortlist and marks it with `*`.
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
| `STALE_DAYS` | `7` | A Saved role older than this is stale |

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
