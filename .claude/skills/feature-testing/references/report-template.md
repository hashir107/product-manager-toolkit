# Test Report Template

```
# <Feature>: test summary
Feature: <one line> (issue …, PRs …), requested in <thread link>.
Tested by: …, <date>, <UTC window> (<local window>).

## Result
<one paragraph verdict: what passes, what is open>

## Environment
| Environment | Revision (banner) vs branch HEAD | Entry points tested | Isolation: verified / accepted by user |

## Test data
| Record | Type | Contents (synthetic refs) |

## Scenarios (Verified observation: each response checked against UI state)
| # | Scenario | Request (ID) | Time UTC | Response | Verified outcome |

## Entry-point comparison (if API + UI)
| Case | UI | API | Same? |

## Findings
1. <title>: evidence label, example refs, likely cause (Hypothesis), impact.

## Open items for <dev>
## Limitations (not tested, environment differences from production)
## Setup issues (what failed while creating data, all approved)
## Housekeeping (tokens deleted/rotated, journal location, data left on the review app)
## Replay
```
