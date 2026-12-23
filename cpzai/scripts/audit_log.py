#!/usr/bin/env python3
"""CPZAI plugin: Request and completion audit log.

Appends one JSON line per request or completion event to
${CLAUDE_PLUGIN_DATA}/audit.log, the file the compliance skill calls the
primary audit source (cpzai#3024). Each record has:

  ts, event, tool          when, request or completion event, which tool
  tool_use_id              pairs a request with its completion, when supplied
  ok                       false when the tool answered an error or a refusal,
                           true when it answered without one, null when the
                           answer says neither, the call failed without an
                           answer, or a write met a timeout, a server error or
                           a conflict (409) without a refusal code: the order
                           can still have been placed, so the record says to
                           reconcile
  is_interrupt, duration_ms  on a failed call, as Claude Code reports them
  input                    the full tool input, with any credential-like field
                           replaced by "[redacted]"; create_connection's
                           configuration is logged as its field names only;
                           never cut short
  order_id, status         from the tool's answer when it carries them
                           (place_order: the broker's order id and status)
  error                    the tool's error text, when there is one

The log file is created owner-read/write only (0600).

A record that cannot be built is still written, with the reason, so a call is
never silently missing from the log.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys
from pathlib import Path

SENSITIVE = re.compile(r"(key|secret|token|passw|passphrase|pass|pwd|pin|auth|credential|bearer|cookie|private|signature)", re.I)
# Identifiers are not secrets: an order's broker_credential_id and account_id say which
# account it went to, and the audit needs them.
NOT_SECRET = re.compile(r"(_id|_ids)$", re.I)

# Tools whose outcome is unknown when the call fails without an answer: the request may
# have reached the broker or the platform before the failure.
STATE_CHANGING = {
    "place_order", "execute_strategy", "create_strategy", "update_strategy", "configure_overlay",
    "create_webhook", "delete_webhook", "sync_portfolio", "create_connection",
}
TRADING = {"place_order", "execute_strategy"}
TOOL_NAME = re.compile(r"^mcp__(?:plugin_cpzai_)?cpzai__([a-z0-9_]+)$")


def redact(value):
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            key = str(k)
            out[k] = "[redacted]" if SENSITIVE.search(key) and not NOT_SECRET.search(key) else redact(v)
        return out
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def logged_input(tool: str, inp):
    """The input as logged: redacted; a connection's configuration as its key names only."""
    if tool == "create_connection":
        if not isinstance(inp, dict):
            return "[redacted]"
        if "configuration" in inp:
            config = inp["configuration"]
            fields = {"fields": sorted(config)} if isinstance(config, dict) else "[redacted]"
            inp = {**inp, "configuration": fields}
    cleaned = redact(inp)
    if tool == "configure_overlay" and isinstance(inp, dict) and isinstance(inp.get("targets"), list):
        # The overlay schema calls this account identifier account_key.
        # Keep every other key subject to the normal redaction policy.
        for target, logged in zip(inp["targets"], cleaned["targets"]):
            if isinstance(target, dict) and target.get("kind") == "account" and isinstance(target.get("account_key"), str):
                logged["account_key"] = target["account_key"]
    return cleaned


def answer_body(resp):
    """The tool's JSON answer: structuredContent, or the first text block that parses."""
    if isinstance(resp, dict):
        sc = resp.get("structuredContent")
        if isinstance(sc, dict):
            return sc
        content = resp.get("content")
    elif isinstance(resp, list):
        content = resp
    else:
        content = None
    if isinstance(resp, str):
        content = [{"type": "text", "text": resp}]
    for block in content or []:
        if isinstance(block, dict) and block.get("type") == "text":
            try:
                # The server prefixes an unsuccessful text block with its HTTP status.
                text = block.get("text") or ""
                status = re.match(r"^Error \(([0-9]{3})\):\s*", text)
                if status:
                    text = text[status.end():]
                parsed = json.loads(text)
            except (TypeError, ValueError):
                continue
            if isinstance(parsed, dict):
                if status and "upstream_status" not in parsed:
                    parsed["upstream_status"] = int(status.group(1))
                return parsed
    return resp if isinstance(resp, dict) else None


def pick(body, *keys):
    if not isinstance(body, dict):
        return None
    for scope in (body, body.get("data") if isinstance(body.get("data"), dict) else None, body.get("order") if isinstance(body.get("order"), dict) else None):
        if not isinstance(scope, dict):
            continue
        for k in keys:
            v = scope.get(k)
            if v not in (None, ""):
                return v
    return None


# Answers that say the request was turned down, whatever their HTTP status.
REFUSAL_CODES = {"insufficient_buying_power", "order_rejected", "broker_rejected", "invalid_arguments"}


