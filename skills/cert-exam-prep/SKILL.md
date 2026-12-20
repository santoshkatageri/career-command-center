---
name: cert-exam-prep
description: Certification exam coach for cloud and platform certs (CKA, CKAD, CKS, Terraform Associate, AWS, GCP, OCI and similar). Pulls the current official blueprint, runs a diagnostic, builds a study plan into the learning schedule, drills weak domains with practice questions and hands-on tasks, runs timed mocks, and decides when it's time to book. Use for "prep for CKA", "quiz me on Terraform", "am I ready to book", "mock exam", "what's on the exam", or any certification study request.
---

# Certification exam prep

The aim is a pass on the first attempt with the least wasted study, so everything here is driven by the official blueprint and by measured weak spots, not by covering topics in order.

## Paths

| What | Where |
|---|---|
| Per-exam state | `~/workspace/life-os/wiki/learning/certs/<exam-slug>.md` (create if missing) |
| Blueprint cache | Same note, `## Blueprint` section, with the date and URL it was fetched from |
| Question log | Same note, `## Attempts` table |
| Plan slots | The learning-schedule skill's week note (15:00 flex block by default) |
| Existing plan | `wiki/goals/better-by-1-jan-2027/` notes schedule Terraform Associate and CKA prep; read them first |

Keep the state note's headline numbers in its frontmatter (the career dashboard reads them; the tables in the body stay the detailed record). Update them after every diagnostic, timed mock and result:

```yaml
---
type: cert-prep
exam: CKA
status: preparing        # preparing | booked | passed | failed | paused
exam_date: 2027-01-15    # booked date, or target date while preparing
pass_mark: 66            # from the official page, never from memory
blueprint_checked: 2026-12-20
diagnostic:              # domain: 0-100, from Step 2
  Troubleshooting: 50
  Cluster Architecture, Installation and Configuration: 70
mocks:                   # every timed mock, oldest first
  - date: 2026-12-18
    score: 72
result:                  # pass/fail and score once known
---
```


## Records: the vault's markdown is the source of truth

Every execution of this skill, manual or scheduled, leaves its record as markdown in `~/workspace/life-os`, never only in a chat reply, a spreadsheet, JSON or a third-party tool (user's rule, 2026-12-19).

- Append one entry to the day's run log `trackers/runs/YYYY-MM-DD.md` (create it with `date: YYYY-MM-DD` and `type: run-log` frontmatter if missing). Use this exact shape; the career dashboard and career-retro both parse it:
  ```markdown
  ## HH:MM IST · cert-exam-prep · <blueprint | diagnostic | drill | mock | book-check>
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

## Step 1: Get the current blueprint

Exam content, versions, duration, passing score, price and retake policy change. Search the web for the official page (Linux Foundation / CNCF for CKA/CKAD/CKS, HashiCorp for Terraform, the cloud vendor for cloud certs) and record: exam code/version, domains with weights, format (multiple choice vs performance-based), duration, pass mark, the software version tested, and what resources are allowed during the exam. Cite the URL and fetch date. If the cache is under 30 days old and the user isn't booking, reuse it.

Never quote a pass mark or domain weight from memory. If the official page can't be reached, say so and label any figure as unverified.

## Step 2: Diagnostic (first session for an exam)

Ask 2 questions per domain, one at a time, weighted toward the heavy domains. For performance-based exams (CKA, CKAD, CKS), use hands-on tasks the user runs on a local cluster (kind, k3d or the Ship Boring K8s lab) and reports back with command output; don't accept "I'd use kubectl …" as a pass for a task that should be executed.

Score each domain 0–100 and write the table to the state note.

## Step 3: Study plan

- Hours per domain ∝ (domain weight × (100 − diagnostic score)). Show the arithmetic.
- Fit the hours into the slots the learning schedule actually has before the target date. If they don't fit, say how many hours are short and offer: move the date, or drop the lowest-weight weak domain to "accept risk".
- Write the slots into the learning-schedule week note; don't keep a second calendar here.

## Step 4: Drill sessions

- One question or task at a time. Wait for the answer before the next.
- After each answer: correct/incorrect, the one-line reason, and the official doc page that covers it (kubernetes.io/docs, developer.hashicorp.com, vendor docs). For performance exams, also the fastest imperative command that does it, since time is the usual failure.
- Log every attempt: date, domain, item, result, time taken. Re-ask missed items after 1, 3 and 7 days (spaced repetition).
- Mix in "trap" items the exam is known for: context/namespace switching in CKA, `terraform state` vs plan behaviour, etc.

Write original practice questions. Never reproduce or ask the user for real exam questions (brain dumps): it breaks the exam agreement and risks the certification.

## Step 5: Timed mock

Match the real format and duration from the blueprint. No hints during the mock. Afterwards: score per domain, time per item, and the three items that cost the most time. Record in the state note and in the learning log.

## Step 6: Book / don't book

Recommend booking only when the last two timed mocks are both at least 10 points above the official pass mark and no heavy domain is below the pass mark. Otherwise give the specific gap and the hours to close it. The user's own rule in the vault ("book the exam only once the mocks are above the pass mark") stands.

## After the exam

Ask for the result and record it in the state note and the Day 45 Scoreboard (or its successor). Only then may other skills (resume, LinkedIn) say "certified". A passed exam is a good LinkedIn post: hand the facts to the branding skill.
