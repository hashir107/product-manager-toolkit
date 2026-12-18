# Initiatives board

Work in flight: one page per issue or theme. Each page ties together the finding, prototype, refined issue, test and rollout check. Read the matching page before starting a request; update it (stage, decision, next step, `last_touched`) when you finish. Copy [templates/initiative.md](../../templates/initiative.md) to start a page.

Stages: discovery · design · refinement · build · review-app-test · rollout · monitoring · paused · done. The board column comes from each page's `board:` front-matter, and `python3 scripts/knowledge_status.py` flags Now/Next pages not touched for more than 14 days.

## Now
| Initiative | Stage | Last touched | Next step |
|---|---|---|---|
| _(none yet)_ | | | |

## Next
_(empty)_

## Watching (no page yet; promote when work starts)
| Item | Topic | State as last recorded |
|---|---|---|
| _(none yet)_ | | |

## Done
| Initiative | Closed | Note |
|---|---|---|
| _(example)_ [Weekly digest default](../../examples/acme-digest/initiative.md) | 2000-02-01 | Shipped; one-sentence outcome |

Move a page here by setting `board: done` and `stage: done`, and remove it from the brief's Now list. Keep each Now row's next step to one sentence.
