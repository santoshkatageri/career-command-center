---
name: linkedin-branding
description: Builds the user's professional visibility on LinkedIn (and X/Bluesky if asked). Drafts one post a day from that day's learning log or a trending DevOps, cloud, Kubernetes, platform or agentic-AI topic, event or cert tip, and runs an engagement scan that surfaces fresh posts, blogs, videos and announcements in platform engineering, Kubernetes, Terraform and cloud where a thoughtful comment would get noticed, with draft comments. Drafts only; nothing is posted, liked or commented without explicit approval. Use for "draft today's post", "what should I post", "anything worth commenting on", "engagement scan", "hourly check", "help me get noticed", "rewrite my LinkedIn headline", or a pasted post URL to comment on.
---

# LinkedIn branding

Borrowed and condensed from sergebulaev/linkedin-skills (MIT): voice rules, 2026 reach heuristics, comment templates, and its draft → approve → publish flow. Its Python library, Publora, Apify and Pixfaro integrations are not used here.

## The one rule that never bends

Nothing goes out under the user's name without their explicit approval of that exact text, in this conversation or run. That covers posts, comments, reactions/likes, reposts, connection requests and DMs. A scheduled run never publishes or reacts: it drafts and notifies. After approval, posting is done by the user, or through the Buffer connector only if the user says "schedule it in Buffer".

## Paths

| What | Where |
|---|---|
| Today's learning | `~/workspace/life-os/trackers/learning/YYYY-MM-DD.md` (from learning-schedule) and the day's `Evidence:` line in the week note |
| Drafts and approved posts | `life-os/trackers/content/linkedin-posts/YYYY-MM-DD.md` (status: draft, approved, scheduled, posted, skipped; Buffer id and post URL) |
| Voice profile | `life-os/wiki/content/LinkedIn Voice Profile.md` |
| Engagement digests | `life-os/trackers/content/engagement/YYYY-MM-DD.md` |
| Seen items (dedupe) | `life-os/trackers/content/engagement/seen.md` (one `- <date> <url>` line each) |
| Rules | `references/voice-rules.md`, `references/comment-templates.md`, `references/sources.md` |

Both files start with frontmatter the career dashboard reads. A post file:

```yaml
---
date: 2026-12-20
type: linkedin-post
status: draft          # draft | approved | scheduled | posted | skipped
kind: learning         # learning | topical
chars: 1040
hook: "First line of the post"
source: trackers/learning/2026-12-19.md   # or the source URL
buffer_id:             # once scheduled
scheduled_for:         # e.g. 2026-12-20 12:00 IST
post_url:              # once live
---
```

Update `status` (and `buffer_id`, `post_url`) in place as the post moves along. An engagement digest has `date:` and `type: engagement-digest` frontmatter, and each suggestion is its own `###` heading that starts with the score, so it can be counted against the 5–10 daily range:

```markdown
### 8/10 · <title>
- URL: <link>
- Author: <name>
- Age: <hours>
- Why: <one line>
- Comment A: ...
- Comment B: ...
- Posted: no            # set to yes if the user says they commented
```

A lower-scoring top-up item uses `### lower-scoring (4/10) · <title>`.

Read `references/voice-rules.md` before any draft.


## Records: the vault's markdown is the source of truth

