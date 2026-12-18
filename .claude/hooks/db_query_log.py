#!/usr/bin/env python3
"""PostToolUse hook: append an evidence record for every database query
(example-db, example-audit-db, ...); tool_name identifies the server.

Records the SQL exactly as executed, UTC and local-time (PM_TIMEZONE) timestamps, row count,
truncation flag and error state. Result rows are NEVER stored. The log lives in a
private directory outside the repository:

    ${PM_QUERY_LOG_DIR:-${PM_PRIVATE_RUNS_DIR:-~/pm-private-runs}}/<YYYY-MM-DD local>/queries.jsonl

Solo mode (default): the private directory above. Team mode: set PM_QUERY_LOG_DIR to a
`knowledge/query-log` folder in a PRIVATE repo so every finding's SQL is shared and reviewable.

Directory mode 0700, file mode 0600. The hook never blocks or alters the tool call:
it always exits 0, and logging failures are reported on stderr only.
"""
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

LOCAL_TZ = ZoneInfo(os.environ.get("PM_TIMEZONE", "UTC"))


def _parse_response(resp):
    """Best-effort extraction of row count / truncated / error without keeping rows."""
    info = {"row_count": None, "truncated": None, "error": None, "response_bytes": None}
    text = None
    if isinstance(resp, str):
        text = resp
    elif isinstance(resp, list):  # MCP content blocks
        text = "".join(b.get("text", "") for b in resp if isinstance(b, dict))
    elif isinstance(resp, dict):
        if isinstance(resp.get("content"), list):
            text = "".join(b.get("text", "") for b in resp["content"] if isinstance(b, dict))
            if resp.get("isError"):
                info["error"] = True
        else:
            text = json.dumps(resp)
    if text is None:
        return info
    info["response_bytes"] = len(text.encode())
    try:
        data = json.loads(text)
        # example-db wraps its payload as {"result": "<json string>"}; unwrap (bounded).
        for _ in range(3):
            if isinstance(data, dict) and set(data) == {"result"} and isinstance(data["result"], str):
                data = json.loads(data["result"])
            else:
                break
    except (json.JSONDecodeError, ValueError):
        if info["error"] is None:
            info["error"] = "non-JSON response"
        return info
    if isinstance(data, dict):
        rows = data.get("rows")
        if isinstance(rows, list):
            info["row_count"] = len(rows)
        for key in ("row_count", "rowCount", "count"):
            if info["row_count"] is None and isinstance(data.get(key), int):
                info["row_count"] = data[key]
        if isinstance(data.get("truncated"), bool):
            info["truncated"] = data["truncated"]
        if data.get("error"):
            info["error"] = str(data["error"])[:300]
    elif isinstance(data, list):
        info["row_count"] = len(data)
    if info["error"] is None:
        info["error"] = False
    return info


def build_record(payload, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    tool_input = payload.get("tool_input") or {}
    sql = tool_input.get("sql")
    if not isinstance(sql, str):
        sql = tool_input.get("query")
    record = {
        "logged_at_utc": now.isoformat(timespec="seconds"),
        "logged_at_local": now.astimezone(LOCAL_TZ).isoformat(timespec="seconds"),
        "tool_name": payload.get("tool_name"),
        "session_id": payload.get("session_id"),
        "tool_use_id": payload.get("tool_use_id"),
        "sql": sql,
        "sql_sha256": hashlib.sha256(sql.encode()).hexdigest() if isinstance(sql, str) else None,
        "max_rows": tool_input.get("max_rows"),
    }
    record.update(_parse_response(payload.get("tool_response")))
    return record


def log_path(now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    base = Path(os.environ.get("PM_QUERY_LOG_DIR") or os.environ.get("PM_PRIVATE_RUNS_DIR", "~/pm-private-runs")).expanduser()
    return base / now.astimezone(LOCAL_TZ).strftime("%Y-%m-%d") / "queries.jsonl"


def append(record, path):
    old_umask = os.umask(0o077)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        for d in (path.parent, path.parent.parent):
            os.chmod(d, 0o700)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        os.chmod(path, 0o600)
    finally:
        os.umask(old_umask)


def main():
    try:
        payload = json.load(sys.stdin)
        now = dt.datetime.now(dt.timezone.utc)
        append(build_record(payload, now), log_path(now))
    except Exception as exc:  # never interfere with the tool call
        print(f"db_query_log: not logged ({type(exc).__name__})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
