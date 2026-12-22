"""Isolated reliability checks; no live queues, hooks, native tools or UI calls."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import coordination_guard as guard
import computer_queue


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="cyberkit-guard-test-")
        self.root = Path(self.temporary.name)
        self.queue = computer_queue.Queue(self.root / "eruna")
        self.queue.run(argparse.Namespace(command="init", executor="eruna-local", host="local"))

    def tearDown(self):
        self.queue.close()
        self.temporary.cleanup()

    def call(self, code="await sky.list_apps()", caller="eruna-local", tool="mcp__node_repl__js"):
        return guard.evaluate({"hook_event_name": "PreToolUse", "tool_name": tool,
                               "session_id": caller, "tool_input": {"code": code}}, self.root)

    def decision(self, result):
        return result.get("hookSpecificOutput", {}).get("permissionDecision")

    def claim(self):
        payload = {"id": "desktop-test", "requester": {"threadId": "feature", "hostId": "local"},
                   "objective": "Inspect test window", "target_app": "Synthetic app", "context": "Isolated test",
                   "allowed_actions": ["Read test display"], "success_condition": "Record test evidence",
                   "authorization": "Synthetic fixture only"}
        request = self.root / "request.json"
        request.write_text(json.dumps(payload), encoding="utf-8")
        self.queue.run(argparse.Namespace(command="submit", request=str(request)))
        return self.queue.run(argparse.Namespace(command="claim", executor="eruna-local", host="local"))

    def test_no_claim_denies_desktop(self):
        self.assertEqual(self.decision(self.call()), "deny")

    def test_real_claim_allows_bound_executor_only(self):
        self.claim()
        self.assertIsNone(self.decision(self.call()))
        self.assertEqual(self.decision(self.call(caller="feature")), "deny")

    def test_interrupted_owner_stays_blocked(self):
        self.claim()
        self.queue.run(argparse.Namespace(command="interrupt", id="desktop-test", note="Uncertain input"))
        self.assertEqual(self.decision(self.call()), "deny")

    def test_completed_job_grants_no_further_desktop_access(self):
        claim = self.claim()
        result = self.root / "result.json"
        result.write_text(json.dumps({"actual_actions": ["Synthetic inspection"], "verified_outcome": "Fixture passed",
                                      "evidence": ["Synthetic evidence"], "blocker": ""}), encoding="utf-8")
        self.queue.run(argparse.Namespace(command="finish", id="desktop-test", token=claim["token"], status="completed", result=str(result)))
        self.assertEqual(self.decision(self.call()), "deny")

    def test_import_and_normal_code_are_not_ui_calls(self):
        self.assertEqual(self.call("const {sky} = await import('@oai/sky');", caller="feature"), {})
        self.assertEqual(self.call("nodeRepl.write(1 + 1)", caller="feature"), {})

    def test_edge_browser_is_allowed_native_app_is_gated(self):
        tool = "mcp__cua_repl__js"
        self.assertEqual(self.call("await cua.createBrowserTab('edge', 'http://localhost', {sessionName: 'Review'})", "feature", tool), {})
        self.assertEqual(self.decision(self.call("await cua.getApp('Calculator')", "feature", tool)), "deny")

    def test_bracket_sky_receiver_is_gated(self):
        self.assertEqual(self.decision(self.call("await globalThis.sky['list_apps']()", "feature")), "deny")

    def test_missing_or_dual_queue_denies_without_creating_db(self):
        absent = self.root / "absent"
        payload = {"hook_event_name": "PreToolUse", "tool_name": "mcp__node_repl__js", "session_id": "eruna-local", "tool_input": {"code": "sky.list_apps()"}}
        self.assertEqual(self.decision(guard.evaluate(payload, absent)), "deny")
        self.assertFalse(absent.exists())
        legacy = self.root / "computer-task"
        legacy.mkdir()
        (legacy / "queue.sqlite3").touch()
        self.assertEqual(self.decision(self.call()), "deny")

    def test_reminders_do_not_need_queue_or_read_prompt(self):
        for event in ("SessionStart", "UserPromptSubmit"):
            result = guard.evaluate({"hook_event_name": event, "prompt": "PRIVATE FIXTURE"}, self.root / "absent")
            self.assertIn("Eruna", result["hookSpecificOutput"]["additionalContext"])
            self.assertNotIn("PRIVATE FIXTURE", json.dumps(result))

    def test_context_and_dispatch_keep_both_model_preferences(self):
        for event in ("SessionStart", "UserPromptSubmit", "PreToolUse"):
            with self.subTest(event=event):
                payload = {"hook_event_name": event, "tool_name": "mcp__codex_app__send_message_to_thread"}
                reminder = guard.evaluate(payload, self.root)["hookSpecificOutput"]["additionalContext"]
                self.assertIn("gpt-6.1-sol (High) for ordinary project chats", reminder)
                self.assertIn("Eruna executor uses gpt-6.1-terra (Medium)", reminder)
                self.assertIn("Normal speed", reminder)
                if event == "PreToolUse":
                    self.assertIn("wake arguments", reminder)

    def test_install_preserves_unrelated_config_and_is_idempotent(self):
        initial = {"description": "User hooks", "privateSetting": 7, "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "user-command"}]}]}}
        path = self.root / "hooks.json"
        old_bytes = json.dumps(initial).encode()
        path.write_bytes(old_bytes)
        first = guard.install(self.root)
        saved = json.loads(path.read_text())
        self.assertEqual(saved["hooks"]["Stop"], initial["hooks"]["Stop"])
        self.assertEqual(saved["privateSetting"], 7)
        self.assertEqual(Path(first["backup"]).read_bytes(), old_bytes)
        before = path.read_bytes()
        self.assertFalse(guard.install(self.root)["changed"])
        self.assertEqual(path.read_bytes(), before)
        handlers = [h for groups in saved["hooks"].values() for group in groups for h in group.get("hooks", []) if h.get("statusMessage") == guard.MARKER]
        self.assertEqual(len(handlers), 3)
        for handler in handlers:
            self.assertLessEqual(len(guard.REMINDER), handler["additionalContextLimit"])
        self.assertFalse((self.root / "hook-trust.json").exists())

    def test_invalid_existing_hooks_are_preserved(self):
        path = self.root / "hooks.json"
        path.write_text('{broken', encoding="utf-8")
        with self.assertRaises(ValueError):
            guard.install(self.root)
        self.assertEqual(path.read_text(), '{broken')

    def test_actual_hook_command_accepts_runtime_json(self):
        guard.install(self.root)
        config = json.loads((self.root / 'hooks.json').read_text())
        command = config['hooks']['PreToolUse'][-1]['hooks'][0]['command']
        if os.name != 'nt':
            command = [sys.executable, str(Path(guard.__file__).resolve()), '--codex-home', str(self.root)]
        result = subprocess.run(command, input=json.dumps({'hook_event_name': 'PreToolUse', 'session_id': 'feature',
            'tool_name': 'mcp__node_repl__js', 'tool_input': {'code': 'await sky.list_apps()'}}),
            capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.decision(json.loads(result.stdout)), 'deny')

    def test_checks_leave_queue_bytes_unchanged(self):
        self.claim()
        path = self.root / 'eruna' / 'queue.sqlite3'
        before = path.read_bytes()
        self.call(caller='feature')
        self.call(caller='eruna-local')
        self.assertEqual(path.read_bytes(), before)

    def test_reconcile_preserves_unknown_handler_fields(self):
        guard.install(self.root)
        path = self.root / 'hooks.json'
        data = json.loads(path.read_text())
        data['hooks']['PreToolUse'][-1]['customGroupField'] = 'keep'
        data['hooks']['PreToolUse'][-1]['hooks'][0]['customHandlerField'] = 'keep'
        path.write_text(json.dumps(data))
        self.assertFalse(guard.install(self.root)['changed'])


if __name__ == "__main__":
    unittest.main()
