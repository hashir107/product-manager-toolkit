#!/usr/bin/env python3
"""PreToolUse guard for database query tools (example-db, example-audit-db, ...).

Second fence only: the database role and the MCP server's own read-only mode are
the primary boundary. This heuristic denies anything that is not a single
SELECT / WITH / EXPLAIN (without ANALYZE) / SHOW / VALUES / TABLE statement, or
that contains write, DDL, locking or session-changing keywords. It is not a SQL
parser; a false positive (a harmless query blocked) is preferred over a miss.

Input: Claude Code hook JSON on stdin ({"tool_name": ..., "tool_input": {"sql": ...}}).
The SQL is read from tool_input["sql"], falling back to tool_input["query"]; if neither is a
string the call is denied (fail closed), so an unknown tool schema cannot slip through.
Output: exit 0 with no output (no opinion) or a JSON deny decision.
"""
import json
import os
import re
import sys

ALLOWED_FIRST = {"SELECT", "WITH", "EXPLAIN", "SHOW", "VALUES", "TABLE"}
FORBIDDEN_WORDS = {
    "INSERT", "UPDATE", "DELETE", "MERGE", "UPSERT", "DROP", "ALTER", "CREATE",
    "TRUNCATE", "GRANT", "REVOKE", "COPY", "CALL", "DO", "VACUUM", "ANALYZE",
    "REINDEX", "CLUSTER", "LOCK", "REFRESH", "COMMENT", "SET", "RESET", "INTO",
    "DISCARD", "PREPARE", "EXECUTE", "DEALLOCATE", "LISTEN", "NOTIFY", "UNLISTEN",
    "BEGIN", "COMMIT", "ROLLBACK", "SAVEPOINT", "IMPORT", "SECURITY", "OWNER",
}
FORBIDDEN_FUNCS = {
    "nextval", "setval", "pg_terminate_backend", "pg_cancel_backend",
    "pg_reload_conf", "pg_rotate_logfile", "pg_switch_wal", "set_config",
    "dblink", "dblink_exec", "lo_import", "lo_export", "lo_unlink",
    "pg_advisory_lock", "pg_advisory_xact_lock", "pg_read_file",
    "pg_read_binary_file", "pg_ls_dir", "pg_file_write",
}
LOCKING = re.compile(r"\bFOR\s+(NO\s+KEY\s+)?(UPDATE|SHARE|KEY\s+SHARE)\b", re.I)

# Audit-log rule (CLAUDE.md): never an unbounded audit-log scan. Non-EXPLAIN
# queries on audit tables need an entity filter AND a lower time bound. Column names
# are a configurable heuristic; verify them against the live schema/indexes and set
# PM_AUDIT_TABLES / PM_AUDIT_ENTITY_COLUMNS / PM_AUDIT_TIME_COLUMNS (comma lists) if they differ.
def _env_list(name, default):
    raw = os.environ.get(name)
    return [x.strip().lower() for x in raw.split(",") if x.strip()] if raw else default

AUDIT_TABLES = _env_list("PM_AUDIT_TABLES", ["audit_logs"])
AUDIT_ENTITY_COLUMNS = _env_list("PM_AUDIT_ENTITY_COLUMNS",
                                 ["auditable_id", "associated_id", "item_id", "entity_id", "record_id"])
AUDIT_TIME_COLUMNS = _env_list("PM_AUDIT_TIME_COLUMNS", ["created_at", "occurred_at", "updated_at"])


