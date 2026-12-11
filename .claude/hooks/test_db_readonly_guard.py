"""Offline tests for the example-db read-only guard. No database access."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("db_readonly_guard.py")
sys.path.insert(0, str(HOOK.parent))
from db_readonly_guard import verdict  # noqa: E402


def run_hook(payload):
    proc = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                          capture_output=True, text=True, check=True)
    return json.loads(proc.stdout) if proc.stdout.strip() else None


class AllowedQueries(unittest.TestCase):
    def test_reads_allowed(self):
        for sql in [
            "SELECT id, created_at FROM parcels WHERE id = 123 LIMIT 10",
            "with x as (select 1) select * from x",
            "EXPLAIN SELECT * FROM audit_logs WHERE auditable_id = 5 AND created_at >= now() - interval '1 day'",
            "SHOW statement_timeout",
            "SELECT 'please DELETE this; DROP TABLE x' AS note",  # keywords inside literal
            "SELECT 1 -- UPDATE in a comment\n",
            "SELECT \"update\" FROM t",  # quoted identifier
            "SELECT dataset_id, updated_at, deleted_at FROM t;",  # word-boundary, trailing semicolon
        ]:
            with self.subTest(sql=sql):
                self.assertIsNone(verdict(sql))

    def test_hook_silent_when_allowed(self):
        self.assertIsNone(run_hook({"tool_name": "mcp__example-db__query",
                                    "tool_input": {"sql": "SELECT 1"}}))


class AuditLogRule(unittest.TestCase):
    def test_allowed(self):
        for sql in [
            "EXPLAIN SELECT * FROM audit_logs",
            "SELECT * FROM audit_logs WHERE auditable_id = 42 AND created_at >= '2026-11-01' AND created_at < '2026-11-02'",
            "SELECT * FROM audit.audit_logs a WHERE a.auditable_id IN (1,2) AND a.created_at BETWEEN '2026-11-01' AND '2026-11-02'",
            "SELECT * FROM parcels WHERE id = 1",  # not an audit table
            "SELECT 'audit_logs' AS label",       # mention inside a literal
        ]:
            with self.subTest(sql=sql):
                self.assertIsNone(verdict(sql))

    def test_denied(self):
        for sql in [
            "SELECT * FROM audit_logs",
            "SELECT * FROM audit_logs WHERE created_at >= now() - interval '1 day'",
            "SELECT * FROM audit_logs WHERE auditable_id = 42",
            "SELECT * FROM \"audit_logs\" WHERE action = 'x'",  # quoting must not bypass
            "SELECT count(*) FROM audit_logs WHERE created_at < '2026-01-01' AND auditable_id = 1",  # upper bound only
            "WITH a AS (SELECT * FROM audit_logs) SELECT * FROM a WHERE auditable_id = 1",  # no time bound anywhere
        ]:
            with self.subTest(sql=sql):
                self.assertIsNotNone(verdict(sql))


class DeniedQueries(unittest.TestCase):
    def test_writes_denied(self):
        for sql in [
            "UPDATE parcels SET state = 'x' WHERE id = 1",
            "DELETE FROM parcels",
            "INSERT INTO t VALUES (1)",
            "WITH d AS (DELETE FROM t RETURNING *) SELECT * FROM d",
            "EXPLAIN ANALYZE SELECT 1",
            "SELECT * INTO new_table FROM t",
            "SELECT * FROM t FOR UPDATE",
            "SELECT 1; DROP TABLE t",
            "SET statement_timeout = 0",
            "SELECT setval('s', 1)",
            "SELECT pg_terminate_backend(123)",
            "CREATE TABLE t (id int)",
            "BEGIN",
            "",
            "SELECT 'unterminated",
        ]:
            with self.subTest(sql=sql):
                self.assertIsNotNone(verdict(sql))

    def test_hook_emits_deny_json(self):
        out = run_hook({"tool_name": "mcp__example-db__query",
                        "tool_input": {"sql": "DELETE FROM parcels"}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_missing_sql_denied(self):
        out = run_hook({"tool_name": "mcp__example-db__query", "tool_input": {}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_bad_stdin_denied(self):
        proc = subprocess.run([sys.executable, str(HOOK)], input="not json",
                              capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(proc.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")


class OtherServers(unittest.TestCase):
    """The same guard covers every mcp__example-*__query tool (e.g. example-audit-db)."""

    def test_second_server_sql_key_allowed(self):
        self.assertIsNone(run_hook({"tool_name": "mcp__example-audit-db__query",
                                    "tool_input": {"sql": "SELECT 1"}}))

    def test_query_key_is_checked(self):
        out = run_hook({"tool_name": "mcp__example-audit-db__query",
                        "tool_input": {"query": "DELETE FROM parcels"}})
        decision = out["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "deny")
        self.assertTrue(decision["permissionDecisionReason"].startswith("example-audit-db read-only guard"))

    def test_unknown_input_shape_denied(self):
        out = run_hook({"tool_name": "mcp__example-audit-db__query",
                        "tool_input": {"statement": "SELECT 1"}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_unbounded_audit_scan_denied_on_second_server(self):
        out = run_hook({"tool_name": "mcp__example-audit-db__query",
                        "tool_input": {"sql": "SELECT * FROM audit_logs LIMIT 10"}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")


if __name__ == "__main__":
    unittest.main()
