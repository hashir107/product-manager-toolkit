---
type: decision-log
observed_at: null
environment: decisions only; no new evidence
code_revision: null
labels: [Approved requirement]
revalidate_when: [a decision is reversed or narrowed, the linked issue changes scope]
status: current
---
# Decisions log

Product and business decisions that later work should not reopen without asking the owner. Append only: newest first. When a decision changes, add a new entry that names the one it replaces and mark the old one *Replaced by D-…*. Every entry is an **Approved requirement**, which is intended behaviour, not proof that it shipped. Topic pages and initiatives link here instead of restating the decision.

Entry format: `### D-<date> <short name>` · decision · who/source · scope · applies to. A blank template is in [templates/decision-entry.md](../templates/decision-entry.md).

### D-2000-01-01 Example: weekly digest is opt-out (fictional)
- **Decision:** new accounts receive the weekly digest by default; users can opt out in settings.
- **Who/source:** example only; replace with the decider and the message, meeting or ticket where it was decided.
- **Applies to:** [example initiative](../examples/acme-digest/README.md).
