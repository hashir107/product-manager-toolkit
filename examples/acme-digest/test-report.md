# Weekly digest default: test summary (fictional)

Feature: new accounts get the digest by default (issue draft: [issue-draft.md](issue-draft.md)). Tested 2000-01-14, 10:00–10:40 UTC, on the staging environment (synthetic data prefixed `QA-DIGEST-`).

## Result
Defaults and opt-out work for valid tokens. One defect: an expired unsubscribe token changes the account instead of being rejected.

## Environment
| Environment | Revision (banner) vs branch HEAD | Entry points tested | Isolation |
|---|---|---|---|
| staging | `abc1234` = HEAD | digest run, unsubscribe link | outbound email routed to a test inbox (verified) |

## Scenarios (each response checked against the admin UI)
| # | Scenario | Request | Time UTC | Response | Verified outcome |
|---|---|---|---|---|---|
| 1 | New account gets digest | digest run | 10:05 | 200 | Digest in test inbox. **Pass** |
| 2 | Pre-release account unchanged | digest run | 10:07 | 200 | Setting unchanged. **Pass** |
| 3 | Valid unsubscribe | GET link | 10:15 | 200 | `digest_enabled` false. **Pass** |
| 4 | Expired token | GET link | 10:20 | 200 | `digest_enabled` set to false. **Fail**: expected rejection and no change |

## Findings
1. Expired token accepted. **Verified observation** (scenario 4). Likely cause: expiry not checked (**Hypothesis**, code not read yet). Impact: stale links silently unsubscribe users.

## Limitations
Real email deliverability not tested. Load not tested.

## Replay
Read issue; checked revision; created 4 synthetic accounts (approved); ran scenarios 1–4 once each; verified each in the UI; wrote this report.
