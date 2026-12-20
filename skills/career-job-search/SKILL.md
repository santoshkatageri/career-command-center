---
name: career-job-search
description: Daily job search for Senior/Staff Platform, SRE and DevOps roles in India. Finds roles, scores fit with dealbreakers first, writes the shortlist and per-role notes into the life-os vault, and hands tailored resume/cover-letter work to job-skill. Use for "find jobs", "job search", "today's shortlist", "any new roles", "check companies where I know people", "update my tracker", or a pasted job URL to assess, even when job-skill is not named.
---

# Career job search

This skill is the front door for job search. It decides *what* to search and *how to judge it*, and keeps the vault honest. The heavy lifting of searching boards and generating DOCX packs is already done well by the installed **job-skill** (`anthropic-skills:job-skill`), so call it rather than re-implementing it.

## Paths and sources of truth

| What | Where | Rule |
|---|---|---|
| System of record | `~/workspace/life-os` (Obsidian vault) | Read its `AGENTS.md` first and follow it. |
| One note per real application | `trackers/applications/` (older than 30 days and not Saved: `trackers/applications/archive/`) using `templates/job-application.md` | Stages: Saved, Applied, Screen, Interview, Offer, Rejected, Withdrawn. Never change a stage on inference. |
| Daily shortlist | `wiki/career/agent-shortlists/Agent Shortlist YYYY-MM-DD.md` | Same shape as earlier shortlists. |
| Run log (source material) | `raw/career/agent-runs/YYYY-MM-DD-*.md` | Create new files only; never edit existing raw files. |
| Target companies | `wiki/career/Target Map - Platform SRE India.md` | Use as the first company list. |
| Optional contacts export | `raw/career/linkedin-contacts.csv` | LinkedIn "Connections" export, saved by the user. Only if present. |
| Preferences | `trackers/job-preferences.md` | Dealbreakers, must-haves, nice-to-haves. |
| Careers-page cache | `trackers/career/company-careers.md` | Markdown table: company, careers URL, checked date. |

The nightly vault agent ("Nightly job search (vault)", 11 PM IST) already runs a search. Before searching, check whether today's shortlist exists. If it does, extend it instead of producing a duplicate.


## Records: the vault's markdown is the source of truth