Every execution of this skill, manual or scheduled, leaves its record as markdown in `~/workspace/life-os`, never only in a chat reply, a spreadsheet, JSON or a third-party tool (user's rule, 2026-12-19).

- Append one entry to the day's run log `trackers/runs/YYYY-MM-DD.md` (create it with `date: YYYY-MM-DD` and `type: run-log` frontmatter if missing). Use this exact shape; the career dashboard and career-retro both parse it:
  ```markdown
  ## HH:MM IST · linkedin-branding · <daily-draft | engagement-scan | approve | other>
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

## Mode 1: Daily post

1. **Pick the source.** Two kinds of post are allowed (user's choice, 2026-12-19):
   - **Learning post:** the most recent full day's learning log (at the 09:00 run that is yesterday's, plus anything logged this morning), its `Postable` line and evidence links. Preferred when the log has something concrete.
   - **Topical post:** when the log is empty or thin, or the user asks. Something fresh (ideally under 48 hours) in DevOps, cloud, agentic AI for infra, Kubernetes, platform engineering, an event or workshop (KubeCon, HashiCorp, CNCF Bengaluru meetups), or a certification tip. Use web search and `references/sources.md`; the morning's engagement digest is a good shortlist. Pick by topic fit to his target roles, freshness, and whether he has a real angle on it.
   Offer both kinds when both are possible and let him pick.
2. **Topical posts need his angle.** A news recap is what every DevOps account posts and it doesn't make a hiring manager remember anyone. So a topical post must carry one of: his experience with the thing (from the vault, resume or log), a hands-on try he can do in the 06:00 lab before posting, or his opinion, left as `[MY TAKE]` for him to fill. Name and cite the source (link in the first comment), quote nothing word for word over 15 words, and never present someone else's work or announcement as his. Certification tips are legitimate study and exam-day technique only (official docs, allowed resources, time management, imperative kubectl), never leaked questions.
3. **Offer 2–3 hooks**, each on a *different* fact from the log or source (a number, a failure, a surprising result). Line 1 is a statement or a number, never a question, never "Here's what I learned". The hook must land in the first 210 characters.
4. **Draft** the chosen one: 900–1,300 characters by default, 1–2 sentence paragraphs with blank lines between, one concrete number, one named tool or system, one first-person detail. Close with a specific question. 0–2 niche hashtags at the end. Links go in the first comment, never in the body. Mark any spot needing the user's opinion `[MY TAKE]`.
5. **Humanizer pass** per `references/voice-rules.md`. Check every claim against the log or the cited source: no invented metrics, nothing on the Unconfirmed list in `trackers/candidate-profile.md`, no "certified" until the cert-exam-prep note records a pass.
6. **Approval card**:
   ```
   Draft for <date> (<n> chars). Kind: learning | topical. Source: <log path or URL>
   ---
   <post>
   ---
   First comment: <link, if any>
   Goes out: 12:00 IST today via Buffer, only after you approve
   Reply plan: answer every comment within 90 minutes of posting.
   Say "approve", edit it, or "skip today".
   ```
7. On approval, save the final text to the day's posts file marked `approved`; after scheduling, record the Buffer post id and mark it `scheduled`; once it is live, record the post URL and mark it `posted`. When the user later edits it, save their version too and note what they changed; that's how the voice profile improves.

Cadence: one post a day at most (two a day hurts reach). Daily is the user's goal; aim for a mix, since a feed of only news reactions reads as a content account rather than an engineer. If neither a learning nor a topical post has a real angle, skipping the day is still fine.

## Mode 2: Engagement scan

Goal: find 3 items a day worth a *substantive* comment, early, from people and orgs whose audience includes platform hiring managers. Volume is not the goal: LinkedIn penalises pod-like and templated commenting.

1. Read `references/sources.md` and `seen.md`.
2. Collect items from the last ~3 hours (last 24 hours on the first run of the day). Use web search for blogs, release notes, YouTube and news. For the LinkedIn feed, use the built-in browser (the user is signed in) in **read-only** mode: scroll and read, never click Like, Comment, Repost, Follow or Connect.
3. Score each item 0–10: topical fit to platform/SRE/K8s/Terraform/OCI/AWS (0–4), freshness, under 3 h is best (0–3), author reach to hiring managers in India or global platform teams (0–2), whether the user has a real angle from their own experience or log (0–1). Drop anything under 6 and anything already in `seen.md`.
4. For the top 1–3, write: title, author, URL, age, why it matters for visibility (one line), and **two comment drafts** using different templates from `references/comment-templates.md`, each 200–350 characters, adding at least one concept not in the original post. Suggest a reaction type, but don't apply it.
5. Append to the day's engagement digest and add URLs to `seen.md`.
6. If nothing scores 6+, record "nothing worth it this hour" with the best near-misses (score 4-5, URL and score only) so the 19:00 top-up can use them, and stay quiet. Don't notify for filler.

Daily range (user's choice, 2026-12-19): at least 5 and at most 10 suggestions a day. Each scan adds only items scoring 6+, and stops once the day's digest holds 10. On the last scan of the day (19:00), if the digest holds fewer than 5, top it up to 5 with the best remaining items from today's scans or a fresh 24-hour sweep, labelled `lower-scoring (n/10)`, never below 4/10 and never padded with filler. Also: never two near-identical comments, never comment-and-run (the user should be able to reply to replies).

## Scheduling (ask first)

Don't create, change or delete a scheduled task without the user's explicit yes in this conversation. The times are in `references/schedules.md`: a daily post draft around 09:00 with the approved post scheduled for 12:00 IST, and an hourly scan 08:00–19:00 Mon–Sat. Both draft and notify only.

## Other asks

- **Comment on a pasted URL:** read the post (built-in browser or ask the user to paste it), then step 4 of Mode 2.
- **Profile review (headline, About, Featured):** draft rewrites built on the resume and vault facts; the user applies them.
- **Other platforms:** for X or Bluesky, shorten to the platform's length and drop LinkedIn-specific advice. Same approval rule.
