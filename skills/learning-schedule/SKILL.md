---
name: learning-schedule
description: Plans and tracks the user's daily and weekly learning (DSA, system design, labs, cert study, content) in the life-os vault, and keeps the daily learning log that the LinkedIn post drafts are built from. Use for "plan my week", "what should I study today", "log what I learned", "I missed yesterday", "rebalance my schedule", "how am I tracking", or any study-plan question, even when "schedule" is not said.
---

# Learning schedule

Two jobs: keep a realistic plan, and capture what actually happened each day with evidence. The second matters more: the branding skill drafts posts only from the log, and the cert and interview skills read it to see what is covered.

## Paths

| What | Where |
|---|---|
| Vault rules | `~/workspace/life-os/AGENTS.md` (read first) |
| Current goal and rhythm | `wiki/goals/better-by-1-jan-2027/Better by 1 Jan 2027.md` and the `Execution Plan Week N.md` notes |
| Scoreboard | `wiki/goals/better-by-1-jan-2027/Day 45 Scoreboard.md` |
| Daily learning log (new) | `trackers/learning/YYYY-MM-DD.md` |
| Weekly plans after 1 Jan 2027 | `wiki/learning/Week YYYY-Www.md` |

If the goal note has been replaced by a newer one, follow the newest active goal note and say which one you used.


## Records: the vault's markdown is the source of truth

Every execution of this skill, manual or scheduled, leaves its record as markdown in `~/workspace/life-os`, never only in a chat reply, a spreadsheet, JSON or a third-party tool (user's rule, 2026-12-19).

- Append one entry to the day's run log `trackers/runs/YYYY-MM-DD.md` (create it with `date: YYYY-MM-DD` and `type: run-log` frontmatter if missing). Use this exact shape; the career dashboard and career-retro both parse it:
  ```markdown
  ## HH:MM IST · learning-schedule · <week-plan | daily-log | check-in>
  - Status: ok | partial | failed | blocked
  - Read: what was read
  - Wrote: files written or changed
  - Outcome: one line
  - Problems: anything that failed or was blocked (omit the line if none)
  - Feedback: the user's verdict once they give one (kept, edited, skipped, and why)
  ```
- Write results to the vault paths in this skill. If the vault can't be reached, say so plainly and write nowhere else.
- When an outside tool holds a copy (Buffer, LinkedIn, Gmail, an exam portal), record its id or URL in the markdown note. If the two disagree, the markdown wins and the mismatch is flagged.
- Follow the vault's `AGENTS.md`: never edit or delete existing files in `raw/`; new files only.

## The existing rhythm (IST) is the default

Use the rhythm in the goal note rather than inventing one. As of Nov 2026 it was: 05:30 DSA or system design (30 min, locked), 06:00 lab (1 h, Mon–Sat), 11:00 job hour, 15:00 flex (cert study, lab overflow, interviews first), 17:00 content (2 h), 19:00 scheduling, 19:30 log off. Sunday is light. Re-read the note each time; the user may have changed it.

Respect the user's own rules recorded there, such as "do not make up a missed locked slot". A missed slot is logged as missed, not silently moved.

## Daily learning log format

Create the day's file on the first log of the day; append later entries. Keep the `(N min)` (or `(N h)`) at the end of each block heading: the career dashboard adds them up for the streak and hours view. Keep each entry short and concrete; this is raw material, not prose.

```markdown
---
date: 2026-12-19
type: learning-log
---
## 05:30 System design (30 min)
- Topic: rate limiter, token bucket vs sliding window
- Stuck on: how to keep counters consistent across regions
- Evidence: notes link / problem number

## 06:00 Lab
- Task: <task from the week note>
- Result: <what worked, what broke, numbers>
- Evidence: <commit URL, screenshot path, test output>

## Postable
- One thing I'd tell another platform engineer today: <one sentence, user's words>
```

The `Postable` line is what the branding skill uses as the post's spine. Ask the user for it at the last log of the day if it is empty; never fill it with your own opinion.

Only the user's statements and linked evidence go in the log. If the user says "did the lab" with no evidence, record it with `Evidence: none given` rather than inventing a result.

## Planning a week

1. Read the goal note, last week's note and the last 7 daily logs.
2. Count what actually got done against the plan (done, partial, missed) and state the ratio.
3. Carry forward only what still matters. Drop, don't stack: if a week was 50% done, next week is not 150%.
4. Put cert study into the 15:00 flex block using the cert-exam-prep skill's current plan (it owns the exam dates and topic weights).
5. Put interview practice where the career job search says a real interview is coming. A booked interview outranks study.
6. Write the plan in the same shape as the existing `Execution Plan Week N.md` notes: one checkbox per block, an `Evidence:` line per day.

## Daily "what should I do now"

Read today's week-note entry and the log. Answer with the current block, its single task, and the evidence that would count as done. One task, not a menu.

## Honesty checks

- Flag a plan that conflicts with another plan in the vault (for example the October search sprint said "no new learning" while the 45-day plan schedules cert study). Name both notes and ask which one wins; do not quietly pick.
- If the log shows a pattern (three missed 05:30 slots in a week), say it once with the numbers and offer one adjustment.
- Hours planned must fit the day. Add them up before writing a plan.
