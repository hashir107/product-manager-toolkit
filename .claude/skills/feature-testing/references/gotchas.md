# Test Environment Gotchas (general)

Lessons that tend to repeat on review and staging environments. Add your own, dated, with the feature that surfaced them, and re-verify against current code before relying on them.

## Environment
- Review environments often hold a sampled or anonymised copy of production. Many production references will 404 there; check presence before planning around copied records.
- Anonymisation can null encryption keys or secrets, so anything that decrypts a stored value may fail until a dev configures it.
- Client/API keys and internal integration tokens are usually per environment. Ask the user or the dev for one; do not look for it in the database or admin UI.
- Feature flags are often copied from production but can differ (percentages, allow-lists), which changes routing versus production.
- Outbound integrations (chat, email, partner webhooks) may be rerouted to a test channel. Verify, don't assume.

## Data creation
- Check the upload format rules first: file naming, delimiters, units (cents vs units, grams vs kilograms), date formats, minimum file sizes.
- Naively split CSVs break on commas or quotes in values; keep test values plain.
- Validation states (e.g. "valid") often still need a manual confirm step; native browser confirm dialogs cannot be clicked by automation, so ask the user to do it.
- Cached API reads can lag behind the admin UI; use the UI as the source of truth for state.

## Reading the UI as evidence
- Record how to get an internal ID (for example from a link or an audit-log URL) so tests can be tied to records.
- List pages with filters by reference are faster than navigating one record at a time.
- Action buttons often render only when preconditions pass; a missing button is itself a result.
- Some tools filter strings that look like query strings or cookies; format snapshots with `:` instead of `=`.

## Verification habits that catch real issues
- Compare entry points option by option; the UI often calls the shared operation with defaults.
- Re-run the diff between the tested and deployed revision before every session.
- Check side records too (source records of removed items, counters, lazily loaded panels), not only the main record.
