# Metric definitions

All counts come from vault files only. "Week" is Monday to Sunday, IST.

| Metric | Definition | Source |
|---|---|---|
| Shortlisted | Roles listed in the week's Agent Shortlist notes | `wiki/career/agent-shortlists/` |
| Applied | Application notes whose `applied` date falls in the week | `trackers/applications/` |
| Apply rate | Applied ÷ shortlisted High/Medium roles | both |
| Screen rate | Notes that reached Screen ÷ applied (trailing 4 weeks, so recent applications have time) | `trackers/applications/` |
| Interview rate | Reached Interview ÷ reached Screen | same |
| Offer rate | Reached Offer ÷ reached Interview | same |
| Days to first reply | Days between `applied` and the first activity-log row from the company | activity log |
| Skip reasons | Reasons the user gave for not applying, counted | shortlists, run logs |
| Learning completion | Done ÷ planned blocks with evidence | week notes, `trackers/learning/` |
| Mock average | Mean of each rubric dimension over the week's mocks | `wiki/career/mock-interviews/` |
| Cert margin | Latest timed mock minus official pass mark | `wiki/learning/certs/` |
| Post approval rate | Posts approved ÷ drafted | `trackers/content/linkedin-posts/` |
| Edit distance | Share of words the user changed between draft and approved text (rough) | same |
| Post results | Impressions, reactions, comments, profile views 48 h after posting, if the user or Buffer analytics recorded them | same |
| Comment uptake | Suggested comments the user actually posted ÷ suggested; author replies received | `trackers/content/engagement/` |
| Inbound | Recruiter or hiring-manager contacts, with the channel they came from | application notes, run logs |
