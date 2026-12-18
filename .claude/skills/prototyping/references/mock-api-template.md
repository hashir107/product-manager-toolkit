# Mock API draft (companion to a prototype)

Use when the proposed feature has an API or file output. Put it next to the prototype as `prototypes/<issue>-<case>/mock-api.md`, with a sample of the output (document, export or email) if there is one. It lets developers react to the contract, not only the screens.

```
# Mock API draft: <feature>

**Status:** draft proposal for <issue>. Not implemented, not agreed with devs. Field names are proposals; every example uses synthetic values.

**Grounded in (read-only, <repo> checkout `<sha>`, <date>):** the existing conventions this draft follows: auth, required headers, error format and status codes, upload flow, ID resolution. Say whether any version gate applies.

## Flow
1. What the client already calls (unchanged).
2. Any uploads or prerequisites, in order.
3. The one new call, and what the platform does afterwards (storage, background jobs, where the output appears).

## New endpoint
`<METHOD> <path>`
Headers: as for existing calls.

### Request
(JSON with synthetic values; include an idempotency key if retries are possible)
### Response
(success body and the fields the UI needs)
### Errors
(status, body shape, and each validation case from the acceptance criteria)

## Open questions
(Product or engineering choices not yet made. Do not hide product decisions here: raise them as blockers on the issue.)
```

Keep the draft consistent with the acceptance criteria; when a decision changes it, update both and say which decision superseded which.
