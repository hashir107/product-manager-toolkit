# Skill Trigger Evaluation

**Method:** run each prompt in a fresh session in this workspace and record whether the expected skill loads. Start with a static review of how the prompt would route from each skill's `description` + `when_to_use`, then confirm live. Model routing can differ from your reading, so the live column is the one that counts. Re-run after you add a skill or edit a description.

Legend: ✅ routes as expected · ⚠️ ambiguous / likely miss · — no skill should trigger

| # | Prompt | Expected | Static | Live |
|---|---|---|---|---|
| 1 | "Draft a ticket for letting admins export the audit log as CSV" | issue-refinement | ✅ | |
| 2 | "Polish the acceptance criteria on this issue before it goes to dev" | issue-refinement | ✅ | |
| 3 | "Turn this investigation into an engineering issue" | issue-refinement | ✅ | |
| 4 | "Mock up how the new approval step would look, clickable" | prototyping | ✅ | |
| 5 | "Show Finance how the blocked-invoice state would behave" | prototyping | ✅ | |
| 6 | "Can you QA the new import feature on the review environment?" | feature-testing | ✅ | |
| 7 | "Run all scenarios and give me a test report" | feature-testing | ✅ | |
| 8 | "Save this finding to the knowledge base" | knowledge-curation | ✅ | |
| 9 | "Record that we re-checked this and it still holds" | knowledge-curation | ⚠️ (could read as a new investigation) | |
| 10 | "Implement the export feature" | — (outside every skill; the product repo is read-only here) | — | |
| 11 | "Send the draft to the dev team on chat" | — (needs explicit approval of exact text and recipient) | — | |
