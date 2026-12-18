# Adapting the kit to your product

About ten minutes for the basics; the knowledge base fills in as you work.

## 1. Fill the placeholders
```bash
python3 scripts/init.py
```
Sets `{{ORG}}`, `{{OWNER}}`, `{{TIMEZONE}}` and `{{DB_MCP}}` in `CLAUDE.md`, `.claude/settings.json`, the agent and the brief. Skip `{{DB_MCP}}` (answer `none`) if you have no database connection.

## 2. Write your brief
Edit [knowledge/context/brief.md](../knowledge/context/brief.md): two sentences on the business, your first routing rows, and your ID patterns. Then fill [stakeholders](../knowledge/context/stakeholders.md) (roles and who to go to first) and [ways of working](../knowledge/context/ways-of-working.md) (how work is ordered, who decides, default tracker team). Keep it under 80 lines; it is loaded every session.

## 3. Connect your tools (all optional)
- **Database:** configure your own read-only MCP server and name it in `{{DB_MCP}}`. The hooks in `.claude/hooks/` then deny non-read-only SQL and log every query. Use a read-only database role as the real boundary; the hook is a second fence. Tune audit-table detection with `PM_AUDIT_TABLES`, `PM_AUDIT_ENTITY_COLUMNS`, `PM_AUDIT_TIME_COLUMNS`, and set `PM_TIMEZONE` (IANA name).
- **Query log, two modes.** *Solo (default):* the log goes to `~/pm-private-runs/` (override with `PM_PRIVATE_RUNS_DIR`). *Team:* set `PM_QUERY_LOG_DIR` to `knowledge/query-log` in a **private** repo so every finding's SQL is shared and reviewable; copy [templates/query-log-README.md](../templates/query-log-README.md) there and set `PM_ORG_EMAIL_DOMAIN` so the secret scan tolerates your own domain inside the log. Results are never logged, only SQL, time and row counts.
- **Issue tracker, chat, email, docs:** connect read access freely. Writes are covered by `.claude/hooks/external_write_ask.py`, which answers "ask" for write-style tools (`send_`, `create_`, `update_`, `save_`, `schedule_`, …) on known services whatever your connector's id is. Add your own services with `PM_EXTERNAL_WRITE_SERVERS="my-crm,other-tool"`. Optionally also add `permissions.ask` rules in `.claude/settings.json`, but remember rules keyed to connector ids do not travel between people.
- **Code checkouts:** keep read-only clones. Set `PM_CODE_REPOS="main=/path/to/repo"` so `scripts/knowledge_status.py` can tell when a note's cited commit has fallen behind.
- **Drafts:** if you keep drafts of messages or issues, copy [templates/drafts-README.md](../templates/drafts-README.md) to `drafts/README.md`.

## 4. Add a domain skill
A domain skill is a repeatable investigation: a trigger, a read-only procedure, references and an approval gate. Copy [templates/domain-skill](../templates/domain-skill/SKILL.md) to `.claude/skills/<name>/`, rename `name:`, and fill it in. Good candidates are the questions you answer more than twice: "why didn't this notification go out?", "why does this invoice not reconcile?", "which accounts are affected by this release?". Put long lookups under `references/`, keep `SKILL.md` under 500 lines, and add the skill to the table in `CLAUDE.md` and a routing row in the brief. Add prompts to [evals/skill-triggers.md](../evals/skill-triggers.md) and confirm the skill loads.

## 5. Add your first domain
Create `knowledge/<domain>/README.md`, then file findings with the `knowledge-curation` skill. Use the [templates](../templates/) for notes, topic pages, initiatives and decisions.

## 6. Make it yours
- Replace the design tokens in [prototyping/references/design-tokens.md](../.claude/skills/prototyping/references/design-tokens.md) and the starter palette.
- Add your own lessons to [feature-testing gotchas](../.claude/skills/feature-testing/references/gotchas.md).
- Run `python3 scripts/validate_workspace.py --install-pre-commit` to check links, metadata and secret patterns before every commit.

## Keeping a fork private-safe
If you adapt this kit with confidential data, keep that in a private repo. Before publishing anything derived from it, list your organisation's terms (names, clients, hostnames, people, ID prefixes) one per line in a git-ignored `.leakwords` file and run `python3 scripts/validate_workspace.py --only leaks,secrets`.
