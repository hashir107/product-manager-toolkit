# Send the weekly digest to new accounts by default (fictional draft)

## Context

New accounts created after the signup redesign have the weekly digest switched off, so they never receive it. In one week, 14 support tickets came from such accounts ([evidence note](evidence-note.md)). The intended outcome is that new accounts receive the digest unless they opt out, as decided in D-2000-01-01. Existing accounts keep their current setting.

## Acceptance Criteria

### Defaults
- [ ] Update account creation to set `digest_enabled = true` for accounts created from the release date onward.
- [ ] Preserve the existing `digest_enabled` value for all accounts created before the release.

### Opt-out
- [ ] Add an unsubscribe link to the digest email that sets `digest_enabled = false` for that account and shows a confirmation page.
- [ ] Reject an unsubscribe link with an invalid or expired token with a clear message and no change to the account.

### Tests
- [ ] Test that a new account receives the digest in the next run.
- [ ] Test that an account that opted out does not receive it.

## Press Release (Changelog)

New accounts now get the weekly digest automatically and can unsubscribe with one click from any digest email. Existing accounts are unchanged.

## Out of Scope

- Re-enabling the digest for existing opted-out accounts.
- Changing the digest content or schedule.

---
Outside the issue body: **readiness:** ready (default and scope decided by Sam). **Not published:** draft only; nothing was written to the tracker.
