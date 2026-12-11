# Hakase and Eruna reliability

Every project uses this computer's shared Eruna executor and queue. A copied title or chat message is not proof of identity, ownership, authorization or completion. Read the installed skills when their workflow applies; keep actual project bindings and queue records local.

## Local guard setup

During explicit Eruna/computer setup or a reliability update, resolve the current computer's Codex home, verified skill directory and working bundled Python. After installing the skill, run:

```text
<verified-python> <installed-eruna>/scripts/coordination_guard.py --codex-home <resolved-CODEX_HOME> --install
```

The helper adds three marked handlers to that computer's user `hooks.json`: context at SessionStart (including compaction), context at UserPromptSubmit, and checks/context at PreToolUse. It preserves unrelated hook definitions and top-level fields, backs up replaced configuration locally, uses this computer's actual interpreter/skill paths and makes no changes on an identical repeat installation. It never grants hook trust, reads transcripts or sends data outside the computer. It does not modify queue ownership or schedule background jobs.

Check the current runtime supports hooks and that they are enabled. New or changed non-managed hooks need review/trust in Codex's `/hooks` interface; configuration alone does not prove activation. Complete the helper steps first, then report that exact pending review action if trust cannot be completed through available supported tools. Never bypass trust or edit its private records. Ordinary desktop jobs do not reinstall hooks as a side effect. Full Windows setup should provision these helpers during the Eruna bare-setup workflow; pet-only installation leaves hooks untouched.

## What the guard checks

- For recognizable documented `sky.method(...)` desktop calls in node_repl, including `sky['method'](...)`, and native `cua.getApp(...)` selection, it reads the existing queue with SQLite read-only mode. The hook's runtime-supplied `session_id` must match the queue's bound executor, and there must be exactly one running claimed job. Project chats, missing state, an idle queue, an interrupted owner, conflicting legacy/current queues or unreadable state receive an explicit denial before that supported call runs.
- Importing `@oai/sky` for a setup check, ordinary Node scripts and Edge browser-tool navigation are not blocked by that test. GPT's built-in/in-app browsers are disabled by user preference. Use Edge tools in the requesting chat; if they cannot meet the task, hand off scoped native Edge UI work through the shared Eruna queue. Keep the browser routing rules and native desktop queue workflow intact.
- Native cross-chat sends receive a concise coordination reminder: verify project/host/purpose, use the Eruna queue's wake arguments and selected model/reasoning, and do not infer callback authorization from a received message.
- Context reminders refresh the Hakase/Eruna responsibilities before user turns and when a chat starts/resumes or is compacted. They do not automatically read the full skills or replace them.

This is a cooperative guardrail, not an OS lock, sandbox, human-authorization validator or complete JavaScript parser. Aliased receivers, opaque wrappers, external automation and tool paths outside the matcher may escape detection. Hook failures, disabled/untrusted hooks or unsupported runtime paths may also prevent enforcement. A successful check does not grant permission beyond the claimed stored request or bypass computer-use confirmations. Do not claim that all desktop access is technically fenced or that queued work is guaranteed to execute in the background.

## Verify without moving the desktop

```text
<verified-python> -m unittest discover -s <installed-eruna>/scripts -p "test_*.py"
```

The tests create their own temporary queues/configuration. They cover claimed ownership, wrong caller, interrupted/completed jobs, missing/conflicting queue state, ordinary scripts/browser access and hook installation preservation/idempotency. They do not import the UI runtime, submit live jobs, access a live desktop or establish that Codex has trusted and run the hooks. Verify live activation separately through Codex's hook review/status UI; perform an actual desktop smoke test only when the user requests a scoped job.
