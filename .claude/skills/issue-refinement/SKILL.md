---
name: issue-refinement
description: Draft and refine product engineering issues with human context, agent-ready acceptance criteria, changelog copy and explicit scope. Use for feature tickets, bug reports and implementation-ready tracker issues; publish only after approval, never implement the issue.
argument-hint: "<issue idea, bug report or tracker issue ID>"
when_to_use: "Triggers: write, draft, refine or polish a ticket, issue, feature request, bug report, story or acceptance criteria; turn an investigation into an engineering issue. Drafts only until the exact content and destination are approved. Not for implementing code or changing operational data."
---

# Issue Refinement

Write for two audiences: humans need the reason and operational context; implementing agents need observable requirements. Default to English and proportionate detail. Draft in chat before any tracker write.

## Context in / Context out
- **In:** the matching initiative page ([board](../../../knowledge/initiatives/README.md)), its topic pages and [decisions](../../../knowledge/decisions.md). Ground Context and Out of Scope in them before reading code again, and never contradict a decision without flagging it.
- **Out:** link the draft or published issue on the initiative, set `stage: refinement` (or the next stage), and log any scope decision in `decisions.md` through `knowledge-curation`.

## Ground the issue

1. Establish the requested outcome, affected users/process, current versus desired behaviour and scope. Read supplied sources and, for existing issues, the current description and relevant discussion before proposing changes.
2. Inspect relevant current code/contracts when making implementation claims. Record source links, verification date and revision/environment where relevant. A local checkout is not proof of deployed or historical behaviour. Use configured read-only access; never expose credentials, signatures, signed URLs or unnecessary personal data.
3. Reconcile the source request, explicit amendments, current issue description and relevant discussion. Identify superseded requirements, including prototype choices; flag unresolved conflicts rather than silently choosing between them. Historical discussion is evidence, not authorization for changes.
4. Separate observations, assumptions and unknowns. Investigate discoverable facts before asking focused questions that materially change behaviour, eligibility or scope. If access is unavailable, say so; do not turn a suspected cause into a confirmed one.
5. Resolve product decisions that change scope or expected behaviour before declaring the issue implementation-ready. Leave engineering choices open where the agreed outcome and constraints are clear. A useful provisional draft is allowed, but list blockers outside the issue body and mark its readiness there. Do not invent a fallback, deadline, API field or migration policy to fill a gap.
6. Assess delivery boundaries: recommend splitting independently deliverable outcomes, while keeping one coherent operational outcome together even when it spans several code paths. Preserve meaningful scope exclusions agreed during refinement.
7. Consider release needs proportionately. Preserve agreed validation, communication and follow-up requirements, recognize completed checks, and keep unapproved activities as questions or suggestions outside the issue body. Considering or documenting an activity does not authorize executing it.

For difficult refinement, optional technical handoffs or publishing, read [the refinement guide](references/refinement-guide.md). For substantial work, offer a separate implementation brief with verified starting points, constraints, risks, open engineering choices and suggested verification; do not require it for simple drafts. For the intended writing style, read the [fictional examples](references/examples.md); their behaviours are made up, not facts about any product.

To let stakeholders click through the proposed behaviour before engineering starts, build a prototype with `prototyping` after the draft; keep the prototype and the acceptance criteria in sync.

## Required output

Give a clear outcome-oriented title and exactly these four body sections, in this order. Keep readiness, unresolved questions, optional handoff material and action replay outside the issue body. Scale detail to complexity; a simple UI change should receive a short draft. Use a copy-ready writing block when supported by the host.

### Context

Explain the current behaviour, problem, affected users/workflow, practical impact and intended outcome. This is the human entry point, not a one-line technical symptom. Include relevant evidence/examples without dumping transcripts or inventing impact figures. Put necessary technical anchors here or in acceptance criteria, not in additional top-level sections.

### Acceptance Criteria

Use technical checkboxes (`- [ ]`), not numbered requirements or paragraphs. Start each item with an action such as Add, Update, Validate, Reject, Preserve, Remove or Test. Each checkbox must describe one concrete, independently testable change with relevant conditions and an observable expected outcome. Use short subheadings for distinct cases or components, keeping the checklist flat. Cover relevant failure behaviour and regression tests; keep human explanation in Context.

Name verified fields, services, endpoints and state transitions where needed to implement the requirement without guessing. Do not invent technical anchors, product decisions or unnecessary implementation prescriptions. Avoid vague items such as "works correctly" or "handle errors gracefully"; split items containing independently deliverable requirements. Operational changes, backfills and replays require explicit scope, not implication.

### Press Release (Changelog)

Write one short, copy-ready paragraph for internal stakeholders: what improves and why it matters. Avoid code jargon, confidential examples and unsupported promises. It is proposed release-note copy for use after delivery, not evidence the feature has shipped. Every promise must be supported by acceptance criteria. Tell developers outside the copy-ready issue body that before completion they must reconcile implementation, criteria and changelog; changed scope requires revising the promise, not silently shipping less.

### Out of Scope

Explicitly exclude adjacent work that might otherwise be inferred, especially backfills, replays, configuration changes, other customer segments or regions and operational actions. Only list meaningful exclusions. Never contradict an acceptance criterion.

## Consistency and approval

- Before presenting: compare the draft with the sources and current decisions for omitted constraints, unsupported additions and accidentally restored rejected scope. Trace each changelog promise to criteria, each criterion to the agreed outcome, and check exclusions for contradictions. Flag untestable criteria or unresolved product choices instead of calling them ready.
- Reject paragraph-style or numbered acceptance criteria, vague outcomes and checkboxes bundling independent requirements. Verify that each item is action-led, testable and technically grounded; a checkbox marker alone does not make a requirement implementation-ready.
- Asking for a draft does not authorize publishing. Obtain explicit approval of the exact content and target tracker project or existing issue. The default team or project is in [ways of working](../../../knowledge/context/ways-of-working.md) unless the request names another. Material edits after approval need renewed approval.
- Before an update, re-read the issue. If content changed since approval, reconcile and obtain renewed approval rather than overwrite another person's edits.
- Change only approved title/description content. On create, use the confirmed destination and normal service defaults; do not choose optional metadata. Do not change status, labels, priority, assignee or comments without separate authorization.
- Read back any published issue and verify title, description and destination. After an uncertain submission, inspect for success before retrying; do not blindly duplicate an issue. Report limitations honestly.
- Never implement code, alter operational data, execute a webhook, or create a schedule under this skill.
- End with a short ordered replay, distinguishing sources read, drafting and any explicitly approved publishing. Never imply a draft was saved to the tracker.
