---
name: prototyping
description: Build clickable HTML prototypes of product features in your design system, grounded in an issue's acceptance criteria, click-tested, and published privately. Use to show stakeholders or devs how a proposed change would behave; never implements product code.
argument-hint: "<issue ID or case> [pages affected]"
when_to_use: "Triggers: prototype, mock up, clickable demo or walkthrough of a screen, flow or issue; show stakeholders or devs how a proposed change would work; restyle a prototype in the design system. Publishing and sharing only with approval. Not for implementing product code, changing operational data or drafting the issue itself (issue-refinement)."
---

# Prototyping

A prototype makes a proposed behaviour clickable so people can react to it before engineering starts. It is a demo, not evidence: it never proves current product behaviour and never replaces the issue.

## Context in / Context out
- **In:** the matching initiative page ([board](../../../knowledge/initiatives/README.md)), its topic pages and [decisions](../../../knowledge/decisions.md). Decisions already taken are fixed inputs, not options to re-offer.
- **Out:** add the prototype path or link to the initiative's Artifacts, set `stage: design`, and record the user's design choices as decisions through `knowledge-curation`.

## Boundaries
- Read-only on the product repository. Inspect views and components for fidelity; never edit, branch or commit there.
- No production queries just to shape data unless the user asks for that. Reuse figures already established in this workspace and say where they came from.
- Publish **privately** (an unlisted artifact, an internal preview URL or a local file). Sharing, sending files and any public link are separate decisions the user makes. No public link with real-shaped data: anonymise first (customer names, record numbers, amounts).
- Never write to the tracker, chat or email without explicit approval of the exact content and destination.

## 1. Ground it
1. Start from the issue's acceptance criteria and agreed decisions, usually drafted with `issue-refinement`. List each behaviour the prototype must show; every acceptance criterion should map to something clickable or to a stated gap.
2. Inspect the current UI for the affected pages in your product checkout: controllers, views and components. Record the commit (`git rev-parse HEAD`) and do not claim deployment equivalence. A read-only Explore subagent is a good fit for mapping pages, fields and button labels.
3. Mirror today's page structure, field names and labels, and mark only the changed parts with a "New" badge, so reviewers can see what differs.

## 2. Decide with the user first
Ask before building when not already settled:
- **Format:** clickable HTML (default), static wireframes, or real code (only in the product repo, outside this workspace, with explicit approval).
- **Data:** synthetic and labelled, or shaped like a real record. Real-shaped data keeps the prototype internal only.

## 3. Build
- One self-contained file at `prototypes/<issue>-<case>/index.html`, starting from [assets/starter.html](assets/starter.html). Keep raw operational data out of `knowledge/`.
- Style with your design tokens: [references/design-tokens.md](references/design-tokens.md) explains how to replace the neutral palette, and lists component classes and pitfalls.
- Include: a prototype banner (illustrative data, nothing saved or sent), a step indicator, "New" badges, a Scenarios panel with prepared states that cover each acceptance criterion (happy path, each blocking case, each edge case), a "behaviours seen" checklist with one item per criterion, a Reset button that clears state and the checklist, toasts for audit-log style feedback.
- Never use alert, confirm or prompt: embedded viewers suppress them. Build confirmation dialogs into the page.
- Keep logic honest: compute blocks and totals from state, so the demo behaves consistently when reviewers click off-script.

### Companions and decision changes
- If the feature has an API or file output, add a mock API draft ([references/mock-api-template.md](references/mock-api-template.md)) and a sample of the output next to the prototype. Synthetic values only.
- When a decision changes the behaviour (for example, one report per record instead of per group), re-cut the prototype, name the decision that superseded the earlier choice in the initiative's Artifacts, and update the companions and the issue's acceptance criteria to match.

## 4. Verify before publishing
1. Syntax-check every inline script with node (`new Function(...)`) after each edit.
2. Open the file in a browser. After editing, **re-navigate** to the file path; `location.reload()` can replay a stale snapshot.
3. Confirm Tailwind compiled: check computed styles of a box header, primary button and tag, and read console errors (`CssSyntaxError` means the component layer was dropped).
4. Run a scripted click-through of every scenario and acceptance criterion, including the blocked and allowed paths and Reset. Report what passed and what was not exercised.
5. A hidden browser pane reports `innerWidth` 0, so an overflow check there is a false alarm; say mobile width was not checked rather than claiming it.

## 5. Publish and share
- Publish privately with a short title. Republish the same file path to keep the URL.
- Sharing is the user's call. People without access to your preview host get the HTML file. Send it in chat only after the user approves the exact recipient and message, and read back what was sent.
- Remind the user that file copies do not update; re-send after changes.

## 6. Keep the issue in sync
When feedback changes a rule, update the prototype and propose the exact replacement acceptance criteria, tests and changelog wording for the issue. Do not edit the tracker without approval; if the issue was published already, say which lines no longer match.

## Output
Lead with the link and what changed. Then what was tested, what was not, data provenance and sharing status (private, who still needs access), and a short ordered replay of the steps performed.
