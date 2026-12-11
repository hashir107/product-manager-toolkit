# Methodology

The kit encodes one idea: **a product manager's claims should be traceable to evidence, and anything that changes the outside world needs a human yes.** Everything else (folders, skills, scripts) exists to make that cheap.

## 1. Four evidence labels, per claim
Every claim carries exactly one label.

| Label | Means | Does not mean |
|---|---|---|
| Verified observation | Seen in data or an artifact at a stated time | It is still true today |
| Verified implementation | Traced in source code at a stated commit | It is deployed, or that it ran |
| Approved requirement | A stakeholder agreed this is the intended outcome | It has shipped |
| Hypothesis/open question | A plausible explanation or unresolved choice | A confirmed root cause |

"Historical" is a date qualifier, not a fifth label. Details and the evidence-note template: [evidence guide](../knowledge/evidence-guide.md).

## 2. A layered knowledge base
Work starts from the thinnest layer and goes deeper only when needed.

1. **Brief** (always loaded, pointers only): active initiatives, routing table, ID patterns.
2. **Maps**: glossary, entities, stakeholders. Stable facts only.
3. **Work**: one page per initiative, plus an append-only decisions log.
4. **Evidence**: topic pages ("how it works now") built from dated notes ("what we found, when and how").

Read path: brief → routing row or ID → initiative → topic → dated note → database or code only to revalidate. Write path (the `knowledge-curation` skill): dated note → topic → initiative → decisions → brief. Dated notes are never rewritten; corrections are appended.

## 3. Read-only by default, approval for everything outside
Investigation uses read-only access with a hook that denies writes and unbounded audit-log scans, and logs every query (SQL, time, row count, never rows). Messages, tracker writes, uploads, replays, schedules and database writes each need explicit approval of the exact content, environment and destination. A previous approval does not carry over, and an uncertain submission is inspected before it is retried.

## 4. The product loop
Investigate → draft an issue → prototype → test the shipped feature against the same acceptance criteria. Each step is a skill; the initiative page ties them together and records the stage (`discovery → design → refinement → build → review-app-test → rollout → monitoring → done`).

| Step | Skill | Output |
|---|---|---|
| Investigate | your domain skills (see [adapting](adapting.md)) + `evidence-investigator` | dated note with labelled claims, or "not enough evidence yet" |
| Write | `issue-refinement` | four-section issue: Context, Acceptance Criteria, Press Release (Changelog), Out of Scope |
| Design | `prototyping` | private clickable HTML prototype |
| Test | `feature-testing` | scenario matrix, verified outcomes, dev report |
| Remember | `knowledge-curation` | filed note, updated initiative, decision |

## 5. Habits worth copying
- Distinguish when an event occurred, was recorded, was sent and was acknowledged ([timestamps](../knowledge/shared/timestamps.md)).
- State the replica lag before saying "nothing happened" ([data preflight](../knowledge/shared/data-preflight.md)).
- Record what you could not check. "No matching evidence" is not "never happened".
- End every task with a short ordered replay of what was run, so a reader can follow or repeat it.
- Business facts and decisions live in the repo; assistant memory is for personal working preferences only.
