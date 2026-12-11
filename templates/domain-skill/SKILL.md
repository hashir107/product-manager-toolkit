---
name: my-domain-investigation
description: Investigate <a recurring kind of problem> in <your product>, read-only, and return labelled findings. Replace this with one sentence on what it does and one on what it never does.
argument-hint: "<entity ID or symptom>"
when_to_use: "Triggers: <phrases a user would actually say>. Not for <adjacent tasks that belong to another skill>."
---

# <Skill name>

Copy this folder to `.claude/skills/<your-skill-name>/`, rename `name:` to match the folder, and fill every section. Delete this paragraph.

## Context in / Context out
- **In:** the routing row in the [brief](../../../knowledge/context/brief.md), the matching initiative and topic pages. Do not re-collect what a current topic page says.
- **Out:** file the result through `knowledge-curation` (dated note, topic page, initiative, decisions, brief).

## Boundaries
- Read-only. Name the exact tools allowed and the approval needed for anything else.
- State what the skill must never do (send, replay, edit, schedule).

## Procedure
1. Identify the entity and the question; record environment and time window.
2. Revalidate state with the narrowest possible read (entity IDs, bounded dates).
3. Trace the path end to end; keep occurred / created / transmitted / acknowledged times separate.
4. Label each claim; list what you could not check.

## Output
Lead with the answer and impact, then a table: claim | label | evidence | limitation. End with the next safe action, its approval boundary and a short ordered replay.

## References
Put long lookups (field maps, edge cases, payload examples) in `references/` and link them here, so the skill body stays short.
