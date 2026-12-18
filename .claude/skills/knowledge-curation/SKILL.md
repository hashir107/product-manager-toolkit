---
name: knowledge-curation
description: File a finished investigation, or a correction to an existing note, into the knowledge base. Covers the right domain, evidence labels per claim, metadata front-matter, index links and secret/link validation. Use when asked to save, record, curate or update findings in knowledge/. Not for running new investigations.
argument-hint: "<finding summary or source investigation> [domain]"
when_to_use: "Triggers: save this finding, add to the knowledge base, document the investigation, update or correct a knowledge note, record a revalidation. Never runs new queries or browsing while curating. Not for answering live operational questions."
---

# Knowledge Curation

Turn evidence that already exists into a durable, dated note. Curation never creates evidence. Do not run new production queries, browse or contact anyone while curating. If something is missing, record it as a limitation or open question.

## 1. Gather and classify
1. Identify the source investigation: what was asked, which entities, which environment, and which date and time window (local time with UTC).
2. Collect the evidence that was actually captured: query records from the query log (`~/pm-private-runs/<date>/queries.jsonl` in solo mode, `knowledge/query-log/<date>/queries.jsonl` in team mode; quote the SQL exactly as logged and cite the session id or `sql_sha256` prefix), code paths with commits, chat/tracker links, and document or transcript references. Never reconstruct SQL or results that were not captured. Write "SQL not retained" instead.
3. Label every claim, not just the note, with exactly one of **Verified observation**, **Verified implementation**, **Approved requirement**, **Hypothesis/open question** ([evidence guide](../../../knowledge/evidence-guide.md)). "Historical" is a date qualifier, not a label. Requirements are not shipped behaviour.
4. When findings come from an earlier curated note or chat, say that the prior investigation reported the verification. Do not claim a new independent check.

## 2. Place the note
- Domains are the folders under `knowledge/` (see the [index](../../../knowledge/index.md)). Cross-domain guidance goes in `shared`. Ask when the domain is ambiguous.
- New investigation: `knowledge/<domain>/<subject>-<YYYY-MM-DD>.md`. It feeds a topic page `knowledge/<domain>/<topic-slug>.md` (`type: topic`): reuse an existing one, or create one when the subject is new (structure in the evidence guide, "Knowledge Structure"; templates in [templates/](../../../templates/evidence-note.md)).
- Correction of an existing note: append a dated "Superseded/Corrected" section. Never silently rewrite history (evidence guide, review rule 7).

## 3. Write
Start from [templates/evidence-note.md](../../../templates/evidence-note.md). `scripts/validate_workspace.py` checks the front-matter: `type`, `observed_at`, `environment`, `code_revision`, `labels`, `revalidate_when`, plus `topics`, `status` (and `superseded_by` when superseded) for evidence notes.

Then follow the evidence note template in the evidence guide: question and impact, labelled conclusions, environment and population, time window, sources, findings, confidence, limitations, revalidation triggers, and next action with its approval boundary. Mark internal business information. Keep source IDs and safe links. Never include credentials, signatures, signed URLs, cookies, raw transcripts or unnecessary personal data. Raw artifacts stay in the private run directory.

## 4. Link
- Update the topic page: change "How it works now" only with claims from dated notes (keep label, source and date), and add the note under "Evidence". If the new note supersedes an older one, set the older note's `status: superseded` and `superseded_by:` and say so in its dated "Superseded/Corrected" section.
- Add the note to its domain `README.md` (dated evidence; topics row if the topic is new or its summary changed), and a line to `knowledge/CHANGELOG.md`.

### Context update (every finished task, also when no dated note is filed)
Follow the write path of the context layer ([evidence guide](../../../knowledge/evidence-guide.md), "Context Layer"):
1. **Initiative:** update the matching `knowledge/initiatives/<slug>.md`: `stage`, `last_touched`, Status, Decision log, Artifacts (new note, prototype, test plan, draft, tracker link), Open questions and Next step. Also update its row on `knowledge/initiatives/README.md`. If the work belongs to no page, add a Watching row, or create a page (`type: initiative`) once there is real work in flight.
2. **Decisions:** when the owner or a stakeholder decided something, append `### D-<date> <name>` to `knowledge/decisions.md` (decision · who/source · applies to), newest first. Link to it from the topic page and the initiative. Never edit an old entry's meaning; add a new one that replaces it.
3. **Brief:** update `knowledge/context/brief.md` only when an initiative entered or left Now, or when a new topic needs a routing row. Keep it under 80 lines, with pointers only, and update its "Last curated" date. When an initiative closes, move it to the board's Done table and add it to the brief's "Closed or parked" line.
4. **Maps:** update `knowledge/context/{glossary,entities,stakeholders,ways-of-working}.md` only for stable facts (a new term, table, ID pattern, role or working rule), with label and source.
5. Shared business facts never go into auto-memory; memory is for personal working preferences only.

## 5. Validate and report
Run from the workspace root:
```bash
python3 scripts/validate_workspace.py --only meta,links,secrets,rules
python3 scripts/knowledge_status.py
```
Fix every failure. Never add an allowlist entry just to make a real finding pass. Report the note path, the labels used, the limitations and any staleness flags. End with a short ordered replay. Committing to git is a separate step and needs the user's approval.
