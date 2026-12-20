# Career command center

Six Claude skills for the job search, built with skill-creator on 2026-12-19. The life-os vault (`~/workspace/life-os`) is the single source of truth: every execution and every piece of learning ends up there as markdown (user's rule, 2026-12-19). This repo holds only the skills. Each run also appends to `life-os/trackers/runs/YYYY-MM-DD.md`. Outside tools such as Buffer keep copies whose ids are recorded in the vault; if they disagree, the vault wins.

| Skill | What it does | Writes to |
|---|---|---|
| `career-job-search` | Search, dealbreaker-first fit scoring, vault shortlist; hands resume/cover letter packs to the installed job-skill | `life-os/wiki/career/agent-shortlists/`, `trackers/applications/`, `raw/career/agent-runs/` |
| `learning-schedule` | Weekly plans and the daily learning log | `life-os/trackers/learning/`, week notes |
| `cert-exam-prep` | Official blueprint, diagnostic, drills, timed mocks, book/don't-book call | `life-os/wiki/learning/certs/` |
| `mock-interview` | Platform/SRE mocks, one question at a time, scored debrief, story bank | `life-os/wiki/career/mock-interviews/` |
| `career-retro` | Weekly learning loop: scores outcomes against the goal and proposes evidence-backed skill edits for approval | `life-os/wiki/career/retros/` |
| `linkedin-branding` | Daily post draft (learning or topical); engagement scan with comment drafts | `life-os/trackers/content/`, `wiki/content/` |

The chain: learning-schedule logs the day → linkedin-branding drafts the post from it → cert-exam-prep and mock-interview read the log to see what's covered → career-job-search uses confirmed facts only → career-retro reads every run and outcome weekly and proposes skill changes.

## Dashboard

`dashboard/` is a local web UI over the vault, run with Docker: an overview of follow-ups due, the pipeline as a kanban, funnel trends, agent runs, learning and certs, mock scores and LinkedIn drafts. It reads the vault and can change only an application's stage, next action, action date and activity log. See [dashboard/README.md](dashboard/README.md).

## Install

Copy or symlink each folder into `~/.claude/skills/`:

```sh
for s in skills/*/; do ln -s "$PWD/$s" ~/.claude/skills/; done
```

Or zip a skill folder and upload it in Claude settings → Capabilities → Skills.

## Safety rules built in

- Nothing is posted, liked, commented, sent or applied for without your explicit approval of that exact item.
- Scheduled tasks are not created until you say yes (prompts are in `skills/linkedin-branding/references/schedules.md`).
- No skill claims anything on the Unconfirmed list in the vault's `trackers/candidate-profile.md`. Personal facts, pay and preferences live only in the vault, never in this repo.

## Credits (all MIT)

- proficientlyjobs/proficiently-claude-skills @ 9bc1f6f: fit-scoring order, network-scan careers cache idea.
- noamseg/interview-coach-skill @ 634a8dd: mock sequencing, five-dimension rubric, gap-handling patterns, self-assessment and redo.
- sergebulaev/linkedin-skills @ 5fee38c: voice rules, reach heuristics, comment templates, approval flow.
- mayankjoshii/claude-job-skill (installed as job-skill): board search and DOCX packs.

No code or scripts from these repos were run or copied; only ideas and text were adapted.

## What is not in this repo

Personal facts, preferences, pay, run logs, drafts and every execution output live in the Obsidian vault (`life-os`). `.gitignore` keeps `data/` and eval workspaces out.
