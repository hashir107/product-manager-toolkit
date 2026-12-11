"""Offline tests for the example-db query log hook. Synthetic payloads only."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("db_query_log.py")
sys.path.insert(0, str(HOOK.parent))
from db_query_log import build_record  # noqa: E402

ROWS = [{"id": 1, "client_ref": "SECRET-ROW-VALUE"}, {"id": 2, "client_ref": "OTHER"}]


def payload(response):
    return {"tool_name": "mcp__example-db__query", "session_id": "s1", "tool_use_id": "t1",
            "cwd": "/w", "tool_input": {"sql": "SELECT id FROM parcels WHERE id IN (1,2)", "max_rows": 10},
            "tool_response": response}


class BuildRecord(unittest.TestCase):
    def test_counts_rows_without_storing_them(self):
        body = json.dumps({"rows": ROWS, "truncated": False})
        for resp in (body, [{"type": "text", "text": body}], {"content": [{"type": "text", "text": body}]}):
            with self.subTest(shape=type(resp).__name__):
                rec = build_record(payload(resp))
                self.assertEqual(rec["row_count"], 2)
                self.assertFalse(rec["truncated"])
                self.assertFalse(rec["error"])
                self.assertNotIn("SECRET-ROW-VALUE", json.dumps(rec))
                self.assertIn("+00:00", rec["logged_at_utc"])
                self.assertEqual(rec["sql"], "SELECT id FROM parcels WHERE id IN (1,2)")

    def test_result_wrapper(self):
        # Shape observed live on 2026-11-17: {"result": "<json with columns/rows/row_count/truncated>"}
        inner = json.dumps({"columns": ["id"], "rows": ROWS, "row_count": 2, "truncated": False})
        for resp in (json.dumps({"result": inner}), {"result": inner}):
            with self.subTest(shape=type(resp).__name__):
                rec = build_record(payload(resp))
                self.assertEqual(rec["row_count"], 2)
                self.assertFalse(rec["truncated"])
                self.assertNotIn("SECRET-ROW-VALUE", json.dumps(rec))

    def test_error_and_non_json(self):
        self.assertEqual(build_record(payload(json.dumps({"error": "timeout"})))["error"], "timeout")
        self.assertEqual(build_record(payload("plain text failure"))["error"], "non-JSON response")
        self.assertTrue(build_record(payload({"content": [], "isError": True}))["error"])


class HookProcess(unittest.TestCase):
    def test_writes_private_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {"PATH": os.environ.get("PATH", ""), "PM_PRIVATE_RUNS_DIR": tmp}
            data = json.dumps(payload(json.dumps({"rows": ROWS, "truncated": True})))
            for _ in range(2):
                proc = subprocess.run([sys.executable, str(HOOK)], input=data, env=env,
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0)
                self.assertEqual(proc.stdout, "")
            files = list(Path(tmp).glob("*/queries.jsonl"))
            self.assertEqual(len(files), 1)
            lines = files[0].read_text().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertTrue(json.loads(lines[0])["truncated"])
            self.assertNotIn("SECRET-ROW-VALUE", files[0].read_text())
            self.assertEqual(stat.S_IMODE(files[0].stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(files[0].parent.stat().st_mode), 0o700)

    def test_bad_input_never_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run([sys.executable, str(HOOK)], input="not json",
                                  env={"PATH": os.environ.get("PATH", ""), "PM_PRIVATE_RUNS_DIR": tmp},
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, "")
            self.assertIn("not logged", proc.stderr)


if __name__ == "__main__":
    unittest.main()
