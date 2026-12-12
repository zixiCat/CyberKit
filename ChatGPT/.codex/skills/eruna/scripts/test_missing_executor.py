"""Missing-binding recovery against isolated app metadata and queue fixtures only."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from computer_queue import Queue, parser

SCRIPT = Path(__file__).with_name("computer_queue.py")


class MissingExecutorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="eruna-missing-test-")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.state = self.home / "eruna"
        self.metadata = self.home / "state_5.sqlite"
        with closing(Queue(self.state)):
            pass
        self.sql("INSERT INTO config VALUES ('executor', ?)",
                 (json.dumps({"threadId": "old-executor", "hostId": "local"}, indent=2),))
        self.sql("INSERT INTO config VALUES ('unrelated', 'preserved')")
        self.sql("CREATE TABLE unrelated(data TEXT)")
        self.sql("INSERT INTO unrelated VALUES ('keep this too')")
        with closing(sqlite3.connect(self.metadata)) as db, db:
            db.execute("CREATE TABLE threads(id TEXT PRIMARY KEY, archived INTEGER, archived_at INTEGER)")
            db.execute("INSERT INTO threads VALUES ('new-executor', 0, NULL)")

    def sql(self, statement, parameters=(), metadata=False):
        path = self.metadata if metadata else self.state / "queue.sqlite3"
        with closing(sqlite3.connect(path)) as db, db:
            return db.execute(statement, parameters).fetchall()

    def args(self, **changes):
        values = {"previous_executor": "old-executor", "executor": "new-executor", "host": "local",
                  "metadata_db": str(self.metadata), "operation_id": "fixture-recovery",
                  "native_evidence": "Fixture: complete native active/archived local discovery; old ID absent; replacement ready"}
        values.update(changes)
        args = ["replace-missing", "--confirm-native-absence"]
        for key, value in values.items():
            args.extend(["--" + key.replace("_", "-"), value])
        return args

    def call(self, *args, ok=True, state=None):
        result = subprocess.run([sys.executable, str(SCRIPT), "--state-dir", str(state or self.state), *args],
                                env={**os.environ, "CODEX_HOME": str(self.home)},
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        return json.loads(result.stdout if ok else result.stderr)

    def snapshot(self):
        return (self.sql("SELECT * FROM config ORDER BY key"),
                self.sql("SELECT * FROM jobs ORDER BY seq"),
                self.sql("SELECT * FROM sqlite_sequence"),
                self.sql("SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"))

    def reject(self, *args):
        before = self.snapshot()
        error = self.call(*(args or self.args()), ok=False)
        self.assertEqual(self.snapshot(), before)
        return error["error"]

    def add_job(self, status):
        self.sql("INSERT INTO jobs(id,payload,status,token,created,updated,result,note) VALUES (?,?,?,?,?,?,?,?)",
                 (status, "private payload", status, "private token", "created", "updated", "private result", "private note"))

    def test_preserves_every_job_schema_sequence_unrelated_config_and_metadata(self):
        for status in ("completed", "blocked", "failed", "cancelled"):
            self.add_job(status)
        before = self.snapshot()
        metadata = self.metadata.read_bytes()
        result = self.call(*self.args())
        self.assertFalse(result["already_applied"])
        self.assertEqual(result["executor"], {"threadId": "new-executor", "hostId": "local"})
        self.assertEqual(self.snapshot()[1:], before[1:])
        self.assertEqual(self.sql("SELECT value FROM config WHERE key='unrelated'"), [("preserved",)])
        self.assertEqual(self.sql("SELECT * FROM unrelated"), [("keep this too",)])
        self.assertEqual(self.metadata.read_bytes(), metadata)
        audit_text = self.sql("SELECT value FROM config WHERE key=?", (result["audit_config_key"],))[0][0]
        audit = json.loads(audit_text)
        self.assertEqual(audit["request"]["previous_executor"]["threadId"], "old-executor")
        self.assertEqual(audit["job_status_counts"], dict.fromkeys(("completed", "blocked", "failed", "cancelled"), 1))
        self.assertNotIn("private", audit_text)
        self.call("claim", "--executor", "old-executor", "--host", "local", ok=False)
        self.assertEqual(self.call("claim", "--executor", "new-executor", "--host", "local")["reason"], "empty")

    def test_exact_retry_is_idempotent(self):
        self.call(*self.args())
        queue_bytes = (self.state / "queue.sqlite3").read_bytes()
        before = self.snapshot()
        self.assertTrue(self.call(*self.args())["already_applied"])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((self.state / "queue.sqlite3").read_bytes(), queue_bytes)

    def test_all_outstanding_and_unknown_statuses_reject_without_changes(self):
        for status in ("queued", "running", "interrupted", "unknown"):
            with self.subTest(status=status):
                self.add_job(status)
                self.assertIn("outstanding", self.reject())
                self.sql("DELETE FROM jobs WHERE id=?", (status,))

    def test_retry_with_new_outstanding_work_rejects(self):
        self.call(*self.args())
        self.add_job("queued")
        self.assertIn("outstanding", self.reject())

    def test_wrong_previous_host_or_replacement_rejects(self):
        for changes in ({"previous_executor": "other"}, {"host": "remote"}, {"executor": "old-executor"}):
            with self.subTest(changes=changes):
                self.reject(*self.args(**changes))
        self.sql("UPDATE config SET value=? WHERE key='executor'",
                 (json.dumps({"threadId": "old-executor", "hostId": "other"}),))
        self.reject()

    def test_binding_with_extra_fields_is_not_an_exact_match(self):
        self.sql("UPDATE config SET value=? WHERE key='executor'",
                 (json.dumps({"threadId": "old-executor", "hostId": "local", "extra": True}),))
        self.reject()

    def test_unbound_queue_uses_init_instead(self):
        self.sql("DELETE FROM config WHERE key='executor'")
        self.assertIn("unbound", self.reject())

    def test_new_unbound_init_rejects_outstanding_or_unknown_work(self):
        self.sql("DELETE FROM config WHERE key='executor'")
        for status in ("queued", "running", "interrupted", "unknown"):
            with self.subTest(status=status):
                self.add_job(status)
                before = self.snapshot()
                self.call("init", "--executor", "new-executor", "--host", "local", ok=False)
                self.assertEqual(self.snapshot(), before)
                self.sql("DELETE FROM jobs WHERE id=?", (status,))

    def test_new_unbound_init_accepts_terminal_history_and_repeats(self):
        self.sql("DELETE FROM config WHERE key='executor'")
        for status in ("completed", "blocked", "failed", "cancelled"):
            self.add_job(status)
        history = self.snapshot()[1:]
        expected = {"threadId": "new-executor", "hostId": "local"}
        self.assertEqual(self.call("init", "--executor", "new-executor", "--host", "local")["executor"], expected)
        self.assertEqual(self.snapshot()[1:], history)
        self.add_job("running")
        before = self.snapshot()
        self.assertEqual(self.call("init", "--executor", "new-executor", "--host", "local")["executor"], expected)
        self.assertEqual(self.snapshot(), before)  # Same-binding reuse never releases outstanding work.

    def test_old_active_or_archived_metadata_is_not_missing(self):
        for archived in (0, 1):
            with self.subTest(archived=archived):
                self.sql("INSERT INTO threads VALUES ('old-executor', ?, NULL)", (archived,), metadata=True)
                self.assertIn("not confirmed missing", self.reject())
                self.sql("DELETE FROM threads WHERE id='old-executor'", metadata=True)

    def test_replacement_missing_or_archived_or_inconsistent_rejects(self):
        for archived, archived_at in ((1, None), (0, 123), (None, None)):
            with self.subTest(archived=archived, archived_at=archived_at):
                self.sql("UPDATE threads SET archived=?,archived_at=?", (archived, archived_at), metadata=True)
                self.reject()
        self.sql("DELETE FROM threads", metadata=True)
        self.reject()

    def test_missing_native_assertion_or_empty_evidence_rejects(self):
        self.reject(*[arg for arg in self.args() if arg != "--confirm-native-absence"])
        self.reject(*self.args(native_evidence=" "))
        self.reject(*self.args(native_evidence="x" * 2001))
        self.reject(*self.args(operation_id=" "))
        self.reject(*self.args(operation_id="unsafe/key"))

    def test_operation_id_cannot_be_reused_with_different_request_or_binding(self):
        self.call(*self.args())
        self.reject(*self.args(native_evidence="Different discovery summary"))
        self.reject(*self.args(operation_id="new-operation"))
        self.sql("UPDATE config SET value=? WHERE key='executor'",
                 (json.dumps({"threadId": "old-executor", "hostId": "local"}),))
        self.reject()

    def test_failed_audit_insert_rolls_back_binding(self):
        self.sql("""CREATE TRIGGER fail_audit BEFORE INSERT ON config
                    WHEN NEW.key LIKE 'missing-executor-recovery:%'
                    BEGIN SELECT RAISE(ABORT, 'fixture audit failure'); END""")
        self.assertIn("fixture audit failure", self.reject())

    def test_missing_database_or_unsupported_metadata_schema_rejects(self):
        self.reject(*self.args(metadata_db=str(self.home / "state_99.sqlite")))
        self.assertFalse((self.home / "state_99.sqlite").exists())
        self.sql("DROP TABLE threads", metadata=True)
        self.sql("CREATE TABLE threads(id TEXT)", metadata=True)
        self.reject()

    def test_unverified_paths_reject(self):
        self.reject(*self.args(metadata_db="state_5.sqlite"))
        other = self.home / "other"
        other.mkdir()
        (other / "state_5.sqlite").write_bytes(self.metadata.read_bytes())
        self.reject(*self.args(metadata_db=str(other / "state_5.sqlite")))
        wrong_name = self.home / "unverified.sqlite"
        wrong_name.write_bytes(self.metadata.read_bytes())
        self.reject(*self.args(metadata_db=str(wrong_name)))

    def test_missing_queue_is_not_created(self):
        missing = self.home / "missing" / "eruna"
        self.call(*self.args(), state=missing, ok=False)
        self.assertFalse(missing.exists())

    def test_recovery_does_not_bootstrap_missing_schema(self):
        self.sql("DROP TABLE config")
        before = (self.state / "queue.sqlite3").read_bytes()
        self.call(*self.args(), ok=False)
        self.assertEqual((self.state / "queue.sqlite3").read_bytes(), before)
        self.assertEqual(self.sql("SELECT name FROM sqlite_master WHERE name='config'"), [])

    def test_conflicting_current_and_legacy_queues_reject(self):
        legacy = self.home / "computer-task"
        legacy.mkdir()
        (legacy / "queue.sqlite3").write_bytes((self.state / "queue.sqlite3").read_bytes())
        self.reject()

    def test_legacy_queue_is_reused_in_place(self):
        legacy = self.home / "computer-task"
        self.state.rename(legacy)
        self.state = legacy
        self.call(*self.args())
        self.assertFalse((self.home / "eruna").exists())

    def test_concurrent_same_operation_has_one_commit(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.call(*self.args()), range(4)))
        self.assertEqual(sum(not result["already_applied"] for result in results), 1)
        self.assertEqual(len(self.sql("SELECT key FROM config WHERE key LIKE 'missing-executor-recovery:%'")), 1)

    def test_concurrent_competing_replacements_cannot_overwrite_winner(self):
        self.sql("INSERT INTO threads VALUES ('other-executor', 0, NULL)", metadata=True)

        def attempt(executor):
            with closing(Queue(self.state, existing=True)) as queue:
                args = parser().parse_args(self.args(executor=executor, operation_id=executor))
                try:
                    return queue.run(args)
                except ValueError as error:
                    return {"error": str(error)}

        with patch.dict(os.environ, {"CODEX_HOME": str(self.home)}):
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(attempt, ("new-executor", "other-executor")))
        winners = [result for result in results if "executor" in result]
        self.assertEqual(len(winners), 1)
        self.assertEqual(self.call("status")["executor"], winners[0]["executor"])
        self.assertEqual(len(self.sql("SELECT key FROM config WHERE key LIKE 'missing-executor-recovery:%'")), 1)

    def test_queue_is_checked_after_obtaining_writer_lock(self):
        # Trace proves recovery reached BEGIN IMMEDIATE while the writer held it.
        from threading import Event
        attempting = Event()

        def attempt():
            with closing(Queue(self.state, existing=True)) as queue:
                queue.db.set_trace_callback(lambda sql: attempting.set() if sql == "BEGIN IMMEDIATE" else None)
                args = parser().parse_args(self.args())
                try:
                    queue.run(args)
                except ValueError as error:
                    return str(error)
                self.fail("recovery must observe the newly committed job")

        with closing(sqlite3.connect(self.state / "queue.sqlite3")) as db:
            db.execute("BEGIN IMMEDIATE")
            with patch.dict(os.environ, {"CODEX_HOME": str(self.home)}):
                with ThreadPoolExecutor(max_workers=1) as pool:
                    future = pool.submit(attempt)
                    try:
                        self.assertTrue(attempting.wait(5), "recovery did not attempt writer lock")
                        self.assertFalse(future.done())
                        db.execute("INSERT INTO jobs(id,payload,status,created,updated) VALUES ('racing','{}','queued','t','t')")
                    finally:
                        db.commit()
                    self.assertIn("outstanding", future.result())
        self.assertEqual(self.call("status")["executor"]["threadId"], "old-executor")


if __name__ == "__main__":
    unittest.main()
