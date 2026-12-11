# Fictional Style Examples

These fixtures use made-up products and assumed, agreed requirements. They are not descriptions of any real system. Real issues need their own evidence. The developer completion reminder and readiness statement belong outside each issue body.

# Require a seat count before finishing workspace setup on paid plans

## Context

In this example product, admins can finish workspace setup on a paid plan without entering a seat count. Billing then has no number to invoice against and has to contact the admin afterwards. The intended outcome is to collect the seat count at the end of setup, while leaving free plans unchanged. The fixture assumes the plan setting and the reproduction have been verified; a real ticket should link that evidence.

## Acceptance Criteria

### Completion validation
- [ ] Reject completing setup on a plan that requires a seat count when the count is missing, non-positive or fractional; show a validation message and leave setup incomplete.
- [ ] Update valid completion to persist the entered seat count together with the completed state; reopening setup must show that count.
- [ ] Preserve existing completion behaviour for plans that do not require a seat count.

### Failure and regression tests
- [ ] Preserve the admin's entered count when saving fails.
- [ ] Reject success feedback when the save fails.
- [ ] Test required-count validation with missing, zero, negative, fractional and valid whole-number inputs against the expected completion state.
- [ ] Test completion on a free plan to verify unchanged behaviour.
- [ ] Test a failed save to verify retained input and absence of success feedback.

## Press Release (Changelog)

Admins are now asked for a valid seat count before finishing setup on paid plans. This gives Billing the number it needs to invoice correctly, while leaving free plans unchanged.

## Out of Scope

- Backfilling seat counts for workspaces that already finished setup.
- Changing how seat counts are edited after setup.
- Plans that do not require a seat count.

---

Outside the issue body (do not paste into the tracker):
- **Readiness:** ready; no open product decisions in this fixture.
- **Developer reminder:** before closing, verify that the delivered behaviour satisfies the acceptance criteria and the changelog promise; update both if approved scope changes.

# Move an existing "Archive" action below the table without changing behaviour (short form)

## Context

The "Archive" button sits above the project table, away from the rows it affects, so users sometimes archive the wrong filter result. The intended outcome is to place the same action below the table. No code was inspected for this fixture, so technical detail is qualified.

## Acceptance Criteria
- [ ] Update the project list page to show the Archive action below the table instead of above it.
- [ ] Preserve current Archive behaviour, permissions and confirmation text.
- [ ] Test that archiving from the new position archives the same records as before for each existing filter.

## Press Release (Changelog)

The Archive action on the project list now sits below the table, next to the records it applies to. Behaviour is unchanged.

## Out of Scope

- Changing which records Archive applies to.
- Redesigning the project table.
