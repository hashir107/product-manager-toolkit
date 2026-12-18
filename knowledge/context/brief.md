# Context brief (loaded every session)

This page holds pointers only, never evidence. Read the linked page before answering, and revalidate any operational state before acting on it. Last curated YYYY-MM-DD. Update it (and the date) when an initiative starts or finishes, or when a new topic needs a routing row. Keep it under 80 lines and without front-matter.

**{{ORG}}:** one or two sentences on what the business does, who the customers are and what the product team is responsible for. Maps: [glossary](glossary.md) · [entities & ID patterns](entities.md) · [stakeholders](stakeholders.md) · [ways of working](ways-of-working.md) · [decisions](../decisions.md) · [initiatives board](../initiatives/README.md) · [knowledge index](../index.md).

## Now (active initiatives)
_(none yet. One line per initiative: name linked to its page, then stage and the single most important next step.)_

Closed or parked (one line, with the date): initiatives that left Now, linked to their page, so readers do not wonder where they went.

## Routing: request signal → read first
| Signal | Read first | Skill |
|---|---|---|
| ticket / issue draft | matching initiative + topic | issue-refinement |
| prototype, mock-up | matching initiative + topic | prototyping |
| test a feature on staging / a review environment | matching initiative + topic | feature-testing |
| save this finding | — | knowledge-curation |

Add one row per recurring request type, for example: signal "refund failed", read first the payouts topic page, skill `payout-investigation`.

**IDs:** list your identifier patterns here (order, ticket, account, invoice) and link the full table in [entities](entities.md).

## Read path and write path
1. **Read:** brief → routing row or ID → initiative page → topic page → dated note only for detail → DB/code only to revalidate or fill a gap (data preflight first).
2. **Write** (via `knowledge-curation`): dated note → topic page → initiative (stage, decision, next step, `last_touched`) → [decisions](../decisions.md) → this brief, if Now or the routing changed.
