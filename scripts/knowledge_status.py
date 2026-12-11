#!/usr/bin/env python3
"""Report stale knowledge notes and skill references. Read-only.

Sources scanned:
  * knowledge/**/*.md with YAML front-matter (observed_at, code_revision{repo,commit,paths}, revalidate_when)
  * .claude/skills/**/*.md inline revisions ("revision `<40-hex sha>`")

For each recorded commit it checks, using read-only git commands against the local
checkouts, whether the commit exists, how many commits HEAD is ahead, and whether the
cited paths changed since. Notes older than --max-age-days are flagged for review.
Never fetches, checks out or modifies the repositories.

Initiatives (knowledge/initiatives/*.md) on the Now/Next board are flagged when last_touched is older than
--initiative-days (default 14); the brief is flagged when it still lists an initiative that is done.

Usage: python3 scripts/knowledge_status.py [--max-age-days 30] [--initiative-days 14] [--strict]
Exit 0 normally; with --strict exit 1 when anything is flagged.
"""
import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
def _repos():
    """Code checkouts notes may cite, from PM_CODE_REPOS='name=/path,other=/path' (read-only use)."""
    out = {}
    for item in filter(None, os.environ.get("PM_CODE_REPOS", "").split(",")):
        name, _, path = item.partition("=")
        if name.strip() and path.strip():
            out[name.strip()] = Path(path.strip()).expanduser()
    return out


REPOS = _repos()
INLINE_REV = re.compile(r"revision[^`\n]{0,40}`([0-9a-f]{40})`", re.I)
INLINE_DATE = re.compile(r"(?:inspected|validated|observed|curated)[^\n]{0,30}?(\d{4}-\d{2}-\d{2})", re.I)
REPO_PATH = re.compile(r"`((?:packs|app|config|lib|dags|db)/[A-Za-z0-9_./-]+)`")


def git(repo, *args):
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return proc.returncode, proc.stdout.strip()


def check_commit(repo_key, commit, paths):
    repo = REPOS.get(repo_key)
    if not commit:
        return "no commit recorded", False
    if not repo or not (repo / ".git").exists():
        return f"repo '{repo_key}' not available locally", True
    rc, _ = git(repo, "cat-file", "-e", f"{commit}^{{commit}}")
    if rc != 0:
        return f"{commit[:9]} not found in local {repo_key} checkout", True
    _, head = git(repo, "rev-parse", "HEAD")
    if head == commit:
        return f"{commit[:9]} = HEAD", False
    _, ahead = git(repo, "rev-list", "--count", f"{commit}..HEAD")
    msg = f"{commit[:9]} -> HEAD {head[:9]} (+{ahead} commits)"
    if paths:
        _, changed = git(repo, "diff", "--name-only", commit, "HEAD", "--", *paths)
        changed = [p for p in changed.splitlines() if p]
        missing = [p for p in paths if git(repo, "cat-file", "-e", f"HEAD:{p}")[0] != 0]
        if changed or missing:
            parts = []
            if changed:
                parts.append("changed: " + ", ".join(changed))
            if missing:
                parts.append("missing at HEAD: " + ", ".join(missing))
            return msg + "; " + "; ".join(parts), True
        return msg + "; cited paths unchanged", False
    return msg + "; no cited paths to compare", True


def front_matter(text):
    if not text.startswith("---\n"):
        return None
    try:
        return yaml.safe_load(text.split("---\n", 2)[1]) or {}
    except yaml.YAMLError as exc:
        return {"_error": str(exc)}


def age_days(value, today):
    if not value:
        return None
    if isinstance(value, str):
        value = dt.date.fromisoformat(value)
    return (today - value).days


def initiative_rows(today, max_idle, root=ROOT):
    """Context-layer freshness: idle Now/Next initiatives and done initiatives still in the brief."""
    rows = []
    brief_path = root / "knowledge/context/brief.md"
    brief = brief_path.read_text() if brief_path.exists() else ""
    for path in sorted((root / "knowledge/initiatives").glob("*.md")):
        fm = front_matter(path.read_text())
        if not fm or fm.get("type") != "initiative":
            continue
        rel = path.relative_to(root)
        try:
            idle = age_days(fm.get("last_touched"), today)
        except (TypeError, ValueError):
            rows.append((rel, "-", "bad last_touched", True))
            continue
        board = fm.get("board")
        status, stale = f"board {board}, stage {fm.get('stage')}", False
        if board in ("now", "next") and (idle is None or idle > max_idle):
            stale, status = True, status + f"; not touched for {idle}d (> {max_idle}d)"
        if board == "done" and f"initiatives/{path.name})" in brief:
            stale, status = True, status + "; done but still in brief"
        rows.append((rel, f"{idle}d idle" if idle is not None else "?", status, stale))
    return rows


def scan(max_age, today):
    rows = []
    for path in sorted((ROOT / "knowledge").rglob("*.md")):
        fm = front_matter(path.read_text())
        if fm is None:
            continue
        rel = path.relative_to(ROOT)
        if "_error" in fm:
            rows.append((rel, "-", f"front-matter error: {fm['_error']}", True))
            continue
        rev = fm.get("code_revision") or {}
        status, stale = check_commit(rev.get("repo", next(iter(REPOS), "main")), rev.get("commit"), rev.get("paths") or []) \
            if rev else ("no code revision", False)
        try:
            ages = [age_days(fm.get(k), today) for k in ("observed_at", "last_verified_at")]
        except (TypeError, ValueError) as exc:
            rows.append((rel, "-", f"bad date in front-matter: {exc}", True))
            continue
        ages = [a for a in ages if a is not None]
        age = min(ages) if ages else None
        if age is None:
            age_txt = "not yet observed"
            stale = stale or fm.get("type") == "evidence-note"
        else:
            age_txt = f"{age}d"
            if age > max_age:
                stale = True
                status += f"; older than {max_age}d"
        rows.append((rel, age_txt, status, stale))
    for path in sorted((ROOT / ".claude" / "skills").rglob("*.md")):
        text = path.read_text()
        commits = sorted(set(INLINE_REV.findall(text)))
        if not commits:
            continue
        paths = sorted(set(REPO_PATH.findall(text)))
        dates = INLINE_DATE.findall(text)
        age = age_days(dates[0], today) if dates else None
        for commit in commits:
            status, stale = check_commit(next(iter(REPOS), "main"), commit, paths)
            age_txt = f"{age}d" if age is not None else "?"
            if age is not None and age > max_age:
                stale = True
                status += f"; older than {max_age}d"
            rows.append((path.relative_to(ROOT), age_txt, status, stale))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max-age-days", type=int, default=30)
    ap.add_argument("--initiative-days", type=int, default=14)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    today = dt.date.today()
    rows = scan(args.max_age_days, today) + initiative_rows(today, args.initiative_days)
    print(f"# Knowledge status {today.isoformat()} (local checkouts; deployment not verified)\n")
    print("| Flag | File | Age | Revision status |\n|---|---|---|---|")
    for rel, age, status, stale in rows:
        print(f"| {'REVIEW' if stale else 'ok'} | {rel} | {age} | {status} |")
    flagged = sum(1 for r in rows if r[3])
    print(f"\n{flagged} of {len(rows)} entries need review.")
    return 1 if (args.strict and flagged) else 0


if __name__ == "__main__":
    sys.exit(main())
