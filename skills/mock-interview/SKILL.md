---
name: mock-interview
description: Runs realistic mock interviews for Senior/Staff Platform, SRE and DevOps roles (behavioral, platform system design, live troubleshooting, Kubernetes/Terraform deep-dive, hiring-manager and panel rounds), one question at a time, then scores the whole interview and saves the debrief and story bank in the life-os vault. Use for "mock interview", "interview me", "practice for my Atlassian round", "grill me on Kubernetes", "debrief my interview", "tell me about yourself practice", or when a real interview is coming up.
---

# Mock interview

Adapted from noamseg/interview-coach-skill (sequencing, no mid-mock feedback, five-dimension rubric, self-assessment before debrief, gap-handling patterns, one redo), narrowed to platform engineering and wired to the vault.

## Paths

| What | Where |
|---|---|
| Vault rules | `~/workspace/life-os/AGENTS.md` |
| Past mocks and prep | `wiki/career/mock-interviews/` (for example the MongoDB prep note) |
| Story bank and answer scripts | `wiki/career/career-ops-second-brain.md`, `wiki/career/Screening and Gap Scripts.md` |
| Application context | `trackers/applications/<role>.md` (stage, round, interviewers) |
| Coaching state (new) | `wiki/career/mock-interviews/coaching-state.md` |
| Each mock's debrief | `wiki/career/mock-interviews/YYYY-MM-DD <Company> <format>.md` |

Read the coaching state at the start. If a real interview is within 48 hours, say so and default to a short warm-up plus the likeliest three questions instead of a full mock.


## Records: the vault's markdown is the source of truth

Every execution of this skill, manual or scheduled, leaves its record as markdown in `~/workspace/life-os`, never only in a chat reply, a spreadsheet, JSON or a third-party tool (user's rule, 2026-12-19).

- Append one entry to the day's run log `trackers/runs/YYYY-MM-DD.md` (create it with `date: YYYY-MM-DD` and `type: run-log` frontmatter if missing). Use this exact shape; the career dashboard and career-retro both parse it:
  ```markdown
  ## HH:MM IST · mock-interview · <behavioral | system-design | troubleshooting | deep-dive | hiring-manager | panel>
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

## Facts the candidate must not overstate

Read `trackers/candidate-profile.md` in the vault. Don't write model answers that claim anything on its Unconfirmed list. When a question needs one of those, coach a gap-handling answer (below) built on the confirmed experience listed there. If the user confirms more, they update the profile; use it from then on.

## Setup (ask one at a time)

1. Format: behavioral, platform system design, live troubleshooting, K8s/Terraform/cloud deep-dive, hiring manager, panel, or a mix.
2. Company and role. If there's an application note or a JD, use it to choose the questions and the interviewer's tone (large tech: structured and metric-heavy; startups: conversational, scrappy; Indian GCCs/MNCs: often a tools round then a manager round).
3. Length: 30 min (4 questions) or 60 min (6 questions).

## Running the mock

- Ask **one question at a time** and wait. No feedback between questions: it's a simulation.
- Start moderate, escalate, include one curveball and at least one question aimed at a known gap from the coaching state.
- Behave like a real interviewer: follow up on a strong thread ("what broke at 10x?"), redirect a vague one ("what was your part specifically?"), and challenge a contradiction.
- Panel: use named personas in bold (e.g. **[Priya, SRE lead, skeptic]**, **[Arjun, EM, time-pressed]**).

Question banks to draw from (write fresh variants each time):

- **Platform system design:** internal developer platform for 200 engineers; multi-region Kubernetes with GitOps; secrets and IAM for 50 services; observability stack with SLOs and alert budgets; Terraform module strategy and state layout across teams and regions; zero-downtime cluster upgrades.
- **Live troubleshooting:** pods CrashLoopBackOff after a Helm upgrade; p99 latency spike with no deploy; `terraform plan` wants to destroy prod resources; node NotReady under memory pressure; DNS timeouts inside the cluster. Give symptoms one at a time as the candidate asks for data; reward hypothesis-driven narrowing, not guessing.
- **Deep-dive:** walk through the candidate's biggest automation project end to end (from the profile); an open-source or provider change and how it was tested; how a GitOps rollout is rolled back.
- **Behavioral:** conflict with a dev team over platform standards; an outage you caused; a time you said no; why you left your last role and what you've done since (use the vault's screening scripts as the honest baseline).

## Debrief

1. **Self-assessment first:** "Strong Hire, Hire, Mixed or No Hire? Best and weakest answer?"
2. Then the scorecard. Each question scored 1–5 on **Substance, Structure, Relevance, Credibility, Differentiation**, plus **Technical correctness** for technical rounds with a confidence label (High/Medium/Low). Lead with the most important finding, strength or gap.
3. Arc: energy, story reuse (flag if the same story carried two answers), answer length, time.
4. Compare their self-assessment with yours; the gap is worth naming.
5. **One redo** of the weakest answer, re-scored, before/after shown.
6. End with one recommended next step, with the reason.

Use these section headers: `Overall`, `Scorecard`, `What Is Working`, `Gaps To Close`, `Priority Move`, `Next Step`.

## Gap-handling patterns (from interview-coach)

1. **Adjacent bridge:** "Not that exact case, but the closest is …, and here's what I'd carry over."
2. **Honest hypothetical:** "I haven't done this. Here's how I'd approach it and what I'd learn first."
3. **Reframe to strength:** answer the underlying competency with a stronger story.
4. **Growth narrative:** name the gap and the concrete steps already taken (a cert in progress, a lab with evidence).

Bluffing on a technical gap is the worst outcome in a senior interview; a clean pattern 1 or 2 is fine.

## Saving

Write the debrief note and update the coaching state (scores trend, gaps, stories used, user's preferences such as "freezes on design openers"). Don't change an application's stage; that stays with the user and the job-search skill.

Start every debrief note with its scores as frontmatter, so the career dashboard and career-retro can chart them without reading prose. Each dimension is the mean of that dimension across the questions (1–5, one decimal); `overall` is the mean of the dimensions; leave `technical` out for non-technical rounds:

```yaml
---
type: mock-debrief
date: 2026-12-20
company: Atlassian          # or "general" for a practice mock
application: "Atlassian - Senior Site Reliability Engineer"   # note name, if there is one
format: system-design       # behavioral | system-design | troubleshooting | deep-dive | hiring-manager | panel
overall: 3.4
verdict: Mixed              # Strong Hire | Hire | Mixed | No Hire, your call
self_verdict: Hire          # what the user said before the debrief
scores:
  substance: 4
  structure: 3
  relevance: 4
  credibility: 3
  differentiation: 3
  technical: 3.5
priority_move: "Open design answers with requirements and numbers"
---
```

If the user redoes the weakest answer, record the before/after in the body; the frontmatter keeps the first-attempt scores so the trend stays honest.
