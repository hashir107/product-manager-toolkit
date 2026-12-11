# Contributing

Thanks for helping. The kit is deliberately small and domain-neutral.

## Ground rules
- **No real organisation data.** No company, customer, partner or person names, internal hostnames, ticket IDs, channel names or screenshots. Use fictional examples. If you are unsure whether something is real, leave it out.
- **No secrets.** Run `python3 scripts/validate_workspace.py` before every commit; it checks links, front-matter, secret patterns, rule phrases and hook tests.
- **Keep it neutral.** A skill or template should work for a PM at any product company. Domain-specific material belongs in your fork.
- **Label claims.** Anything that describes behaviour of a tool or service should say how you know (docs link, version, date).

## Making a change
1. Fork and branch.
2. Edit. Skills keep `SKILL.md` under 500 lines with `name` matching the folder; move detail into `references/`.
3. If you change a rule phrase the validator checks, update `RULES` in `scripts/validate_workspace.py` in the same PR.
4. Add or update tests next to the scripts or hooks you touch (`python3 -m unittest discover`).
5. Open a PR describing what changed and why. Do not paste private data in the description.

## Reporting issues
Describe the problem, what you expected and your setup (OS, Claude Code version, whether you use the database hooks). Redact anything private.
