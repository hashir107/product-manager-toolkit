# Evidence Guide

Use these labels per claim, not just per document. Mark notes that contain internal business information as such.

| Label | Meaning | Does not establish |
|---|---|---|
| Verified observation | Observed data or artifact at a specified time and scope | Current state, causality or universal behavior |
| Verified implementation | Behavior traced in identified source code | Deployment, historical execution or a successful external action |
| Approved requirement | A stakeholder-approved intended outcome | Shipped functionality |
| Hypothesis/open question | A plausible explanation or unresolved decision | A confirmed root cause |

Historical is a date/scope qualifier, not a fifth evidence label. When curating chat evidence, state that the prior investigation reported verification; do not claim a new independent check. Confidence must reflect evidence availability, not just specificity of an ID.

## Evidence Note Template
- Question and user/business impact:
- Evidence label for each conclusion:
- Environment, population and entity identifiers:
- Observation time/window; original verification date; curation date:
- Sources: artifact/path, query, code revision, event/audit IDs and source links:
- Finding and supporting evidence:
- Confidence and basis:
- Limitations, missing evidence and alternative explanations:
- Revalidation triggers: deployment, configuration change, correction, elapsed time or changed population:
- Next action, required capability and approval boundary:

## Review Rules
1. Separate snapshot data, code behavior, approved changes and hypotheses.
2. State whether code is deployed; if unknown, say so. Do not use today's source as proof of an old execution.
3. Define population, unit, time basis, timezone, exclusions, currency and denominator before reporting counts or percentages.
4. Keep original artifacts unchanged. Retain source IDs and safe links, not credentials, signatures, signed download URLs or unnecessary personal information.
5. Distinguish no matching evidence from evidence that something never happened. Replica lag, deleted attachments and missing audits limit conclusions.
6. Check execution capability before proposing an executable recovery. Inspect uncertain submissions before retrying; documentation is not execution authorization.
7. Reverify current operational state before advising an action. Record contradictions and superseded findings rather than silently replacing history.

## Knowledge Structure
- **Topic page** (`<domain>/<topic-slug>.md`, `type: topic`): how a subject works now, summarised from dated notes. Read it first. Every claim keeps its label, source note and date. Update it whenever a new dated note changes the picture; it never holds evidence that is not in a dated note.
- **Dated note** (`<domain>/<subject>-<YYYY-MM-DD>.md`, `type: evidence-note`): what was found, when and how. The body is never rewritten; corrections go in a dated "Superseded/Corrected" section.
- **Front-matter** adds `topics: [<slug>]` (the topic pages a note feeds), `status: current | superseded` (+ `superseded_by: <file>`) and optional `last_verified_at` for a later re-check. `observed_at` is always a plain `YYYY-MM-DD` date.
- **Elsewhere:** cross-domain guidance in [shared/](shared/README.md), saved SQL in `artifacts/`, terms in the [glossary](context/glossary.md), additions in the [changelog](CHANGELOG.md). Investigation procedures belong in `.claude/skills/`, which should link to topic pages instead of restating their facts.
- `python3 scripts/validate_workspace.py --only meta` enforces types, statuses, topic links and `superseded_by`, and the initiative fields below.

## Context Layer
Above the evidence layer sit three thinner layers, so that a new request starts from what is already known:
- **Brief** ([context/brief.md](context/brief.md), no front-matter, ≤ 80 lines): imported by CLAUDE.md every session. It holds the active initiatives, the routing table and the ID patterns, as pointers only.
- **Maps** (`context/*.md`, `type: map`): glossary, entities, stakeholders and entities. Stable facts only, each with its label and source; volatile facts stay in topic pages.
- **Initiatives** (`initiatives/<slug>.md`, `type: initiative`): one per tracker issue or theme. Front-matter adds `stage` (discovery | design | refinement | build | review-app-test | rollout | monitoring | paused | done), `board` (now | next | watching | done), `last_touched` (date), `tracker: [...]` and `topic_pages: [relative paths]`. Board: [initiatives/README.md](initiatives/README.md).
- **Decisions** ([decisions.md](decisions.md), `type: decision-log`): append-only `### D-<date> <name>` entries. Topic pages and initiatives link to an entry instead of restating it. A decision is an Approved requirement, not shipped behaviour.
- **Read path:** brief → routing/ID → initiative → topic → dated note → DB/code only to revalidate. **Write path:** dated note → topic → initiative → decisions → brief (see the `knowledge-curation` skill).