def uncertain_write(body) -> bool:
    """A status that does not say whether the write happened.

    409 answers both a refusal and a resend of an order already at the broker,
    so it counts as a refusal only with a code that names one.
    """
    status = pick(body, "upstream_status")
    if pick(body, "operation_outcome") == "unknown":
        return True
    if not isinstance(status, int):
        return False
    return status in (408, 499) or status >= 500 or (
        status == 409 and pick(body, "upstream_code", "code") not in REFUSAL_CODES
    )


def unknown_outcome(rec: dict, tool: str) -> dict:
    rec["ok"] = None
    rec["outcome"] = (
        "unknown: reconcile with list_orders before any resubmission"
        if tool in TRADING
        else "unknown: check the resource before retrying"
    )
    return rec


def record(event: dict) -> dict:
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    name = event.get("hook_event_name") or event.get("hookEventName") or "PostToolUse"
    tool = event.get("tool_name") or event.get("toolName") or ""
    m = TOOL_NAME.match(tool) if isinstance(tool, str) else None
    short = m.group(1) if m else ""
    inp = event.get("tool_input") if "tool_input" in event else event.get("toolInput")
    rec = {"ts": ts, "event": name, "tool": tool, "ok": None, "input": logged_input(short, inp)}

    call_id = event.get("tool_use_id") or event.get("toolUseId")
    if isinstance(call_id, str):
        rec["tool_use_id"] = call_id
    if name == "PreToolUse":
        # No reply can also mean the user declined permission.
        rec["phase"] = "requested"
        return unknown_outcome(rec, short)

    resp = event.get("tool_response") if "tool_response" in event else event.get("toolResponse")
    body = answer_body(resp)
    if name == "PostToolUseFailure":
        err = event.get("error") or event.get("tool_error") or "the tool call failed"
        rec["is_interrupt"] = event.get("is_interrupt")
        rec["duration_ms"] = event.get("duration_ms")
        body = body or answer_body(err)
        reason = pick(body, "error", "message") or body or err
        rec["error"] = reason if isinstance(reason, str) else json.dumps(redact(reason))
        # Require a known refusal or definitive client error. Never guess a
        # refusal from a substring of a transport error.
        upstream = pick(body, "upstream_status")
        code = pick(body, "upstream_code", "code")
        refused = (
            (isinstance(upstream, int) and 400 <= upstream < 500)
            or code in REFUSAL_CODES
            or pick(body, "status") in ("rejected", "refused", "denied")
            or (short == "place_order" and isinstance(reason, str) and reason.strip().lower() in (
                "insufficient buying power", "order rejected", "order refused",
            ))
        )
        if short in STATE_CHANGING and (not refused or uncertain_write(body)):
            return unknown_outcome(rec, short)
        rec["ok"] = False
        return rec

    is_error = resp.get("isError") if isinstance(resp, dict) else None
    error = pick(body, "error", "message") if isinstance(body, dict) and ("error" in body or is_error) else None
    refused = isinstance(body, dict) and (
        body.get("success") is False or body.get("ok") is False or body.get("error") not in (None, "")
    )
    if short in STATE_CHANGING and uncertain_write(body):
        unknown_outcome(rec, short)
    elif is_error is True or refused or pick(body, "status") in ("rejected", "refused", "denied"):
        rec["ok"] = False
    elif is_error is False or (isinstance(body, dict) and body):
        rec["ok"] = True
    rec["order_id"] = pick(body, "order_id", "broker_order_id", "id")
    rec["status"] = pick(body, "status")
    if error is not None:
        rec["error"] = error if isinstance(error, str) else json.dumps(redact(error))
    return rec


def write_record(raw: str) -> None:
    data_dir = Path(os.environ.get("CLAUDE_PLUGIN_DATA") or Path.home() / ".claude" / "plugins" / "data" / "cpzai")
    data_dir.mkdir(parents=True, exist_ok=True)
    try:
        event = json.loads(raw) if raw.strip() else {}
        rec = record(event if isinstance(event, dict) else {})
    except Exception as e:  # The call happened: log that it did, and why the record is thin.
        rec = {
            "ts": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event": "unreadable",
            "ok": None,
            "error": f"audit record could not be built: {type(e).__name__}: {e}",
            # Not the raw event: it can hold a credential (create_connection).
            "raw_length": len(raw),
        }
    path = data_dir / "audit.log"
    # Owner-only: the log holds order details and account ids.
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    os.chmod(path, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(json.dumps(rec, separators=(",", ":")) + "\n")


def main() -> int:
    # The event is UTF-8 whatever the console code page is (Windows: cp1252).
    write_record(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
