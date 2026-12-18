#!/usr/bin/env python3
"""Validate the Product Analyst workspace locally. No network, no database, no writes.

Checks (select with --only, comma-separated):
  tests     mocked unit tests for skills and hooks, credentials hidden from the environment
  meta      skill/agent frontmatter and knowledge note front-matter
  links     internal markdown links
  secrets   secret / personal-data patterns in tracked and untracked (non-ignored) files
  rules     evidence labels and approval boundaries still present
  leaks     org-specific terms from the git-ignored .leakwords file (skipped when absent)

Usage:
  python3 scripts/validate_workspace.py              # all checks
  python3 scripts/validate_workspace.py --only links,secrets --paths knowledge/x.md
  python3 scripts/validate_workspace.py --install-pre-commit   # optional git hook
Exit code 0 when every selected check passes, 1 otherwise.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TEST_DIRS = [
    (ROOT / ".claude/hooks", ["discover", "-s", ".", "-p", "test_*.py"]),
    (ROOT / "scripts", ["discover", "-s", ".", "-p", "test_*.py"]),
]
SECRET_PATTERNS = {
    "aws_access_key": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "private_key": r"BEGIN [A-Z ]*PRIVATE KEY",
    "credentialed_uri": r"\b[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:[^\s@/'\"]+@",
    "signed_url": r"(X-Amz-Signature|X-Amz-Credential|[?&](Signature|sig|token)=)[A-Za-z0-9%/+_-]{12,}",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.",
    "bearer_token": r"(?i)\bbearer\s+[A-Za-z0-9._-]{20,}",
    "slack_token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "github_token": r"\bgh[pousr]_[A-Za-z0-9]{20,}",
    "linear_key": r"\blin_api_[A-Za-z0-9]{20,}",
    "onepassword_ref": r"op://[^\s\"'`]+",
    "secret_assignment": r"(?i)\b(password|passwd|secret_key|api_key|apikey|access_token|client_secret)\b\s*[:=]\s*[\"']?[A-Za-z0-9/+_-]{12,}",
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[a-z]{2,}\b",
    "phone": r"(?<![\w-])\+\d{2}[\s\d]{9,}\b",
}
# Query logs hold SQL as executed, so the organisation's own addresses in literals are expected; others are not.
# Set PM_ORG_EMAIL_DOMAIN (e.g. example.com) to allow that domain inside knowledge/query-log/ only.
ORG_DOMAIN = os.environ.get("PM_ORG_EMAIL_DOMAIN", "").strip().lower()
QUERY_LOG_EMAIL = (r"\b[A-Za-z0-9._%+-]+@(?![A-Za-z0-9.-]*" + re.escape(ORG_DOMAIN) + r"\b)[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[a-z]{2,}\b"
                   if ORG_DOMAIN else None)
# (pattern name, path glob) pairs that are known benign; keep this list short and reviewed.
SECRET_ALLOW = [
    ("onepassword_ref", "scripts/validate_workspace.py"),  # the pattern definition itself
]
RULES = {
    "CLAUDE.md": ["Verified observation", "Verified implementation", "Approved requirement",
                  "Hypothesis/open question", "indexes and partitioning", "EXPLAIN (without ANALYZE)",
                  "Do not retry uncertain", "HTTP 200", "short ordered replay",
                  "Never reconstruct a missing query", "explicit approval for external changes",
                  "@knowledge/context/brief.md"],
    "knowledge/evidence-guide.md": ["Verified observation", "Verified implementation", "Approved requirement",
                                    "Hypothesis/open question", "Revalidation triggers"],
    ".claude/skills/issue-refinement/SKILL.md": ["### Context", "### Acceptance Criteria",
                                                 "### Press Release (Changelog)", "### Out of Scope",
                                                 "exactly these four body sections", "Use technical checkboxes"],
    ".claude/skills/prototyping/SKILL.md": ["private", "Never use alert", "re-navigate",
                                            "references/design-tokens.md", "assets/starter.html"],
    ".claude/skills/feature-testing/SKILL.md": ["One request per step", "Synthetic data only",
                                                "Never mark pass from the HTTP code alone"],
    ".claude/skills/knowledge-curation/SKILL.md": ["Curation never creates evidence", "Never reconstruct"],
}
KNOWLEDGE_KEYS = {"type", "observed_at", "environment", "code_revision", "labels", "revalidate_when"}
VALID_LABELS = {"Verified observation", "Verified implementation", "Approved requirement", "Hypothesis/open question"}
KNOWLEDGE_TYPES = {"evidence-note", "guidance", "validation-record", "topic", "map", "initiative", "decision-log"}
INITIATIVE_STAGES = {"discovery", "design", "refinement", "build", "review-app-test", "rollout", "monitoring",
                     "paused", "done"}
INITIATIVE_BOARDS = {"now", "next", "watching", "done"}
BRIEF = ROOT / "knowledge/context/brief.md"
BOARD = ROOT / "knowledge/initiatives/README.md"
BRIEF_MAX_LINES = 80
KNOWLEDGE_STATUSES = {"current", "superseded"}


def workspace_files(paths=None):
    if paths:
        return [ROOT / p for p in paths]
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
                         capture_output=True, text=True, check=True).stdout.split("\n")
    return [ROOT / p for p in out if p and (ROOT / p).is_file()]


def check_tests():
    errors = []
    with tempfile.TemporaryDirectory() as fake_home:
        env = {"PATH": "/usr/bin:/bin", "HOME": fake_home, "AWS_CONFIG_FILE": "/dev/null",
               "AWS_SHARED_CREDENTIALS_FILE": "/dev/null", "AWS_EC2_METADATA_DISABLED": "true",
               "PYTHONDONTWRITEBYTECODE": "1", "PM_PRIVATE_RUNS_DIR": fake_home, "PM_QUERY_LOG_DIR": fake_home}
        for cwd, args in TEST_DIRS:
            proc = subprocess.run([sys.executable, "-B", "-m", "unittest", *args], cwd=cwd, env=env,
                                  capture_output=True, text=True)
            summary = [l for l in proc.stderr.splitlines() if l.startswith(("Ran ", "OK", "FAILED"))]
            print(f"  {cwd.relative_to(ROOT)}: {' '.join(summary)}")
            if proc.returncode != 0:
                errors.append(f"tests failed in {cwd.relative_to(ROOT)}")
    return errors


def _fm(path):
    text = path.read_text()
    if not text.startswith("---\n"):
        return None
    return yaml.safe_load(text.split("---\n", 2)[1]) or {}


def _check_knowledge_structure(note, fm):
    """Topic pages, dated-note topic links and superseded pointers (see knowledge/evidence-guide.md)."""
    errors, rel = [], note.relative_to(ROOT)
    kind, status = fm.get("type"), fm.get("status")
    if kind not in KNOWLEDGE_TYPES:
        errors.append(f"{rel}: type {kind!r} not in {sorted(KNOWLEDGE_TYPES)}")
    if status is not None and status not in KNOWLEDGE_STATUSES:
        errors.append(f"{rel}: status {status!r} not in {sorted(KNOWLEDGE_STATUSES)}")
    if kind in ("topic", "evidence-note") and status is None:
        errors.append(f"{rel}: {kind} needs status (current|superseded)")
    if status == "superseded":
        target = fm.get("superseded_by")
        if not target or not (note.parent / str(target)).exists():
            errors.append(f"{rel}: superseded without a resolvable superseded_by")
    if kind == "initiative":
        brief = BRIEF.read_text() if BRIEF.exists() else ""
        board = BOARD.read_text() if BOARD.exists() else ""
        errors += check_initiative(note, fm, brief, board)
    if kind == "evidence-note":
        topics = fm.get("topics") or []
        if not topics:
            errors.append(f"{rel}: evidence-note needs topics: [<topic page slug>]")
        for slug in topics:
            page = note.parent / f"{slug}.md"
            if not page.exists():
                errors.append(f"{rel}: topic {slug!r} has no page {page.relative_to(ROOT)}")
            elif note.name not in page.read_text():
                errors.append(f"{page.relative_to(ROOT)}: does not link its evidence note {note.name}")
    return errors


def check_initiative(note, fm, brief_text, board_text):
    """Initiative front-matter and its presence on the board and in the brief (see evidence guide, Context Layer)."""
    import datetime as dt
    errors, rel = [], note.relative_to(ROOT) if note.is_relative_to(ROOT) else note
    stage, board = fm.get("stage"), fm.get("board")
    if stage not in INITIATIVE_STAGES:
        errors.append(f"{rel}: stage {stage!r} not in {sorted(INITIATIVE_STAGES)}")
    if board not in INITIATIVE_BOARDS:
        errors.append(f"{rel}: board {board!r} not in {sorted(INITIATIVE_BOARDS)}")
    if (stage == "done") != (board == "done"):
        errors.append(f"{rel}: stage and board must both be 'done' or neither")
    touched = fm.get("last_touched")
    if not isinstance(touched, dt.date):
        try:
            dt.date.fromisoformat(str(touched))
        except ValueError:
            errors.append(f"{rel}: last_touched must be a YYYY-MM-DD date")
    pages = fm.get("topic_pages") or []
    if not pages:
        errors.append(f"{rel}: initiative needs topic_pages: [<relative path>]")
    for page in pages:
        if not (note.parent / str(page)).exists():
            errors.append(f"{rel}: topic page {page!r} does not resolve")
    if board in ("now", "next") and f"]({note.name})" not in board_text:
        errors.append(f"{rel}: board {board} but not linked from knowledge/initiatives/README.md")
    in_brief = f"initiatives/{note.name})" in brief_text
    if board == "now" and not in_brief:
        errors.append(f"{rel}: board now but not listed in knowledge/context/brief.md")
    if board == "done" and in_brief:
        errors.append(f"{rel}: done but still listed in knowledge/context/brief.md")
    return errors


def check_brief(text):
    """The always-loaded brief stays small and pointer-only."""
    errors = []
    if text.startswith("---\n"):
        errors.append("knowledge/context/brief.md: no front-matter (it is loaded every session)")
    if len(text.splitlines()) > BRIEF_MAX_LINES:
        errors.append(f"knowledge/context/brief.md: over {BRIEF_MAX_LINES} lines")
    return errors


def check_meta():
    errors = []
    if BRIEF.exists():
        errors += check_brief(BRIEF.read_text())
    else:
        errors.append("knowledge/context/brief.md missing (imported by CLAUDE.md)")
    for skill in sorted((ROOT / ".claude/skills").glob("*/SKILL.md")):
        fm = _fm(skill) or {}
        desc = (fm.get("description") or "") + (fm.get("when_to_use") or "")
        if fm.get("name") != skill.parent.name:
            errors.append(f"{skill.relative_to(ROOT)}: name != directory")
        if not fm.get("description"):
            errors.append(f"{skill.relative_to(ROOT)}: missing description")
        if len(desc) > 1536:
            errors.append(f"{skill.relative_to(ROOT)}: description+when_to_use over 1536 chars")
        if len(skill.read_text().splitlines()) > 500:
            errors.append(f"{skill.relative_to(ROOT)}: body over 500 lines")
    for agent in sorted((ROOT / ".claude/agents").glob("*.md")):
        fm = _fm(agent) or {}
        if fm.get("name") != agent.stem or not fm.get("description"):
            errors.append(f"{agent.relative_to(ROOT)}: name/description invalid")
    for note in sorted((ROOT / "knowledge").rglob("*.md")):
        try:
            fm = _fm(note)
        except yaml.YAMLError as exc:
            errors.append(f"{note.relative_to(ROOT)}: front-matter YAML error {exc}")
            continue
        if fm is None:
            continue
        missing = KNOWLEDGE_KEYS - fm.keys()
        if missing:
            errors.append(f"{note.relative_to(ROOT)}: front-matter missing {sorted(missing)}")
        bad = set(fm.get("labels") or []) - VALID_LABELS
        if bad:
            errors.append(f"{note.relative_to(ROOT)}: unknown evidence labels {sorted(bad)}")
        errors += _check_knowledge_structure(note, fm)
    print(f"  checked skills, agents and knowledge front-matter; {len(errors)} problem(s)")
    return errors


def check_links(paths=None):
    errors = []
    files = [p for p in workspace_files(paths) if p.suffix == ".md" and "templates" not in p.relative_to(ROOT).parts]
    for path in files:
        for match in re.finditer(r"\]\(([^)\s]+)\)", path.read_text()):
            target = match.group(1)
            if re.match(r"(https?|mailto):", target) or target.startswith("#"):
                continue
            resolved = Path(target) if target.startswith("/") else path.parent / target.split("#")[0]
            if not resolved.exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link -> {target}")
    print(f"  {len(files)} markdown files; {len(errors)} broken link(s)")
    return errors


def check_secrets(paths=None):
    errors = []
    files = workspace_files(paths)
    for path in files:
        rel = str(path.relative_to(ROOT))
        try:
            text = path.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        for name, pattern in SECRET_PATTERNS.items():
            if name == "email" and QUERY_LOG_EMAIL and rel.startswith("knowledge/query-log/"):
                pattern = QUERY_LOG_EMAIL
            if any(name == n and Path(rel).match(g) for n, g in SECRET_ALLOW):
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                for m in re.finditer(pattern, line):
                    errors.append(f"{rel}:{lineno}: {name} ({m.group(0)[:6]}… {len(m.group(0))} chars)")
    print(f"  {len(files)} files scanned; {len(errors)} finding(s) (values masked)")
    return errors


def check_rules():
    errors = []
    for rel, phrases in RULES.items():
        text = (ROOT / rel).read_text()
        for phrase in phrases:
            if phrase not in text:
                errors.append(f"{rel}: missing rule phrase {phrase!r}")
    print(f"  {sum(len(v) for v in RULES.values())} rule phrases in {len(RULES)} files; {len(errors)} missing")
    return errors


def check_leaks(paths=None):
    """Scan for org-specific terms listed (one per line, regex or plain, case-insensitive) in the
    git-ignored .leakwords file. Use before publishing a fork of this kit. Skipped when absent."""
    words_file = ROOT / ".leakwords"
    if not words_file.exists():
        print("  no .leakwords file; skipped (create one to scan for org-specific terms)")
        return []
    words = [w.strip() for w in words_file.read_text().splitlines() if w.strip() and not w.startswith("#")]
    pattern = re.compile("|".join(f"(?:{w})" for w in words), re.I)
    errors = []
    for path in workspace_files(paths):
        rel = str(path.relative_to(ROOT))
        if rel == ".leakwords":
            continue
        if pattern.search(rel):
            errors.append(f"{rel}: path matches a leak word")
        try:
            lines = path.read_text().splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(lines, 1):
            m = pattern.search(line)
            if m:
                errors.append(f"{rel}:{lineno}: leak word {m.group(0)!r}")
    print(f"  {len(words)} leak words; {len(errors)} finding(s)")
    return errors


def install_pre_commit():
    hook = ROOT / ".git/hooks/pre-commit"
    if hook.exists():
        print(f"{hook} already exists; not overwriting.")
        return 1
    hook.write_text('#!/bin/sh\nexec "$(git rev-parse --show-toplevel)/python3" '
                    '"$(git rev-parse --show-toplevel)/scripts/validate_workspace.py" --only meta,links,secrets,rules,leaks\n')
    hook.chmod(0o755)
    print(f"Installed {hook} (skip once with: git commit --no-verify)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", default="tests,meta,links,secrets,rules,leaks")
    ap.add_argument("--paths", nargs="*", help="limit links/secrets to these workspace-relative files")
    ap.add_argument("--install-pre-commit", action="store_true")
    args = ap.parse_args()
    if args.install_pre_commit:
        return install_pre_commit()
    checks = {"tests": check_tests, "meta": check_meta, "links": lambda: check_links(args.paths),
              "secrets": lambda: check_secrets(args.paths), "rules": check_rules,
              "leaks": lambda: check_leaks(args.paths)}
    failures = []
    for name in [c.strip() for c in args.only.split(",") if c.strip()]:
        print(f"[{name}]")
        failures += checks[name]()
    print("\nRESULT:", "PASS" if not failures else f"FAIL ({len(failures)})")
    for f in failures:
        print("  -", f)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
