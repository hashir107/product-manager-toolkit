"""Offline tests for the external-write ask-first hook."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("external_write_ask.py")
sys.path.insert(0, str(HOOK.parent))
from external_write_ask import is_external_write  # noqa: E402


def run_hook(payload, env=None):
    proc = subprocess.run([sys.executable, str(HOOK)], input=payload if isinstance(payload, str) else json.dumps(payload),
                          capture_output=True, text=True, env={**os.environ, **(env or {})})
    return proc.returncode, proc.stdout


class Classify(unittest.TestCase):
    def test_writes_ask_for_any_connector_id(self):
        for name in ("mcp__d364978d-0000-0000-0000-000000000000__slack_send_message",
                     "mcp__plugin_x_slack__slack_schedule_message",
                     "mcp__abc__slack_add_reaction",
                     "mcp__0000-aaaa__save_issue",
                     "mcp__plugin_x_linear__delete_comment",
                     "mcp__my-jira__create_ticket",
                     "mcp__plugin_gmail__send_email"):
            self.assertIsNotNone(is_external_write(name), name)

    def test_reads_and_unrelated_tools_pass(self):
        for name in ("mcp__x__slack_read_thread", "mcp__x__slack_search_public", "mcp__x__get_issue",
                     "mcp__x__list_issues", "mcp__example-db__query", "Bash", None, "",
                     "mcp__docs__create_doc", "mcp__plugin_linear__list_comments"):
            self.assertIsNone(is_external_write(name), name)

    def test_custom_server_via_env(self):
        name = "mcp__acme-crm__create_contact"
        self.assertIsNone(is_external_write(name))
        os.environ["PM_EXTERNAL_WRITE_SERVERS"] = "acme-crm"
        try:
            self.assertEqual(is_external_write(name), "acme-crm")
        finally:
            del os.environ["PM_EXTERNAL_WRITE_SERVERS"]


class Hook(unittest.TestCase):
    def test_write_answers_ask(self):
        code, out = run_hook({"tool_name": "mcp__x__slack_send_message", "tool_input": {}})
        self.assertEqual(code, 0)
        decision = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "ask")

    def test_read_is_silent(self):
        self.assertEqual(run_hook({"tool_name": "mcp__x__list_issues"}), (0, ""))

    def test_bad_input_fails_open(self):
        self.assertEqual(run_hook("not json"), (0, ""))
        self.assertEqual(run_hook("{}"), (0, ""))


if __name__ == "__main__":
    unittest.main()
