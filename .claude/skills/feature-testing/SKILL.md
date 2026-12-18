---
name: feature-testing
description: End-to-end acceptance testing of a product feature deployed on a review or staging environment, through its API and admin UI. Turns the dev's request and the branch spec into a scenario matrix, creates synthetic test data, runs one approved request per scenario, verifies outcomes in the UI, compares API vs UI paths, and reports findings for the dev and a release note for stakeholders.
argument-hint: "<chat thread or issue> <environment URL>"
when_to_use: "Triggers: a dev asks to test/QA a feature on a review or staging environment; 'can you test this feature', 'run all scenarios', 'check the UI is in sync with the API', 'give me a test report'. Not for production investigations (use an investigation skill)."
---

# Feature Testing

Structure for testing a feature a dev has deployed to a non-production environment. Content changes per feature; the phases, gates and verification habits below stay the same. Lessons from earlier runs go in [gotchas](references/gotchas.md); the report layout is in [report template](references/report-template.md).

## Context in / Context out
- **In:** the matching initiative page ([board](../../../knowledge/initiatives/README.md)) and its topic pages. Reuse known gotchas and earlier test notes before building the scenario matrix.
- **Out:** file the test as a dated note, update the topic page, and set the initiative to `stage: review-app-test` (or `rollout` when it passes), with defects as Open questions and the next step. All of this goes through `knowledge-curation`.

## Boundaries
- Non-production environment only. Confirm the exact origin before anything else. Production stays read-only (use it for templates and comparisons).
- Every write needs approval: data creation, each corrected resubmission, mutation requests, UI clicks that change state, using copied production records. One approval can cover a listed batch; anything outside the list needs a new one.
- One request per step, no automatic retries. A failed or uncertain step is inspected before anything is resent.
- Credentials only from the user in chat, stored as 0600 header files in the private run dir, deleted when testing ends. Never read client keys from the admin UI or the database. Flag tokens that were shared in plain text for rotation.
- Synthetic data only, clearly prefixed (e.g. `QA-<FEATURE>-…`); never copy real recipients or personal data.

## Phases

### 1. Understand the request
- Read the full thread or issue: scenarios the dev listed, regression asks, credentials offered.
- Find the branch and PRs, read the spec/design and the changed controllers or operations. Record the inspected commit.
- Map each entry point (API endpoint, UI action) to the shared operation and note which options each passes.

### 2. Check the environment
- Deployed revision (from a banner or version endpoint); compare with branch HEAD. Re-check before every test session; branches get rebased and redeployed mid-testing.
- Auth: probe with a non-existent ID (expect 403 without a token, 404/422 with) before any real call.
- Outbound isolation: feature flags, chat routing, partner webhooks, external submissions. Record what is verified vs accepted by the user.
- Environment configuration that changes behaviour, and which test accounts are usable.

### 3. Build the scenario matrix
One row per scenario: name, precondition data, request, expected response, expected state change. Sources, in order: the dev's list, the spec's scenarios, then edges (repeat request, concurrency, blocked/non-cancellable, last item, regression of existing paths). Mark which need a dev's help or copied production data.

### 4. Create test data
- Model payloads on real records of the same type (read-only, non-personal columns only): modes, locations, which fields are filled, value units.
- Preflight that every reference returns 404, show the exact payload summary, get approval, send once, journal it.
- Verify the data actually formed as intended before testing; if not, find the cause in code before re-uploading.
- Plan data so tests don't consume each other (separate records per destructive test; spare sets for later and dev-assisted cases).

### 5. Execute
- Before each scenario: snapshot every affected record (state, links, counters).
- Send exactly one request (API script or UI click). Concurrency tests: fire in parallel from one shell.
- After: snapshot again and compare. Never mark pass from the HTTP code alone.
- Log in-flight, response and verified result to `~/pm-private-runs/<date>/<feature>/journal.jsonl` (journals hold raw responses, so they stay outside the repo even in team mode).
- On an unexpected failure: confirm nothing changed, find the cause (code, config), then ask before retrying.

### 6. Compare entry points
For features reachable from API and UI: diff the options each passes to the shared operation, run the same scenario classes through both, and list behavioural differences (pre-existing vs introduced).

### 7. Report
- Scenario table with request, time (UTC), response, verified outcome; findings with evidence labels; open items for the dev; limitations; setup issues; housekeeping.
- Drafts on request: dev message with open items, release note for stakeholders. Never post without approval.
- Short ordered replay.

## Hand-offs
- Turning findings into issues: `issue-refinement`.
- Saving durable findings: `knowledge-curation`.
