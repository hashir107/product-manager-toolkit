"""Unit tests for the context-layer checks in validate_workspace.py and knowledge_status.py. No network, no DB."""
import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knowledge_status as ks  # noqa: E402
import validate_workspace as vw  # noqa: E402

FM = """---
type: initiative
observed_at: 2026-12-01
environment: test
code_revision: null
labels: []
revalidate_when: []
status: current
stage: {stage}
board: {board}
last_touched: {touched}
topic_pages: [{topic}]
---
# x
"""


class Fixture:
    def __init__(self, stage="monitoring", board="now", touched="2026-12-01", topic="t.md"):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.root = root
        (root / "knowledge/initiatives").mkdir(parents=True)
        (root / "knowledge/context").mkdir(parents=True)
        (root / "knowledge/initiatives/t.md").write_text("topic")
        self.note = root / "knowledge/initiatives/P-1-x.md"
        self.note.write_text(FM.format(stage=stage, board=board, touched=touched, topic=topic))
        self.fm = vw._fm(self.note)

    def close(self):
        self.tmp.cleanup()


class CheckInitiative(unittest.TestCase):
    def run_check(self, brief="", board_text="", **kw):
        f = Fixture(**kw)
        try:
            return vw.check_initiative(f.note, f.fm, brief, board_text)
        finally:
            f.close()

    def test_valid_now_initiative_passes(self):
        errs = self.run_check(brief="[a](../initiatives/P-1-x.md)", board_text="[a](P-1-x.md)")
        self.assertEqual(errs, [])

    def test_now_missing_from_brief_and_board(self):
        errs = self.run_check()
        self.assertTrue(any("brief" in e for e in errs))
        self.assertTrue(any("README" in e for e in errs))

    def test_bad_stage_and_unresolved_topic(self):
        errs = self.run_check(stage="shipping", board="watching", topic="missing.md")
        self.assertTrue(any("stage" in e for e in errs))
        self.assertTrue(any("does not resolve" in e for e in errs))

    def test_done_must_match_and_leave_brief(self):
        errs = self.run_check(stage="done", board="done", brief="(../initiatives/P-1-x.md)")
        self.assertTrue(any("still listed" in e for e in errs))
        errs = self.run_check(stage="rollout", board="done")
        self.assertTrue(any("both be 'done'" in e for e in errs))

    def test_bad_last_touched(self):
        errs = self.run_check(board="watching", touched="soon")
        self.assertTrue(any("last_touched" in e for e in errs))


class CheckBrief(unittest.TestCase):
    def test_small_brief_passes(self):
        self.assertEqual(vw.check_brief("# Brief\n- a\n"), [])

    def test_front_matter_and_length_rejected(self):
        errs = vw.check_brief("---\ntype: brief\n---\n" + "x\n" * 90)
        self.assertEqual(len(errs), 2)


class InitiativeRows(unittest.TestCase):
    def test_idle_now_initiative_flagged(self):
        f = Fixture(touched="2026-11-01")
        try:
            rows = ks.initiative_rows(dt.date(2026, 12, 4), 14, root=f.root)
        finally:
            f.close()
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0][3])
        self.assertIn("not touched", rows[0][2])

    def test_recent_initiative_ok_and_done_in_brief_flagged(self):
        f = Fixture(touched="2026-12-03")
        try:
            self.assertFalse(ks.initiative_rows(dt.date(2026, 12, 4), 14, root=f.root)[0][3])
            f.note.write_text(FM.format(stage="done", board="done", touched="2026-12-03", topic="t.md"))
            (f.root / "knowledge/context/brief.md").write_text("[a](../initiatives/P-1-x.md)")
            row = ks.initiative_rows(dt.date(2026, 12, 4), 14, root=f.root)[0]
        finally:
            f.close()
        self.assertTrue(row[3])
        self.assertIn("still in brief", row[2])


if __name__ == "__main__":
    unittest.main()
