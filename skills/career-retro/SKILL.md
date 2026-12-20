---
name: career-retro
description: Weekly feedback loop for the career skills. Reads the vault's run logs and real outcomes (application stages, recruiter replies, interview results, mock and cert scores, post and comment results), measures what worked against the end goal of a Senior/Staff Platform role, and proposes specific, evidence-backed edits to the five career skills for approval. Use for "weekly retro", "what's working", "improve the skills", "learn from the last runs", "why no interviews", "tune the job search", or after a rejection or offer.
---

# Career retro (the learning loop)

What this is and isn't: the skills don't train a model. They improve the way a good team improves a runbook: record every run and every outcome, compare outcomes with what the skills did, change the instructions where the evidence points, and keep a record of each change so it can be judged and reverted. Each change is small, has a stated reason, and is approved by the user before it lands.

## Paths

| What | Where |
|---|---|
| Run logs (what the skills did) | `~/workspace/life-os/trackers/runs/YYYY-MM-DD.md` |
| Job outcomes | `trackers/applications/*.md` (stage, dates, activity log) |
| Learning outcomes | `trackers/learning/*.md`, `wiki/learning/certs/*.md` |
| Interview outcomes | `wiki/career/mock-interviews/` (coaching state, debriefs) |
| Visibility outcomes | `trackers/content/linkedin-posts/*.md`, `trackers/content/engagement/*.md` |
| Goal | the current goal note under `wiki/goals/` and `wiki/career/` plans |
| Retro notes | `wiki/career/retros/Retro YYYY-Www.md` |
| Change history | `wiki/career/retros/Skill Changelog.md` |
| The skills | `~/workspace/career-command-center/skills/*/SKILL.md` |

## Records: the vault's markdown is the source of truth

Same rule as the other skills: append this run to `trackers/runs/YYYY-MM-DD.md` as a `## HH:MM IST · career-retro · weekly` entry with `Status:`, `Read:`, `Wrote:`, `Outcome:`, `Problems:` and `Feedback:` bullets (the shape in the other skills; the career dashboard parses it), write results only to the vault paths above (and skill files once approved), and never edit existing files under `raw/`.

## The scoreboard (end goal first)

The end goal is an accepted Senior/Staff Platform, SRE or DevOps offer at or above the pay floor in the vault. Everything else is a leading indicator. Read `references/metrics.md` for definitions; compute each one for the week and the trailing 4 weeks:

1. **Funnel:** roles shortlisted → applied → screen → interview → offer, with conversion at each step and days between steps.
2. **Search quality:** share of shortlisted roles the user applied to; share skipped and the stated reasons; duplicate or dead links found.
3. **Readiness:** mock scores by dimension, cert diagnostic and mock scores, planned vs done learning blocks.
4. **Visibility:** posts drafted vs approved vs posted, edits the user made to drafts, impressions/comments/profile views where recorded, comment suggestions used, author replies received, recruiter or hiring-manager contacts that started from LinkedIn.

Only count what the vault records. If a number isn't there (for example post impressions), say it's missing and suggest how to record it next week; never estimate it.

## Weekly retro workflow

1. **Collect** the week's run logs and outcome files. List any run that failed, was blocked, or produced nothing.
2. **Score** the metrics above. Show this week, the 4-week trend, and the target from the goal note.
3. **Diagnose** the weakest stage of the funnel first, because fixing a downstream stage is wasted while an upstream one leaks. Typical readings:
   - Few applications from many shortlisted roles → the fit rubric is too loose, or packs take too long. Look at the user's skip reasons.
   - Applications but no screens → resume/positioning, role level or channel. Compare roles that got replies with those that didn't.
   - Screens but no interviews → screening answers (gap, pay, notice). Check the mock coaching state.
   - Drafts edited heavily or skipped → voice or topic mismatch. Diff draft vs final.
   Label each diagnosis with confidence (High/Medium/Low) and the evidence behind it. Small samples (under ~10 applications) get Low.
4. **Propose at most 3 changes**, each tied to one skill:
   ```
   Change N — <skill>
   Evidence: <metric and the files it came from>
   Edit: <exact text to add/replace in SKILL.md, as old → new>
   Expected effect: <which metric should move, by when>
   Revert if: <the metric that would show it didn't help>
   ```
   Prefer changes to rubrics, sources, thresholds and examples over adding rules. Never propose a change that weakens a safety rule (approval before posting/applying, no unconfirmed claims, read-only browsing).
5. **Ask for approval** of each change. Apply only the approved ones to the skill files, then repackage if the user installs from `dist/`.
6. **Record** the retro note and add each applied change to `Skill Changelog.md` with date, skill, the edit, the evidence and the revert condition.
7. **Check last week's changes**: for each changelog entry whose expected-effect date has passed, say whether the metric moved. Recommend keeping or reverting it.

## Between retros

When the user reports a strong signal (an offer, a rejection with a reason, a recruiter questioning a profile claim), capture it in the right vault note the same day and note it as a candidate change for the next retro. Don't edit a skill from one data point unless the user asks.

## Output

Lead with the one thing that matters most this week (usually the weakest funnel stage and the single change most likely to move it), then the scoreboard table, then the proposed changes. Keep it under a screen.
