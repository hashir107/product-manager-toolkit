---
type: evidence-note
observed_at: 2000-01-10
curated_at: 2000-01-10
environment: production (read replica snapshot), fictional
code_revision:
  repo: main
  commit: 0000000000000000000000000000000000000000
  deployed_verified: false
  paths: [app/jobs/digest_job.rb]
labels: [Verified observation, Verified implementation, Hypothesis/open question]
topics: [weekly-digest]
status: current
revalidate_when: [digest_job.rb changes, the opt-in default changes]
---
# Weekly digest: 14 reported non-deliveries are all opted-out accounts (fictional)

Internal business information (fictional example).

## Question and impact
Support reported 14 tickets in a week saying the weekly digest never arrives. Does the system fail to send, or is it not meant to send?

## Conclusions
| # | Claim | Label | Evidence |
|---|---|---|---|
| 1 | All 14 accounts have `digest_enabled = false`. | Verified observation | Query-log entry 3 (2000-01-10 09:12 UTC, 14 rows), replica lag 2 s |
| 2 | `DigestJob` skips accounts with `digest_enabled = false`. | Verified implementation | `app/jobs/digest_job.rb`, commit `0000000`, deployment not verified |
| 3 | Accounts created after the March signup redesign default to `false`. | Hypothesis/open question | 11 of 14 were created after it; the signup code was not inspected |

## Environment, population, window
Production replica. Population: the 14 account IDs from the tickets. Window: tickets from 2000-01-03 to 2000-01-09.

## Findings
The digest did not fail; it was never due. Most affected accounts joined after a signup change that appears to default the setting to off.

## Confidence and limitations
Medium. Claim 3 is unverified. Replica lag was 2 s, so recent opt-outs are included. Email delivery logs were not available, so the "not sent" part rests on the job logic (claim 2), not on delivery evidence.

## Revalidation triggers
A change to `digest_job.rb`, the signup default, or a new batch of tickets.

## Next action
Check the signup code (read-only). A product decision on the default is needed from Sam; changes require an issue and approval.
