#!/usr/bin/env python3
"""PreToolUse hook: make every write to an external service ask for approval, whoever runs this repo.

Connector ids differ per person (one user's chat connector is `mcp__<uuid>__send_message`, another's
`mcp__plugin_x_chat__send_message`), so permission rules keyed to ids do not travel. This hook matches the
tool's own name and the server name instead, and answers "ask". It never denies and never allows: reads pass
through untouched. It fails open on bad input (the permission system still applies its own defaults).

Add your own services with PM_EXTERNAL_WRITE_SERVERS (comma list of substrings of the MCP server name).
"""
import json
import os
import re
import sys

# Server-name substrings for services where a write reaches other people or shared records.
DEFAULT_SERVERS = [
    "slack", "teams", "discord", "linear", "jira", "atlassian", "confluence", "github", "gitlab",
    "notion", "asana", "clickup", "monday", "trello", "gmail", "mail", "outlook", "calendar",
    "intercom", "hubspot", "salesforce", "zendesk",
]
WRITE_PREFIXES = (
    "send_", "create_", "update_", "delete_", "remove_", "save_", "add_", "schedule_", "post_", "reply_",
    "share_", "unshare_", "merge_", "submit_", "resolve_", "request_", "archive_", "publish_", "upload_",
    "move_", "assign_", "comment_", "invite_", "approve_", "close_", "reopen_", "transition_", "edit_",
)
# Distinctive tool names that identify a tracker write even when the server name is an opaque id.
TRACKER_WRITE_TOOLS = {"save_issue", "save_comment", "save_project", "save_document", "save_milestone",
                       "save_status_update", "save_initiative", "save_release"}


def _servers():
    extra = [s.strip().lower() for s in os.environ.get("PM_EXTERNAL_WRITE_SERVERS", "").split(",") if s.strip()]
    return DEFAULT_SERVERS + extra


def is_external_write(tool_name):
    """Return the matched service name when this MCP tool call is a write to it, else None."""
    m = re.fullmatch(r"mcp__(?P<server>.+?)__(?P<tool>[A-Za-z0-9_]+)", tool_name or "")
    if not m:
        return None
    server, tool = m["server"].lower(), m["tool"].lower()
    if tool in TRACKER_WRITE_TOOLS:
        return "tracker"
    # Tool names are sometimes prefixed with the service (slack_send_message): strip it before matching verbs.
    for svc in _servers():
        if svc in server or tool.startswith(svc + "_"):
            bare = tool[len(svc) + 1:] if tool.startswith(svc + "_") else tool
            if bare.startswith(WRITE_PREFIXES) or tool.startswith(WRITE_PREFIXES):
                return svc
    return None


def main():
    try:
        payload = json.load(sys.stdin)
        target = is_external_write(payload.get("tool_name"))
    except Exception:
        return 0
    if target:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"Write to {target}: needs the owner's approval of the exact content and destination (CLAUDE.md, Approval and Safety).",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
