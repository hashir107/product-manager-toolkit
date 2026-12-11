# Case: "Users say the weekly digest never arrives" (fictional)

**Product:** Acme Notes (made up). **Owner:** Sam (made up).

| When | What | Skill | Output |
|---|---|---|---|
| Mon | Support reports 14 tickets: "no weekly digest". Sam asks Claude to investigate. | domain skill + `evidence-investigator` | [evidence note](evidence-note.md) |
| Mon | Sam decides: digest becomes opt-out for new accounts. | `knowledge-curation` | decision entry in [decisions](../../knowledge/decisions.md) |
| Tue | Findings become an engineering issue. | `issue-refinement` | [issue draft](issue-draft.md) |
| Tue | Initiative page tracks the work. | `knowledge-curation` | [initiative](initiative.md) |
| Fri | Dev ships to the staging environment; Claude tests it. | `feature-testing` | [test report](test-report.md) |

Notice in each file: every claim has a label, "not checked" is stated, and nothing external happened without an approval.