Every execution of this skill, manual or scheduled, leaves its record as markdown in `~/workspace/life-os`, never only in a chat reply, a spreadsheet, JSON or a third-party tool (user's rule, 2026-12-19).

- Append one entry to the day's run log `trackers/runs/YYYY-MM-DD.md` (create it with `date: YYYY-MM-DD` and `type: run-log` frontmatter if missing). Use this exact shape; the career dashboard and career-retro both parse it:
  ```markdown
  ## HH:MM IST · career-job-search · <search | pack | rescore>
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

## Candidate facts (do not overstate)

Read `trackers/candidate-profile.md` in the vault before scoring or writing anything. It holds the confirmed experience, location and relocation rules, certifications, the pay rule and an **Unconfirmed** list. Never claim anything on the Unconfirmed list in a resume, cover letter or fit reason; score a JD requirement that needs it as a gap and say so. Never put pay figures in anything the user sends.

## Workflow

1. **Load context.** Vault `AGENTS.md`, latest shortlist, the Target Map, the base resume, and the frontmatter (company, role, job_url, stage) of every note in `trackers/applications/` **and** `trackers/applications/archive/`.
   - **Skip list.** Drop any role whose company and title match a note (case-insensitive) or whose `job_url` matches, in any stage, archived or not. Applied, Screen, Interview, Rejected and Withdrawn roles are never suggested again.
   - A non-Saved note with a blank role ("Role TBD") means a role at that company may already be applied to: skip unless the title is clearly different, and flag it "possible repeat, role unknown".
   - The archive holds Applied, Rejected and Withdrawn notes whose applied date is more than 30 days old. Notes move there, they are not deleted, and they still count for the skip list.
2. **Pick search terms.** From the user's words if given, otherwise from the `Search terms` section of `trackers/job-preferences.md` (roles, levels, locations, remote terms, recency). If that section is missing, ask the user once and write their answer there.
3. **Search.** Invoke `job-skill` search for the board sweep. For LinkedIn, the built-in browser is signed in and works; most job sites block plain fetches from the cloud container. When `raw/career/linkedin-contacts.csv` exists, also check careers pages of companies where the user has a contact (borrowed from Proficiently's network-scan): cache careers URLs in `trackers/career/company-careers.md` so later runs are fast.
   - **Portal sweep.** Read the `Search terms` and `Portals` sections of `trackers/job-preferences.md`. Don't use roles, levels, places or portals from anywhere else. For each listed portal, build one Google query in the built-in browser:
     `site:<portal> (<roles, each quoted, joined with OR>) (<locations, each quoted, joined with OR>) (<levels joined with OR>)`
     and apply the recency setting (`&tbs=qdr:m` for past month). If the file lists remote terms, run a second query per portal with the remote terms plus at least one location term. A remote term on its own matches company boilerplate. If a portal note says to use the site's own search instead of Google, do that. Google shows about 10 results per page, so open page 2 when page 1 is all hits.
   - **Check every hit on the portal itself**, because Google returns stale and unlisted postings. Tested methods:
     - Ashby: open a `jobs.ashbyhq.com` tab, fetch the posting path from that tab, and read `posting` from the page's `window.__appData = {...};` JSON (`isListed`, `locationName`, `secondaryLocationNames`, `workplaceType`, `descriptionHtml`). A board page (`/<org>`) has `jobBoard.jobPostings`. `api.ashbyhq.com` doesn't work here (CORS in the browser, blocked from the container).
     - Greenhouse: fetch `boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>` in the browser.
     - Other portals: open the page and read its text. A bot-check or login wall makes the link "unverified".
     Drop anything not listed, or that hits a dealbreaker. When a portal's behaviour changes (newly blocked, moved, all junior), update its note in `trackers/job-preferences.md` and say so in the report.
4. **Score every role** with the rubric below. Read the actual JD; a title match is not a fit.
5. **Verify links.** Open each top link. A 403/blocked page is "unverified", never "live". Expired or reposted-as-new roles are dropped.
6. **Write to the vault.** Shortlist note for today, a run log in `raw/career/agent-runs/`, and a `Saved` application note only for roles the user will plausibly apply to. Do not create notes for Skip-rated roles.
   Every application note you create or re-score carries its fit as structured frontmatter, next to the template's fields (the career dashboard reads these; prose like "fit 4/5" in the body is not enough):
   ```yaml
   fit: High            # High | Medium | Low, from the rubric below
   fit_score: 4         # the numeric score, if this run gave one
   fit_scale: 5         # 5 for the shortlist scale, 100 for job-skill's percentage
   fit_gap: "Wants production GCP"   # the single biggest gap, one line
   fit_date: 2026-12-20 # when it was scored
   ```
   When re-scoring an existing note, change only these `fit*` lines. Never touch `stage`, `applied`, `action_date` or `next_action` on an existing note unless the user says so.

   Each Saved note is also a lead in the dashboard's inbox, so record what makes it checkable:
   ```yaml
   req_id: "JR2021500"        # the employer's requisition / job ID, exactly as shown; blank if none
   apply_url: "https://..."   # the employer's own apply page (ATS or careers site), not an aggregator copy
   verified: 2026-12-20       # date you opened apply_url and saw the role still open; leave blank if 403, bot check or not opened
   blocker: "On-site Pune only"   # a hard blocker, if any (a fit gap goes in fit_gap)
   conflicts:                 # details that disagree between sources; one line each
     - "Pay: posting says ₹30-40L, recruiter says ₹22L fixed"
   source: "Naukri search 2026-12-20"   # where the role was found
   application_channel:       # how it was or will be applied: Referral, Direct or Recruiter; blank until applied
   ```
   Before creating a note, look for an existing one with the same employer and `req_id` (or the same employer and title when there is no ID). If one exists, add what's new to it and list any disagreement under `conflicts:` instead of creating a duplicate. A recruiter message about a role you already have is the same lead.

   When the user reports a stage change, also set that step's dated milestone if it's empty: `applied`, `screened`, `interviewed`, `offered`, or `closed` (rejected or withdrawn). Keep earlier milestones; they are how the funnel still counts an interview after a rejection. Put an upcoming interview's date in `interview_date`.
7. **Materials on request only.** Tailored resume and cover letter go through job-skill. The resume must not gain any skill that is not on the base resume or confirmed by the user.
8. **Report** using the format below. Top 5 maximum.

Never submit an application, send a recruiter message, or connect with anyone on the user's behalf. Draft; the user sends.

## Fit rubric (dealbreakers first)

Adapted from Proficiently's fit scoring. Apply in order and stop at the first Skip.

1. **Dealbreakers → Skip.** Anything on the dealbreaker list in `trackers/job-preferences.md` (location, contract-only, pay under the floor in the candidate profile, clearance or visa, L1 support).
2. **Must-haves.** the must-have list in `trackers/job-preferences.md`; a cloud on the profile's Unconfirmed list counts only as "learning".
3. **Nice-to-haves.** the nice-to-have list in `trackers/job-preferences.md`.
4. **Rating.**
   - **High**: no dealbreaker, all must-haves, 2+ nice-to-haves.
   - **Medium**: no dealbreaker, most must-haves, or all must-haves with few nice-to-haves.
   - **Low**: real gaps in must-haves. Mention only if the list is thin.
   - **Skip**: any dealbreaker.

For each High/Medium role, name the single biggest gap (for example "wants production ownership of a cloud that is on your Unconfirmed list") so the user can decide quickly.

## Report format

```
## Shortlist for <date> (<n> new, <m> already in vault)

1. <Title> at <Company> (<location, mode>)
   Fit: High. Why: <one line from the JD>. Gap: <one line>.
   Pay: <stated / not stated>. Link: <direct employer or LinkedIn URL> (verified | unverified)
   Contact: <name, title> (only if in the contacts export)

Vault: wrote <shortlist note>, <k> Saved notes.
Next: say "pack for 1 and 3" to get tailored resume + cover letter via job-skill.
```

If nothing new clears Medium, say that plainly in one line. A thin day is information, not a failure to hide.

## Learning from feedback

When the user rejects a role with a reason ("no service companies", "nothing under my floor"), add it to the dealbreakers or nice-to-haves in `trackers/job-preferences.md` and mention the change in one line.
