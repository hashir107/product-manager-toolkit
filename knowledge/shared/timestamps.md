---
type: guidance
observed_at: null
environment: derived from investigation practice; no specific system
code_revision: null
labels: [Hypothesis/open question]
revalidate_when: [your event model or timestamp semantics change]
status: current
---

# Timestamp Evidence

Investigation guidance, not a universal schema guarantee. Replace the examples with your own event model once you have verified it.

## Timestamp ladder
| Evidence | What to establish | What not to infer |
|---|---|---|
| Source `occurred_at` | The business event and which system supplied its time | When it was sent anywhere |
| `created_at` | When the record was created | When the operational event happened |
| Processing / publication state | Pipeline progress and what each state means | Recipient acceptance or human receipt |
| Attempt / transmission time | When this request was actually attempted, including retries | Success from an HTTP status alone |
| Response / acknowledgement | The recipient's application-level result for that attempt | Any downstream business action beyond the acknowledgement |
| Audit occurrence | When a person or job changed a field | That the entered value's time is the action time |

## Rules
- Display times in your local timezone with the date and offset, and include UTC when comparing systems.
- Preserve source precision; do not manufacture ordering from rounded timestamps.
- Different business milestones (ordered, paid, shipped, delivered, refunded) are distinct events even when a UI shows one "status".
- A missing transcript or audit leaves uncertainty, not proof of non-transmission.
- Inspect both timelines before attributing fault: an event stamped before another is not necessarily a sequencing defect.
