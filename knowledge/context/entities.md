---
type: map
observed_at: null
environment: n/a (identifier patterns)
code_revision: null
labels: []
revalidate_when: [an identifier format changes, a new entity type is introduced]
status: current
---
# Entities and ID patterns

| Entity | ID pattern | Where it appears | Notes |
|---|---|---|---|
| _(example)_ Order | `ORD-########` | admin portal, API, data warehouse `orders.ref` | Created at checkout, not at payment |
| _(example)_ Tracker issue | `ABC-###` | issue tracker | |

Add the tables and states that investigations touch most, with a label and source for each non-obvious fact.
