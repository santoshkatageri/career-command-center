# Comment templates

From sergebulaev/linkedin-skills `skills/linkedin-comment-drafter/references/comment-templates.md` (MIT), with platform-engineering examples written for this skill. Fill from the user's real experience only.

| Code | Template | Skeleton | Use when |
|---|---|---|---|
| T1 | Missing piece | "The <their thesis> argument misses one piece: <what moved>. When <condition>, the real differentiator is <specific skill>, not <their focus>." | You can extend their point with something they didn't name. |
| T2 | Answer the closing question | "<Direct answer>. <One concrete example or number>. <Why it matters for their framing>." | The post ends with a question. Usually the best choice. |
| T3 | Data first | "<A number from your own work>. <The old assumption that broke, and when>. <New rule>." | You have a real metric. |
| T4 | Practitioner observation | "When <condition A>, <system> does X; when <condition B>, it does Y. <The rule behind it>." | You've operated the thing they theorise about. |
| T5 | Counter with concession | "Agree on <point 1>. The part I'd push on is <point 2>. <One reason from a real case>." | You genuinely disagree on one part. |
| T6 | Quotable reframe | "<One line under 12 words>. <Why it's true now, one cause>." | You have a crisp line. |
| T7 | Sharper question | "The harder version of this is <deeper question>. Curious if you've seen <specific case>." | The post leaves the big question open. |

Example (T4, on a post about GitOps drift):
> When the cluster is the source of truth, drift gets fixed by whoever is on call; when Git is, drift becomes a PR someone has to review. We cut weekend pages after moving Helm values into Argo CD, but the review queue became the new bottleneck. How do you keep that queue from rotting?

Strong comments usually: reference one specific line from the post, add one real data point or experience, introduce one new term, end with a question that can start a thread.

Suggested reaction (the user applies it, never the agent): Insightful for T1, T3, T4, T5, T7; Celebrate or Support for T2, T6 when it fits.
