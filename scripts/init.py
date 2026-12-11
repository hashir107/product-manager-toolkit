#!/usr/bin/env python3
"""Fill the {{placeholders}} in this kit with your own values.

Placeholders: {{ORG}} {{OWNER}} {{TIMEZONE}} {{DB_MCP}}
Files touched: CLAUDE.md, .claude/settings.json, .claude/agents/*.md, knowledge/context/brief.md
Run from anywhere:  python3 scripts/init.py            (prompts)
                    python3 scripts/init.py --org Acme --owner "Sam Lee" --timezone Europe/Berlin --db-mcp acme-db
Leave --db-mcp empty if you have no database connection; the hooks then match nothing.
Safe to re-run: only literal {{...}} tokens are replaced, so run it once per workspace.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["CLAUDE.md", ".claude/settings.json", "knowledge/context/brief.md",
         *[str(p.relative_to(ROOT)) for p in sorted((ROOT / ".claude/agents").glob("*.md"))]]


def ask(label, value, default):
    return value if value is not None else (input(f"{label} [{default}]: ").strip() or default)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--org"), ap.add_argument("--owner"), ap.add_argument("--timezone"), ap.add_argument("--db-mcp")
    args = ap.parse_args()
    values = {
        "{{ORG}}": ask("Organisation or product name", args.org, "My Company"),
        "{{OWNER}}": ask("Your name (the person this workspace works for)", args.owner, "the owner"),
        "{{TIMEZONE}}": ask("Timezone for user-facing times (IANA name)", args.timezone, "UTC"),
        "{{DB_MCP}}": ask("Name of your read-only database MCP server (empty for none)", args.db_mcp, "none"),
    }
    for rel in FILES:
        path = ROOT / rel
        text = path.read_text()
        for token, val in values.items():
            text = text.replace(token, val)
        path.write_text(text)
        print(f"updated {rel}")
    print("\nNext: edit knowledge/context/brief.md, then run: python3 scripts/validate_workspace.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
