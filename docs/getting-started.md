# Getting started

1. **Install:** [Claude Code](https://claude.com/claude-code) and Python 3.10+ with PyYAML (`pip install pyyaml`).
2. **Clone** this repo and open a Claude Code session in it. Trust the folder so project settings and hooks apply.
3. **Initialise:** `python3 scripts/init.py`, then edit the brief ([adapting](adapting.md)).
4. **Check it:** `python3 scripts/validate_workspace.py` should print `RESULT: PASS`.
5. **Try it** with the fictional case in [examples/](../examples/README.md): ask Claude to "draft an issue from the digest investigation" or "save this finding to the knowledge base" and compare with what the example shows.

## Example prompts
- "Why didn't customers get the notification after upgrading? Check the data, label every claim."
- "Draft an issue for the export feature from this investigation."
- "Prototype the blocked-send state from the issue."
- "Test the import feature on the staging environment at <URL>."
- "Save this finding."

## Access and secrets
- Never store passwords, API keys, tokens, cookies or signed URLs in the repo. `.env*` and common credential files are denied in `.claude/settings.json`.
- Use environment variables or your secret manager. Do not paste secrets into chat unless a skill explicitly says how they are handled.
- Raw artifacts (transcripts, exports, receipts, journals) belong in a private directory outside the repo (`~/pm-private-runs/`); only redacted summaries go into `knowledge/`.
