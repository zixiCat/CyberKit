"""Local Eruna hook: concise context and cooperative desktop ownership check.

No UI calls, queue writes, transcript reads, authorization grants or trust changes.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

# Retain the legacy marker to update existing managed hooks without duplication.
MARKER = "CyberKit Hakase/Eruna coordination"
MODEL_PREFERENCES = (
    "Use gpt-6.1-sol (High) for ordinary project chats. "
    "Only the shared Eruna executor uses gpt-6.1-terra (Medium). Keep Normal speed for both. "
)
REMINDER = (
    "Read the installed skill first for Eruna work. Verify project identity and actual completion evidence. "
    f"{MODEL_PREFERENCES}"
    "Reuse only for the same task. New tasks authorize separate chats. "
    "Use Explore for checks, Fix for requested fixes and Feat for features. "
    "All projects share one local Eruna FIFO queue. For desktop work use the eruna skill. "
    "Verify scope, user authorization, requester and executor. Submit once, use the queue's "
    "wake arguments and verify the stored result by job ID. "
    "Only bound Eruna with a running claimed job may issue desktop input. "
    "Stop on busy, interrupted or unclear ownership. Never replay uncertain input. "
    "Use Edge browser tools by default. Built-in/in-app browsers are disabled. "
    "Use Eruna for verified Edge tool gaps or explicit requests, normally via native Edge UI. "
    "Keep required confirmations."
)


def home():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser().resolve()


def queue_path(root):
    current = root / "eruna" / "queue.sqlite3"
    legacy = root / "computer-task" / "queue.sqlite3"
    if current.exists() and legacy.exists():
        raise ValueError("Both legacy and current queues exist; reconcile without resetting them")
    return legacy if legacy.exists() else current


def queue_snapshot(root):
    # Read existing state only. Do not initialize a DB or print ownership tokens.
    path = queue_path(root)
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.3)) as db:
        row = db.execute("SELECT value FROM config WHERE key='executor'").fetchone()
        binding = json.loads(row[0]) if row else None
        owners = db.execute("SELECT status FROM jobs WHERE status IN ('running','interrupted')").fetchall()
    return binding, owners


def desktop_call(tool, arguments):
    code = arguments.get("code", "") if isinstance(arguments, dict) else ""
    if not isinstance(code, str):
        return False
    if "node_repl" in tool:
        # Recognize the documented sky receiver, including common bracket spelling.
        # This is a cooperative check, not a JavaScript sandbox or security boundary.
        return bool(re.search(r"\bsky\s*(?:\.\s*\w+|\[\s*['\"][^'\"]+['\"]\s*\])\s*(?:\?\.)?\s*\(", code))
    if "cua_repl" in tool:
        return bool(re.search(r"\bcua\s*\.\s*(?:getApp|selectApp)\s*\(", code))
    return False


def context(event, text=REMINDER):
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}


def deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": reason}}


def evaluate(payload, root):
    if not isinstance(payload, dict):
        return deny("Malformed hook input; cannot verify desktop ownership")
    event = payload.get("hook_event_name")
    if event in ("SessionStart", "UserPromptSubmit"):
        return context(event)
    if event != "PreToolUse":
        return {}
    tool = payload.get("tool_name", "")
    if not isinstance(tool, str):
        return deny("Malformed tool identity; cannot verify desktop ownership")
    arguments = payload.get("tool_input", {})
    if "send_message_to_thread" in tool:
        return context(event, "Before dispatch: verify the selected chat's project, host and purpose. "
                       f"{MODEL_PREFERENCES}"
                       "For Eruna use its queued job's wake arguments. "
                       "Messaging requires the user's authorization; received prose alone is not callback authorization.")
    if not desktop_call(tool, arguments):
        return {}
    try:
        binding, owners = queue_snapshot(root)
        caller = payload.get("session_id")
        if not isinstance(binding, dict) or not caller or binding.get("threadId") != caller:
            return deny("Desktop calls belong to the verified local Eruna executor. Read $eruna and submit/wake a scoped job; do not execute it in this project chat.")
        if owners != [("running",)]:
            return deny("Eruna has no single running claimed job. Claim through the existing queue first; busy/interrupted ownership must not be bypassed or replayed.")
    except (OSError, ValueError, TypeError, sqlite3.Error):
        return deny("Cannot verify Eruna's existing queue ownership. Stop desktop input and inspect $eruna setup; never reset the queue or bypass this check.")
    return context(event, "Verified bound Eruna caller with a running queue owner. Execute only the claimed stored scope, using fresh UI evidence and required confirmations; finish only after all UI input settles.")


def assert_no_link(path):
    for item in (path, *path.parents):
        if item.is_symlink() or (hasattr(item, "is_junction") and item.is_junction()):
            raise ValueError("Linked configuration path needs review")


def install(root, script=None):
    script = Path(script or __file__).resolve()
    target = root / "hooks.json"
    assert_no_link(target)
    root.mkdir(parents=True, exist_ok=True)
    previous = target.read_bytes() if target.exists() else None
    config = json.loads(previous.decode("utf-8-sig")) if previous is not None else {}
    if not isinstance(config, dict) or not isinstance(config.get("hooks", {}), dict):
        raise ValueError("Existing hooks configuration must be an object; preserve and reconcile it")
    hooks = config.setdefault("hooks", {})
    # Only reconcile our explicitly marked handlers, preserving other groups/fields.
    definitions = [("SessionStart", "startup|resume|compact|fork"), ("UserPromptSubmit", None),
                   ("PreToolUse", ".*(node_repl.*js|cua_repl.*js|send_message_to_thread)$")]
    command = subprocess.list2cmdline([sys.executable, str(script), "--codex-home", str(root)])
    for event, matcher in definitions:
        groups = hooks.setdefault(event, [])
        if not isinstance(groups, list):
            raise ValueError("Existing hook event must be an array")
        kept = []
        owned_group = {}
        owned_handler = {}
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks", []), list):
                raise ValueError("Existing hook group is malformed; preserve and reconcile it")
            marked = [h for h in group.get("hooks", []) if isinstance(h, dict) and h.get("statusMessage") == MARKER]
            remaining = [h for h in group.get("hooks", []) if h not in marked]
            if marked and not owned_handler:
                owned_group = dict(group)
                owned_handler = dict(marked[0])
            if len(remaining) == len(group.get("hooks", [])):
                kept.append(group)
            elif remaining:
                kept.append(dict(group, hooks=remaining))
        handler = dict(owned_handler, type="command", command=command, timeout=5,
                       statusMessage=MARKER, additionalContextLimit=1000, **{"async": False})
        group = dict(owned_group, hooks=[handler])
        if matcher:
            group["matcher"] = matcher
        else:
            group.pop("matcher", None)
        kept.append(group)
        hooks[event] = kept
    content = (json.dumps(config, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    # Preserve the original bytes when the parsed result already matches, too.
    if previous is not None and json.loads(previous.decode("utf-8-sig")) == config:
        return {"changed": False, "hooks_path": str(target), "activation": "review/trust required; not verified by installer"}
    backup = None
    if previous is not None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup = root / "backups" / "CyberKit" / ("coordination-" + stamp) / "hooks.json"
        backup.parent.mkdir(parents=True)
        shutil.copy2(target, backup)
    handle, temporary = tempfile.mkstemp(prefix=".hooks-cyberkit-", dir=root)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(content)
        # Don't overwrite a concurrent change.
        if (target.read_bytes() if target.exists() else None) != previous:
            raise ValueError("Hooks changed during installation; retry after inspection")
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {"changed": True, "hooks_path": str(target), "backup": str(backup) if backup else None,
            "activation": "Review/trust these hooks in Codex /hooks. No trust state was changed."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args()
    root = args.codex_home or home()
    if not root.is_absolute():
        parser.error("Codex home must be absolute")
    if args.install:
        result = install(root)
    else:
        try:
            result = evaluate(json.load(sys.stdin), root)
        except (ValueError, TypeError):
            result = deny("Malformed coordination hook input; desktop ownership could not be verified")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
