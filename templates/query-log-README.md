# Query log

Copy to `knowledge/query-log/README.md` in **team mode** (see [docs/adapting.md](../docs/adapting.md)): every SQL statement sent through the read-only database connection, as executed, kept in a **private** repo so each finding's SQL is shared and reviewable.

A project hook (`.claude/hooks/db_query_log.py`) appends one JSON line per query to `<local date>/queries.jsonl` when `PM_QUERY_LOG_DIR` points here. It stores the SQL, UTC and local time, row count, truncation flag, error state and the SQL's SHA-256. It never stores result rows, so results are runtime data: rerun the SQL to get them, and expect different numbers.

Cite a query as `knowledge/query-log/<date>/queries.jsonl` plus the session id or a `sql_sha256` prefix. Quote the SQL exactly as logged. If a query is not in the log, write "SQL not retained"; never reconstruct it.

## Finding a query
```bash
# everything one session ran
grep '"session_id": "<prefix>' knowledge/query-log/<date>/queries.jsonl | jq -r '.logged_at_utc + "  " + .sql'
# by hash prefix, across all days
grep -h '"sql_sha256": "<prefix>' knowledge/query-log/*/queries.jsonl | jq -r .sql
# which queries touched a table
grep -l 'FROM <table>' knowledge/query-log/*/queries.jsonl
```

## Rules
- Append-only. Never edit or delete a line; add a dated correction to the note that cites it.
- Review before committing: SQL can contain literal IDs, emails or tracking numbers. Keep the repo private and never put credentials into a query.
- Set `PM_ORG_EMAIL_DOMAIN` so the secret scan tolerates your own domain in this folder (other addresses are still flagged).