def strip_sql(sql: str, keep_identifiers: bool = False) -> str:
    """Remove comments and literal contents so keywords inside them are ignored.

    Quoted identifiers are replaced by a neutral token, or (keep_identifiers=True)
    by their lower-cased name so table/column detection cannot be bypassed by quoting.
    """
    out, i, n = [], 0, len(sql)
    while i < n:
        c = sql[i]
        if sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j < 0 else j
        elif sql.startswith("/*", i):
            j = sql.find("*/", i + 2)
            if j < 0:
                raise ValueError("unterminated block comment")
            i = j + 2
            out.append(" ")
        elif c == "'":
            j = i + 1
            while True:
                j = sql.find("'", j)
                if j < 0:
                    raise ValueError("unterminated string literal")
                if sql.startswith("''", j):
                    j += 2
                    continue
                break
            out.append(" '' ")
            i = j + 1
        elif c == '"':
            j = sql.find('"', i + 1)
            if j < 0:
                raise ValueError("unterminated quoted identifier")
            out.append(" " + sql[i + 1:j].lower() + " " if keep_identifiers else ' "id" ')
            i = j + 1
        elif c == "$":
            m = re.match(r"\$[A-Za-z_]*\$", sql[i:])
            if m:
                tag = m.group(0)
                j = sql.find(tag, i + len(tag))
                if j < 0:
                    raise ValueError("unterminated dollar-quoted string")
                out.append(" '' ")
                i = j + len(tag)
            else:
                out.append(c)
                i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def verdict(sql: str):
    """Return None when allowed, else a denial reason."""
    if not isinstance(sql, str) or not sql.strip():
        return "Empty or missing SQL."
    try:
        cleaned = strip_sql(sql)
    except ValueError as exc:
        return f"Could not safely parse SQL ({exc})."
    statements = [s for s in cleaned.split(";") if s.strip()]
    if len(statements) != 1:
        return "Exactly one statement per query is allowed."
    stmt = statements[0]
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", stmt)
    if not words:
        return "No SQL keyword found."
    first = words[0].upper()
    if first not in ALLOWED_FIRST:
        return f"Statement type {first} is not read-only (allowed: {', '.join(sorted(ALLOWED_FIRST))})."
    upper = {w.upper() for w in words}
    hit = sorted(upper & FORBIDDEN_WORDS)
    if hit:
        return f"Write/DDL/session keyword(s) not allowed: {', '.join(hit)} (EXPLAIN ANALYZE executes the statement)."
    if LOCKING.search(stmt):
        return "Row-locking clauses (FOR UPDATE/SHARE) are not allowed."
    funcs = {w.lower() for w in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(", stmt)}
    bad = sorted(funcs & FORBIDDEN_FUNCS)
    if bad:
        return f"Side-effecting function(s) not allowed: {', '.join(bad)}."
    return audit_verdict(strip_sql(sql, keep_identifiers=True), first)


def audit_verdict(stmt: str, first: str):
    """Enforce bounded, entity-filtered reads on audit-log tables (EXPLAIN is always allowed)."""
    low = stmt.lower()
    tables = [t for t in AUDIT_TABLES if re.search(r"(?<![a-z0-9_])" + re.escape(t) + r"(?![a-z0-9_])", low)]
    if not tables or first == "EXPLAIN":
        return None
    hint = (" Inspect indexes/partitioning first, run EXPLAIN (without ANALYZE), then filter on an indexed entity column "
            f"({', '.join(AUDIT_ENTITY_COLUMNS)}) and a lower time bound ({', '.join(AUDIT_TIME_COLUMNS)} >= ...).")
    where = re.search(r"\bwhere\b(.*)", low, re.S)
    if not where:
        return f"Unbounded audit-log query on {', '.join(tables)} (no WHERE)." + hint
    cond = where.group(1)
    entity = any(re.search(r"\b" + re.escape(c) + r"\s*(=|\bin\b)", cond) for c in AUDIT_ENTITY_COLUMNS)
    timed = any(re.search(r"\b" + re.escape(c) + r"\s*(>=|>|\bbetween\b)", cond) for c in AUDIT_TIME_COLUMNS)
    if not (entity and timed):
        missing = [n for n, ok in (("entity filter", entity), ("lower time bound", timed)) if not ok]
        return f"Audit-log query on {', '.join(tables)} lacks {' and '.join(missing)}." + hint
    return None


def server_label(tool_name) -> str:
    """'mcp__example-audit-db__query' -> 'example-audit-db'."""
    parts = tool_name.split("__") if isinstance(tool_name, str) else []
    return parts[1] if len(parts) >= 3 and parts[0] == "mcp" else "database"


def main() -> int:
    tool_name = None
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        reason = "Hook could not read tool input; denying to stay read-only."
    else:
        tool_input = payload.get("tool_input") or {}
        tool_name = payload.get("tool_name") or tool_name
        sql = tool_input.get("sql")
        if not isinstance(sql, str):
            sql = tool_input.get("query")
        reason = verdict(sql)
    if reason is None:
        return 0
    json.dump({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": server_label(tool_name) + " read-only guard: " + reason
            + " Rewrite as a single narrowly filtered SELECT/EXPLAIN; writes need explicit approval and a different, approved path.",
        }
    }, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
