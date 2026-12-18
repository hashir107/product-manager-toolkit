# Product Manager Toolkit

[![validate](https://github.com/hashir107/product-manager-toolkit/actions/workflows/validate.yml/badge.svg)](https://github.com/hashir107/product-manager-toolkit/actions/workflows/validate.yml)

An open-source working setup for an **investigative product manager** using [Claude Code](https://claude.com/claude-code): evidence-labelled investigations, a layered knowledge base, issue drafting, clickable prototypes and feature testing. All of it is plain markdown, small Python scripts and hooks, so you can read it, fork it and change it.

It contains **no company data**. It is the method, extracted from a real working setup, with the domain left for you to fill in.

## Why

PMs using AI assistants hit the same problems: confident answers with no source, findings that vanish after the chat, decisions re-litigated, and an assistant that can change things it should only read. This kit addresses them with a few rules:

1. **Every claim carries one of four labels**: Verified observation · Verified implementation · Approved requirement · Hypothesis/open question.
2. **Knowledge is layered and dated**: a short brief, maps, initiatives, an append-only decisions log, topic pages and dated evidence notes.
3. **Read-only by default.** Anything that changes the outside world (messages, tracker writes, uploads, database writes, schedules) needs approval of the exact content and destination.
4. **Every task ends with an ordered replay** of what was run, so the work can be followed and repeated.

Read the one-page version: [docs/methodology.md](docs/methodology.md).

## What is inside

| Piece | Path | What it does |
|---|---|---|
| Working rules | [CLAUDE.md](CLAUDE.md) | Loaded every session: evidence labels, investigation order, approval and secret rules |
| Knowledge base | [knowledge/](knowledge/index.md) | Brief, maps, initiatives board, decisions log, shared guidance, evidence guide |
| `issue-refinement` | [.claude/skills/issue-refinement](.claude/skills/issue-refinement/SKILL.md) | Four-section issues (Context, Acceptance Criteria, Press Release, Out of Scope) written for humans and coding agents; tracker only after approval |
| `prototyping` | [.claude/skills/prototyping](.claude/skills/prototyping/SKILL.md) | Click-tested HTML prototypes tied to acceptance criteria, shared privately |
| `feature-testing` | [.claude/skills/feature-testing](.claude/skills/feature-testing/SKILL.md) | Scenario matrix, synthetic data, one approved request per step, outcomes verified in the UI, report template |
| `knowledge-curation` | [.claude/skills/knowledge-curation](.claude/skills/knowledge-curation/SKILL.md) | Files findings in the right place with labels and metadata; never creates evidence |
| `evidence-investigator` | [.claude/agents](.claude/agents/evidence-investigator.md) | Read-only subagent for bounded evidence gathering |
| Database hooks | [.claude/hooks](.claude/hooks/) | Deny non-read-only SQL and unbounded audit-log scans; log every query (never rows), privately or in a shared repo folder. Optional |
| Approval hook | [.claude/hooks/external_write_ask.py](.claude/hooks/external_write_ask.py) | Makes any write to chat, tracker, mail or docs tools ask first, whatever the connector id is |
| Validator | [scripts/](scripts/) | Checks links, front-matter, secret patterns, rule phrases, hook tests, and (optionally) org-specific leak words; reports stale notes and initiatives |
| Domain skill template | [templates/domain-skill](templates/domain-skill/SKILL.md) | Skeleton for your own repeatable investigations |
| Worked example | [examples/](examples/README.md) | One fictional case through the whole loop |

## Quick start

```bash
git clone https://github.com/hashir107/product-manager-toolkit.git
cd product-manager-toolkit
pip install pyyaml
python3 scripts/init.py                 # org, owner, timezone, optional DB MCP name
python3 scripts/validate_workspace.py   # expect RESULT: PASS
claude                                   # open Claude Code here and trust the folder
```

Then follow [docs/adapting.md](docs/adapting.md): write your brief, connect only the tools you want, add a domain skill.

## Guardrails

- Database access is read-only; a hook enforces it as a second fence, and every query is logged (SQL, time, row count).
- Writes to chat, tracker, mail and docs tools ask for approval through a hook that matches tool names, so it works on any machine.
- Secret patterns (keys, tokens, signed URLs, credentialed URIs, emails) are scanned before commits; `.env*` and credential files are denied in settings.
- Raw artifacts stay out of the repo; only redacted summaries enter `knowledge/`.
- No schedules, replays or integrations run without a separate, explicit decision.

## Status and scope

Version 0.1. The skills are tool-agnostic where they can be, but the repo layout targets Claude Code (`CLAUDE.md`, `.claude/`). The hooks assume PostgreSQL-style SQL. Domain-specific skills from the setup this was extracted from are intentionally not included; the template and [docs/adapting.md](docs/adapting.md) show how to write yours.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Issues and pull requests are welcome, especially: more neutral examples, hooks for other SQL dialects, tracker-specific write procedures, and translations of the skills.

## License

[MIT](LICENSE)
