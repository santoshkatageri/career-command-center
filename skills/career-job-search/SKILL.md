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
| One note per real application | `trackers/applications/` using `templates/job-application.md` | Stages: Saved, Applied, Screen, Interview, Offer, Rejected, Withdrawn. Never change a stage on inference. |
| Daily shortlist | `wiki/career/agent-shortlists/Agent Shortlist YYYY-MM-DD.md` | Same shape as earlier shortlists. |
| Run log (source material) | `raw/career/agent-runs/YYYY-MM-DD-*.md` | Create new files only; never edit existing raw files. |
| Target companies | `wiki/career/Target Map - Platform SRE India.md` | Use as the first company list. |
| Optional contacts export | `raw/career/linkedin-contacts.csv` | LinkedIn "Connections" export, saved by the user. Only if present. |
| Preferences | `trackers/job-preferences.md` | Dealbreakers, must-haves, nice-to-haves. |
| Careers-page cache | `trackers/career/company-careers.md` | Markdown table: company, careers URL, checked date. |

The nightly vault agent ("Nightly job search (vault)", 11 PM IST) already runs a search. Before searching, check whether today's shortlist exists. If it does, extend it instead of producing a duplicate.


## Records: the vault's markdown is the source of truth

Every execution of this skill, manual or scheduled, leaves its record as markdown in `~/workspace/life-os`, never only in a chat reply, a spreadsheet, JSON or a third-party tool (user's rule, 2026-12-19).

- Append one entry to the day's run log `trackers/runs/YYYY-MM-DD.md` (create it with `type: run-log` frontmatter if missing): time (IST), skill and mode, what was read, files written or changed, the outcome, and anything that failed or was blocked. Add a `Feedback:` line with the user's verdict whenever they give one (kept, edited, skipped, and why); career-retro learns from these.
- Write results to the vault paths in this skill. If the vault can't be reached, say so plainly and write nowhere else.
- When an outside tool holds a copy (Buffer, LinkedIn, Gmail, an exam portal), record its id or URL in the markdown note. If the two disagree, the markdown wins and the mismatch is flagged.
- Follow the vault's `AGENTS.md`: never edit or delete existing files in `raw/`; new files only.

## Candidate facts (do not overstate)

Read `trackers/candidate-profile.md` in the vault before scoring or writing anything. It holds the confirmed experience, location and relocation rules, certifications, the pay rule and an **Unconfirmed** list. Never claim anything on the Unconfirmed list in a resume, cover letter or fit reason; score a JD requirement that needs it as a gap and say so. Never put pay figures in anything the user sends.

## Workflow

1. **Load context.** Vault `AGENTS.md`, latest shortlist, the Target Map, open application notes (to skip duplicates), and the base resume.
2. **Pick search terms.** From the user's words if given, otherwise: Senior/Staff/Lead Platform Engineer, SRE, DevOps, Cloud Infrastructure. Locations: from `trackers/job-preferences.md`.
3. **Search.** Invoke `job-skill` search for the board sweep. For LinkedIn, the built-in browser is signed in and works; most job sites block plain fetches from the cloud container. When `raw/career/linkedin-contacts.csv` exists, also check careers pages of companies where the user has a contact (borrowed from Proficiently's network-scan): cache careers URLs in `trackers/career/company-careers.md` so later runs are fast.
   - **ATS boards (Ashby).** Many product companies post only on their own Ashby board, which the big job sites miss. In the built-in browser, run these Google searches (add `&tbs=qdr:m` to keep to the past month):
     - Combined role query (main one): `site:jobs.ashbyhq.com ("SRE" OR "site reliability" OR "devops" OR "platform engineer" OR "infrastructure engineer") ("india" OR "bengaluru" OR "bangalore") (senior OR staff OR lead)`
     - Remote variant (the user's original, which works): `site:jobs.ashbyhq.com "platform engineer" "Senior devops" "remote" "worldwide" "india"`
     Google shows about 10 results per page, so open page 2 when page 1 is all hits. Don't put "worldwide" in the combined query: it matches company boilerplate ("customers worldwide") and returns US and EU-only roles (tested 2026-12-20).
     Google results include stale and unlisted postings, so check every hit on the posting itself. Open a `jobs.ashbyhq.com` tab, fetch each posting path from that tab, and read `posting` out of the `window.__appData = {...};` JSON in the page: `isListed`, `locationName`, `secondaryLocationNames`, `workplaceType`, `descriptionHtml`. A board page (`/<org>`) has `jobBoard.jobPostings`. `api.ashbyhq.com` doesn't work here (CORS in the browser, blocked from the container). Drop anything not listed, remote-only in a region that excludes India, or on-site outside Bengaluru or Hubballi.
   - Greenhouse and Lever versions of these searches mostly returned unrelated roles (tested 2026-12-20). Use them only for a named company. Greenhouse postings can be checked with `boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>` fetched in the browser.
   - **Naukri.** Public search pages work in the built-in browser without signing in. Its JSON search API asks for a captcha, so read the result cards on the page.
4. **Score every role** with the rubric below. Read the actual JD; a title match is not a fit.
5. **Verify links.** Open each top link. A 403/blocked page is "unverified", never "live". Expired or reposted-as-new roles are dropped.
6. **Write to the vault.** Shortlist note for today, a run log in `raw/career/agent-runs/`, and a `Saved` application note only for roles the user will plausibly apply to. Do not create notes for Skip-rated roles.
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
