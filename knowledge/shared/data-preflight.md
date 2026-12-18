---
type: guidance
observed_at: null
environment: any read-only database or replica
code_revision: null
labels: [Hypothesis/open question]
revalidate_when: [database role or replication setup changes, the database server changes]
status: current
---

# Data Preflight: Capture Freshness Before Evidence

Run this once at the start of every investigation that queries a database, and put the result in the finding's "Observation time/window" and "Limitations" fields ([evidence guide](../evidence-guide.md)). Every query is also recorded automatically (SQL, time, row count, never rows) in the query log by the [query log hook](../../.claude/hooks/db_query_log.py): a private directory in solo mode, `knowledge/query-log/` in team mode. The snippets below are PostgreSQL; adapt them to your engine.

Record your own first run here as a dated note (a **Verified observation**) the first time you connect: database, user, read-only state, timeout, whether it is a physical or logical replica, and measured lag.

## 1. Session identity and safety
```sql
SELECT now() AS db_now_utc,
       current_database() AS database,
       current_user AS db_user,
       current_setting('transaction_read_only') AS read_only,
       current_setting('statement_timeout') AS statement_timeout,
       pg_is_in_recovery() AS is_physical_replica
```
Record the database name and user. A `read_only` value other than `on` is an access finding. Report it; don't work around it.

## 2. Replication freshness
Pick the query that matches your replication method:

```sql
-- a) Logical subscription status (may need privileges)
SELECT subname, received_lsn, latest_end_time, now() - latest_end_time AS lag
FROM pg_stat_subscription
```
```sql
-- b) Physical replica
SELECT now() - pg_last_xact_replay_timestamp() AS replay_lag
```
```sql
-- c) Proxy: newest write on a busy table (replace with a verified table/column)
SELECT max(created_at) AS newest_created_at, now() - max(created_at) AS proxy_lag
FROM <busy_table> WHERE created_at >= now() - interval '1 hour'
```

## Interpreting the result
- Lag known and small: negative findings ("no event exists") are supported for data older than the lag.
- Lag unknown (all queries fail or lack privileges): say so explicitly. A missing row is then **no matching evidence**, not proof that something never happened.
- The proxy (c) is an upper bound on freshness, not a measurement of replication. Quiet periods inflate it.
- Re-run the preflight if an investigation spans hours or crosses a deployment.
- Audit-log tables: inspect indexes and partitioning first, filter on an indexed entity column and a bounded time range, and check plans with EXPLAIN (without ANALYZE).
