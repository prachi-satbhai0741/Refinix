"""AF-013 checks: approval binding, and a final write that survives a restart.

The interesting cases are the ones that used to be impossible to test, because
the failure only appeared when the process stopped at exactly the wrong moment.
A durable write record makes them ordinary: a "crash" here is simply not
calling `_run_operation`, and a "restart" is constructing a second
`Coordinator` over the same database.

Standard library only. No model, no worker, no network.
"""

from __future__ import annotations

import json
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.coordinator import code_service, db, policy, repo
from backend.coordinator.server import Coordinator, LaunchError


ORIGINAL = {
    "alpha.py": "value = 1\n",
    "beta.py": "value = 2\n",
    "gamma.py": "value = 3\n",
}
REPLACEMENT = {
    "alpha.py": "value = 10\n",
    "beta.py": "value = 20\n",
    "gamma.py": "value = 30\n",
}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        if not repo.containment_supported():
            self.skipTest("this platform cannot contain repository access")
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = Path(self.tmp.name) / "state" / "refinix.sqlite3"
        self.project = Path(self.tmp.name) / "project"
        self.project.mkdir()
        for name, text in ORIGINAL.items():
            (self.project / name).write_bytes(text.encode("utf-8"))
        self.c = Coordinator(self.state)
        self.addCleanup(self.c.conn.close)
        self.repo = self.c.code.connect(str(self.project))
        self.repo_id = self.repo["repo_id"]

    def restart(self) -> Coordinator:
        """A second coordinator over the same database, as a relaunch would be.

        Startup resumes outstanding writes on its own, so the result of that
        recovery is `resumed_writes` on the returned object; calling
        `resume_writes()` again would correctly find nothing left to do.
        """
        self.c.conn.close()
        self.c = Coordinator(self.state)
        self.addCleanup(self.c.conn.close)
        return self.c

    def proposal(self, paths=("alpha.py", "beta.py", "gamma.py")):
        edits = [{"path": name, "base_sha256": digest(ORIGINAL[name]),
                  "after_sha256": digest(REPLACEMENT[name]),
                  "content": REPLACEMENT[name],
                  "diff": f"--- a/{name}\n+++ b/{name}\n"} for name in paths]
        from backend.coordinator import codeflow
        record = db.create_proposal(
            self.c.conn, workspace_id=self.c.workspace_id, repo_id=self.repo_id,
            job_id=None, attempt_id=None, request="raise the values",
            summary="raise the values",
            digest=codeflow.action_digest(self.repo_id, edits), edits=edits)
        self.record_passing_validation(record)
        return record

    def record_passing_validation(self, proposal):
        db.record_validation(
            self.c.conn, workspace_id=self.c.workspace_id,
            proposal_id=proposal["proposal_id"], job_id=None, attempt_id=None,
            node_id="test-sandbox", patch_sha256=proposal["digest"], result={
                # Simulate independent evidence to exercise write policy in isolation.
                "pod": {"test_count_verified": True,
                        "inputs_sha256": self.c.code._local_binding(proposal)["inputs_sha256"]},
                "observed": True, "job_state": "succeeded", "passed": True,
                "result": {"command": list(code_service.VALIDATION_COMMAND),
                           "exit_status": 0, "stdout": "", "stderr": "Ran 1 test\nOK",
                           "tests_run": 1, "passed": True,
                           "result_sha256": "a" * 64}})

    def unvalidated_proposal(self):
        edits = [{"path": "alpha.py", "base_sha256": digest(ORIGINAL["alpha.py"]),
                  "after_sha256": digest(REPLACEMENT["alpha.py"]),
                  "content": REPLACEMENT["alpha.py"], "diff": "d"}]
        from backend.coordinator import codeflow
        return db.create_proposal(
            self.c.conn, workspace_id=self.c.workspace_id, repo_id=self.repo_id,
            job_id=None, attempt_id=None, request="raise alpha", summary="raise alpha",
            digest=codeflow.action_digest(self.repo_id, edits), edits=edits)

    def ask(self, proposal):
        """Drive `apply` to the point where an approval is waiting."""
        with self.assertRaises(code_service.ApprovalNeeded) as caught:
            self.c.code.apply(self.repo_id, proposal["proposal_id"])
        return caught.exception.approval

    def on_disk(self) -> dict:
        return {name: (self.project / name).read_text()
                for name in ORIGINAL if (self.project / name).exists()}


# --------------------------------------------------------------------------
# Binding
# --------------------------------------------------------------------------

class TestBatchOne(Base):
    def test_missing_operations_and_launch_state(self):
        conn = self.c.conn
        self.assertIsNone(db.finish_write(conn, "missing", "failed"))
        self.assertIsNone(db.fail_launch(conn, "missing", self.c.node_id))
        job = self.c.code._code_job("test")
        db.set_job_state(conn, job, "context_preparing")
        event = db.fail_launch(conn, job, self.c.node_id)
        self.assertEqual(event["data"]["previous"], "context_preparing")
        self.assertIsNone(db.fail_launch(conn, job, self.c.node_id))

    def test_missing_or_empty_match_has_no_span(self):
        for folded in ("", "absent"):
            self.assertEqual(db._match_span("Straße", folded), (0, 0))
        self.assertEqual(db._match_span("Straße", "ss"), (4, 5))

    def test_bulk_sql_waits_for_transaction_owner(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event

        conn = self.c.conn
        conn.execute("CREATE TEMP TABLE bulk_test(n INTEGER)")
        with ThreadPoolExecutor(1) as pool:
            for method, args in [(conn.executemany, ("INSERT INTO bulk_test VALUES (?)", [(1,)])),
                                 (conn.executescript, ("INSERT INTO bulk_test VALUES (2);",))]:
                entered = Event()

                def write():
                    entered.set()
                    method(*args)

                with db.LOCK:
                    pending = pool.submit(write)
                    self.assertTrue(entered.wait(2))
                    self.assertRaises(TimeoutError, pending.result, 0.1)
                pending.result(2)
                conn.commit()
        self.assertEqual(conn.execute("SELECT sum(n) FROM bulk_test").fetchone()[0], 3)

    def test_cleanup_discards_invalid_rows_and_retries_db_error(self):
        import sqlite3

        conn, root = self.c.conn, self.c.attachments_root
        root.mkdir(exist_ok=True, parents=True)
        for name in ("later", "now", "safe"):
            (root / name).write_text("data")
        values = ["?", "{}", '["bad", "safe"]', '[[], "safe"]',
                  '["attachments", "../safe"]', '["attachments", "later"]',
                  '["attachments", "now"]']
        with conn:
            conn.executemany("INSERT INTO meta(key,value) VALUES (?,?)",
                             [(f"cleanup:{i}", v) for i, v in enumerate(values)])
        execute = conn.execute

        def transient(sql, params=()):
            if params == ("later",):
                raise sqlite3.OperationalError("busy")
            return execute(sql, params)

        with patch.object(conn, "execute", side_effect=transient):
            db.retry_cleanup(conn, root)
        self.assertEqual(db.pending_cleanup(conn), 1)
        self.assertTrue((root / "later").exists())
        self.assertFalse((root / "now").exists())
        db.retry_cleanup(conn, root)
        self.assertEqual(db.pending_cleanup(conn), 0)
        self.assertTrue((root / "safe").exists())


    def test_pending_page_ignores_expired_history(self):
        proposal = self.proposal()
        for _ in range(20):
            self.ask(proposal)
            with self.c.conn:
                self.c.conn.execute("UPDATE approvals SET expires_at='2000-01-01T00:00:00Z'")
        fresh = self.ask(proposal)
        self.assertEqual([a["approval_id"] for a in db.pending_approvals(
            self.c.conn, self.c.workspace_id)], [fresh["approval_id"]])

    def test_case_policy_preserves_spelling(self):
        for path in (".GiT/config", "vEnV/a.py", ".eNv", "ID_RSA", "Secrets.YAML"):
            with self.subTest(path=path), self.assertRaises(repo.RepositoryError):
                repo.normalise_relative(path)
        self.assertEqual(repo.normalise_relative(" Δ.py"), " Δ.py")

    def test_rollback_keeps_attachment_bytes(self):
        import sqlite3
        chat = db.create_chat(self.c.conn, self.c.workspace_id, "test")
        root = self.c.attachments_root
        db.add_attachment(self.c.conn, root, workspace_id=self.c.workspace_id,
                          chat_id=chat, filename="test.txt", data=b"keep")
        file, = root.iterdir()
        self.c.conn.execute("CREATE TEMP TRIGGER refuse BEFORE DELETE ON chats "
                            "BEGIN SELECT RAISE(ABORT, 'refused'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            db.delete_chat(self.c.conn, chat, root)
        self.assertEqual(file.read_bytes(), b"keep")

    def test_foreign_binding_cannot_commit_a_rolled_back_turn(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        chat = db.code_chat(self.c.conn, self.c.workspace_id)
        entered = Event()

        def bind():
            entered.set()
            db.set_conversation_repo(self.c.conn, chat, self.c.workspace_id, self.repo_id)

        with ThreadPoolExecutor(1) as pool:
            with db.LOCK:
                try:
                    self.c.conn.execute("UPDATE chats SET title='rollback' WHERE chat_id=?", (chat,))
                    pending = pool.submit(bind)
                    self.assertTrue(entered.wait(2))
                    self.assertRaises(TimeoutError, pending.result, 0.1)
                finally:
                    self.c.conn.rollback()
            pending.result(2)
        row = db.code_conversation(self.c.conn, chat, self.c.workspace_id)
        self.assertNotEqual(row["title"], "rollback")
        self.assertEqual(row["repo_id"], self.repo_id)

    def test_failed_cleanup_acknowledgement_can_be_replayed(self):
        chat = db.create_chat(self.c.conn, self.c.workspace_id, "test")
        root = self.c.attachments_root
        record = db.add_attachment(self.c.conn, root, workspace_id=self.c.workspace_id,
                                   chat_id=chat, filename="test.txt", data=b"keep")
        self.c.conn.execute("CREATE TEMP TRIGGER refuse BEFORE DELETE ON meta "
                            "BEGIN SELECT RAISE(ABORT, 'refused'); END")
        db.delete_attachment(self.c.conn, root, record["attachment_id"])
        self.assertEqual(list(root.iterdir()), [])
        self.assertEqual(db.pending_cleanup(self.c.conn), 1)
        self.restart()
        self.assertEqual(db.pending_cleanup(self.c.conn), 0)

    def test_cleanup_retries_only_committed_removals_on_restart(self):
        chat = db.create_chat(self.c.conn, self.c.workspace_id, "test")
        root = self.c.attachments_root
        for name in ("one.txt", "two.txt"):
            db.add_attachment(self.c.conn, root, workspace_id=self.c.workspace_id,
                              chat_id=chat, filename=name, data=b"keep")
        unlink = db._unlink_stored
        calls = []

        def fail_second(folder, name):
            calls.append(name)
            if len(calls) == 2:
                raise PermissionError("held")
            unlink(folder, name)

        with patch.object(db, "_unlink_stored", side_effect=fail_second):
            db.delete_chat(self.c.conn, chat, root)
        self.assertEqual(db.pending_cleanup(self.c.conn), 1)
        self.assertEqual([p.name for p in root.iterdir()], [calls[1]])
        self.restart()
        self.assertEqual(db.pending_cleanup(self.c.conn), 0)
        self.assertEqual(list(root.iterdir()), [])

    def test_acceptance_rolls_back_every_boundary(self):
        chat = db.create_chat(self.c.conn, self.c.workspace_id, "test")
        db.set_draft(self.c.conn, chat, "hello")
        db.add_attachment(self.c.conn, self.c.attachments_root, workspace_id=self.c.workspace_id,
                          chat_id=chat, filename="a.txt", data=b"a")
        for name in ("_create_job", "_add_message", "_bind_attachments", "_append_event"):
            with self.subTest(name=name), patch.object(self.c, "_precheck"), \
                    patch.object(db, name, side_effect=RuntimeError("fault")), \
                    self.assertRaisesRegex(RuntimeError, "fault"):
                self.c.submit(chat, "hello", draft_text="hello")
            self.assertEqual(self.c.jobs(chat), [])
            self.assertEqual(db.get_draft(self.c.conn, chat), "hello")
            self.assertEqual(len(db.list_attachments(self.c.conn, chat_id=chat)), 1)
            self.assertEqual(self.c.conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0], 0)

    def test_launch_failure_is_terminal(self):
        chat = db.create_chat(self.c.conn, self.c.workspace_id, "test")
        file = db.add_attachment(self.c.conn, self.c.attachments_root,
                                 workspace_id=self.c.workspace_id, chat_id=chat,
                                 filename="a.txt", data=b"a")
        with patch.object(self.c, "_precheck"), patch("threading.Thread.start",
                                                      side_effect=RuntimeError("launch")):
            with self.assertRaises(LaunchError) as caught:
                self.c.submit(chat, "hello")
        receipt = caught.exception.receipt
        self.assertEqual(receipt["attachment_ids"], [file["attachment_id"]])
        self.assertEqual(receipt["job_id"], self.c.jobs(chat)[0]["job_id"])
        self.assertEqual(db.list_attachments(self.c.conn, chat_id=chat), [])
        self.assertEqual(self.c.jobs(chat)[0]["state"], "failed")
        self.assertEqual(self.c.writers.active(), [])
        with patch.object(self.c, "_precheck"), patch.object(self.c, "_run") as run:
            retry = self.c.submit(chat, "retry", return_receipt=True)
            self.assertEqual(retry["attachment_ids"], [])
            self.assertEqual(self.c.writers.wait_idle(2), [])
            run.assert_called_once()


class TestApprovalBinding(Base):
    def test_changed_or_missing_unedited_input_preserves_write_approval(self):
        proposal = self.proposal(("alpha.py",))
        selection = [{"path": name, "sha256": digest(ORIGINAL[name])}
                     for name in ("alpha.py", "beta.py")]
        with self.c.conn:
            self.c.conn.execute("UPDATE proposals SET selection_json=? WHERE proposal_id=?",
                                (json.dumps(selection), proposal["proposal_id"]))
        proposal["selection"] = selection
        self.record_passing_validation(proposal)
        approval = self.ask(proposal)["approval_id"]
        self.c.code.decide(approval, True)
        context = self.project / "beta.py"
        for missing in (False, True):
            if missing:
                context.unlink()
            else:
                context.write_bytes(b"other context")
            with self.assertRaises(code_service.CodeError) as caught:
                self.c.code.apply(self.repo_id, proposal["proposal_id"], approval_id=approval)
            self.assertEqual(caught.exception.code, "validation_stale")
            self.assertIsNone(db.operation_for_approval(self.c.conn, approval, self.c.workspace_id))
            self.assertEqual((self.project / "alpha.py").read_text(), ORIGINAL["alpha.py"])
        context.write_bytes(ORIGINAL["beta.py"].encode())
        self.assertEqual(self.c.code.apply(self.repo_id, proposal["proposal_id"],
                                           approval_id=approval)["state"], "applied")

    def test_legacy_worker_pass_is_neither_advertised_nor_accepted(self):
        proposal = self.proposal()
        with self.c.conn:
            self.c.conn.execute("UPDATE proposal_validations SET pod_json=NULL WHERE proposal_id=?",
                                (proposal["proposal_id"],))
        validation = self.c.code.state(self.repo_id)["validation"]
        self.assertFalse(validation["passed"])
        self.assertIsNone(validation["tests_run"])
        with self.assertRaises(code_service.CodeError) as caught:
            self.c.code.apply(self.repo_id, proposal["proposal_id"])
        self.assertEqual(caught.exception.code, "validation_required")

    def test_apply_refuses_a_proposal_without_current_passing_validation(self):
        proposal = self.unvalidated_proposal()
        with self.assertRaises(code_service.CodeError) as caught:
            self.c.code.apply(self.repo_id, proposal["proposal_id"])
        self.assertEqual(caught.exception.code, "validation_required")
        self.assertEqual(self.on_disk(), ORIGINAL)

    def test_an_approval_records_the_exact_target_and_digest(self):
        proposal = self.proposal()
        approval = self.ask(proposal)
        self.assertEqual(approval["action"], policy.ACTION_WRITE)
        self.assertEqual(approval["action_sha256"], proposal["digest"])
        self.assertEqual(approval["proposal_id"], proposal["proposal_id"])
        self.assertEqual(approval["decision"], "pending")

    def test_the_client_decision_carries_only_an_id_boolean_and_conversation(self):
        """Nothing about the target may come from the decision request."""
        import inspect
        signature = inspect.signature(self.c.code.decide)
        self.assertEqual(list(signature.parameters),
                         ["approval_id", "approved", "conversation_id"])
        with self.assertRaises(code_service.CodeError):
            self.c.code.decide("not-a-uuid", "yes")          # not a boolean

    def test_a_changed_output_digest_needs_a_new_approval(self):
        first = self.proposal(("alpha.py",))
        approval = self.ask(first)
        self.c.code.decide(approval["approval_id"], True)
        second = self.proposal(("alpha.py", "beta.py"))
        # The first approval was for a different set of bytes.
        with self.assertRaises(code_service.CodeError) as caught:
            self.c.code.apply(self.repo_id, second["proposal_id"],
                              approval_id=approval["approval_id"])
        self.assertEqual(caught.exception.code, "mismatch")
        self.assertEqual(self.on_disk(), ORIGINAL)

    def test_an_approval_for_another_proposal_is_refused(self):
        first = self.proposal(("alpha.py",))
        approval = self.ask(first)
        self.c.code.decide(approval["approval_id"], True)
        other = self.proposal(("alpha.py",))
        with self.assertRaises(code_service.CodeError):
            self.c.code.apply(self.repo_id, other["proposal_id"],
                              approval_id=approval["approval_id"])
        self.assertEqual(self.on_disk(), ORIGINAL)

    def test_denial_writes_nothing(self):
        proposal = self.proposal()
        approval = self.ask(proposal)
        self.c.code.decide(approval["approval_id"], False)
        with self.assertRaises(code_service.CodeError) as caught:
            self.c.code.apply(self.repo_id, proposal["proposal_id"],
                              approval_id=approval["approval_id"])
        self.assertEqual(caught.exception.code, "denied")
        self.assertEqual(self.on_disk(), ORIGINAL)
        self.assertIsNone(db.operation_for_approval(
            self.c.conn, approval["approval_id"], self.c.workspace_id))

    def test_expiry_writes_nothing(self):
        proposal = self.proposal()
        approval = self.ask(proposal)
        with self.c.conn:
            self.c.conn.execute(
                "UPDATE approvals SET expires_at='2000-01-01T00:00:00Z'"
                " WHERE approval_id=?", (approval["approval_id"],))
        with self.assertRaises(code_service.CodeError) as caught:
            self.c.code.apply(self.repo_id, proposal["proposal_id"],
                              approval_id=approval["approval_id"])
        self.assertEqual(caught.exception.code, "expired")
        self.assertEqual(self.on_disk(), ORIGINAL)

    def test_an_approval_is_consumed_exactly_once(self):
        proposal = self.proposal()
        approval = self.ask(proposal)
        self.c.code.decide(approval["approval_id"], True)
        first = self.c.code.apply(self.repo_id, proposal["proposal_id"],
                                  approval_id=approval["approval_id"])
        self.assertEqual(first["state"], "applied")
        # The proposal is now applied, so a replay is refused before the gate.
        with self.assertRaises(code_service.CodeError) as caught:
            self.c.code.apply(self.repo_id, proposal["proposal_id"],
                              approval_id=approval["approval_id"])
        self.assertEqual(caught.exception.code, "not_pending")

    def test_two_concurrent_approvals_never_cross(self):
        """C10 runs two workflows at once, and `apply` writes files.

        An earlier version stashed the claimed write record on the service, so
        two simultaneous approvals could have one thread pick up the other's
        authorised operation and apply the wrong change. The claim now lives in
        each call's own local; this drives both at once and asserts each
        operation wrote only its own file.
        """
        second_project = Path(self.tmp.name) / "second"
        second_project.mkdir()
        for name, text in ORIGINAL.items():
            (second_project / name).write_bytes(text.encode("utf-8"))
        other_id = self.c.code.connect(str(second_project))["repo_id"]

        first = self.proposal(("alpha.py",))
        approval_one = self.ask(first)
        self.c.code.decide(approval_one["approval_id"], True)

        edits = [{"path": "beta.py", "base_sha256": digest(ORIGINAL["beta.py"]),
                  "after_sha256": digest(REPLACEMENT["beta.py"]),
                  "content": REPLACEMENT["beta.py"], "diff": "d"}]
        from backend.coordinator import codeflow
        second = db.create_proposal(
            self.c.conn, workspace_id=self.c.workspace_id, repo_id=other_id,
            job_id=None, attempt_id=None, request="raise beta",
            summary="raise beta",
            digest=codeflow.action_digest(other_id, edits), edits=edits)
        self.record_passing_validation(second)
        with self.assertRaises(code_service.ApprovalNeeded) as caught:
            self.c.code.apply(other_id, second["proposal_id"])
        approval_two = caught.exception.approval
        self.c.code.decide(approval_two["approval_id"], True)

        import threading
        start = threading.Barrier(3, timeout=10)
        results, errors = {}, []

        def go(key, repo_id, proposal_id, approval_id):
            try:
                start.wait()
                results[key] = self.c.code.apply(repo_id, proposal_id,
                                                 approval_id=approval_id)
            except Exception as exc:                       # noqa: BLE001
                errors.append(exc)

        threads = [
            threading.Thread(target=go, args=("one", self.repo_id,
                                              first["proposal_id"],
                                              approval_one["approval_id"])),
            threading.Thread(target=go, args=("two", other_id,
                                              second["proposal_id"],
                                              approval_two["approval_id"])),
        ]
        for thread in threads:
            thread.start()
        start.wait(timeout=10)
        for thread in threads:
            thread.join(timeout=10)

        self.assertEqual(errors, [])
        self.assertEqual(results["one"]["state"], "applied")
        self.assertEqual(results["two"]["state"], "applied")
        # Each operation touched only its own project and its own file.
        self.assertEqual((self.project / "alpha.py").read_text(),
                         REPLACEMENT["alpha.py"])
        self.assertEqual((self.project / "beta.py").read_text(), ORIGINAL["beta.py"])
        self.assertEqual((second_project / "beta.py").read_text(),
                         REPLACEMENT["beta.py"])
        self.assertEqual((second_project / "alpha.py").read_text(),
                         ORIGINAL["alpha.py"])
        self.assertNotEqual(results["one"]["operation_id"],
                            results["two"]["operation_id"])

    def test_the_service_keeps_no_shared_claim_between_calls(self):
        """The shape of the fix, not only its effect: a per-call local."""
        self.assertFalse(hasattr(self.c.code, "_claimed"),
                         "a claimed write record must not live on the service")

    def test_a_double_submission_produces_one_operation_not_two(self):
        """Two clicks race into `claim_approval_for_write`; one record results."""
        proposal = self.proposal()
        approval = self.ask(proposal)
        self.c.code.decide(approval["approval_id"], True)
        plan = [{"path": e["path"], "edit_id": e["edit_id"],
                 "base_sha256": e["base_sha256"], "after_sha256": e["after_sha256"]}
                for e in db.proposal_edit_contents(self.c.conn,
                                                   proposal["proposal_id"])]
        first = db.claim_approval_for_write(
            self.c.conn, approval["approval_id"], self.c.workspace_id,
            action=policy.ACTION_WRITE, action_sha256=proposal["digest"],
            repo_id=self.repo_id, proposal_id=proposal["proposal_id"], edits=plan)
        second = db.claim_approval_for_write(
            self.c.conn, approval["approval_id"], self.c.workspace_id,
            action=policy.ACTION_WRITE, action_sha256=proposal["digest"],
            repo_id=self.repo_id, proposal_id=proposal["proposal_id"], edits=plan)
        self.assertEqual(first["operation_id"], second["operation_id"])
        rows = self.c.conn.execute(
            "SELECT COUNT(*) AS n FROM write_operations WHERE approval_id=?",
            (approval["approval_id"],)).fetchone()["n"]
        self.assertEqual(rows, 1)


# --------------------------------------------------------------------------
# Durable recovery
# --------------------------------------------------------------------------

class TestWriteRecovery(Base):
    def approved_operation(self, paths=("alpha.py", "beta.py", "gamma.py")):
        """Consume an approval and create the record, WITHOUT writing anything.

        This is the crash-after-claim state: the decision is spent and no file
        has been touched.
        """
        proposal = self.proposal(paths)
        approval = self.ask(proposal)
        self.c.code.decide(approval["approval_id"], True)
        plan = [{"path": e["path"], "edit_id": e["edit_id"],
                 "base_sha256": e["base_sha256"], "after_sha256": e["after_sha256"]}
                for e in db.proposal_edit_contents(self.c.conn,
                                                   proposal["proposal_id"])]
        operation = db.claim_approval_for_write(
            self.c.conn, approval["approval_id"], self.c.workspace_id,
            action=policy.ACTION_WRITE, action_sha256=proposal["digest"],
            repo_id=self.repo_id, proposal_id=proposal["proposal_id"], edits=plan)
        return proposal, approval, operation

    def test_a_crash_after_claiming_leaves_a_resumable_record(self):
        _proposal, _approval, operation = self.approved_operation()
        self.assertEqual(self.on_disk(), ORIGINAL)
        self.assertEqual(operation["state"], "pending")
        resumed = self.restart().resumed_writes
        self.assertEqual([item["state"] for item in resumed], ["applied"])
        self.assertEqual(self.on_disk(), REPLACEMENT)

    def test_a_crash_after_one_of_several_files_finishes_the_rest(self):
        _proposal, _approval, operation = self.approved_operation()
        # Simulate the first file having been written before the stop.
        (self.project / "alpha.py").write_bytes(
            REPLACEMENT["alpha.py"].encode("utf-8"))
        db.set_operation_file(self.c.conn, operation["operation_id"],
                              "alpha.py", "applied")
        db.set_operation_state(self.c.conn, operation["operation_id"], "applying")
        self.assertEqual([item["state"] for item in self.restart().resumed_writes],
                         ["applied"])
        self.assertEqual(self.on_disk(), REPLACEMENT)

    def test_a_file_already_at_its_after_hash_is_not_written_again(self):
        """The idempotence that stops a restart producing a duplicate write."""
        _proposal, _approval, operation = self.approved_operation(("alpha.py",))
        (self.project / "alpha.py").write_bytes(
            REPLACEMENT["alpha.py"].encode("utf-8"))
        written = []
        real = repo.replace_text_file

        def watch(*args, **kwargs):                        # pragma: no cover
            written.append(args[1])
            return real(*args, **kwargs)

        with patch.object(code_service.repo, "replace_text_file", watch):
            resumed = self.restart().resumed_writes
        self.assertEqual(written, [])
        self.assertEqual(resumed[0]["state"], "applied")
        self.assertEqual((self.project / "alpha.py").read_text(),
                         REPLACEMENT["alpha.py"])

    def test_a_third_party_edit_during_recovery_stops_that_file(self):
        _proposal, _approval, _operation = self.approved_operation()
        (self.project / "beta.py").write_bytes(b"someone else was here\n")
        resumed = self.restart().resumed_writes
        self.assertEqual(resumed[0]["state"], "failed")
        self.assertIn("beta.py", resumed[0]["detail"])
        self.assertEqual((self.project / "alpha.py").read_text(), ORIGINAL["alpha.py"])
        self.assertEqual((self.project / "beta.py").read_text(),
                         "someone else was here\n")
        self.assertEqual((self.project / "gamma.py").read_text(), ORIGINAL["gamma.py"])

    def test_recovery_resumes_only_the_approved_operation(self):
        _proposal, _approval, _operation = self.approved_operation(("alpha.py",))
        # A second proposal that was never approved must not be touched.
        untouched = self.proposal(("gamma.py",))
        self.restart()
        self.assertEqual((self.project / "alpha.py").read_text(),
                         REPLACEMENT["alpha.py"])
        self.assertEqual((self.project / "gamma.py").read_text(),
                         ORIGINAL["gamma.py"])
        self.assertEqual(
            db.get_proposal(self.c.conn, untouched["proposal_id"],
                            self.c.workspace_id)["state"], "proposed")

    def test_an_operation_reaches_exactly_one_terminal_state(self):
        _proposal, _approval, operation = self.approved_operation(("alpha.py",))
        self.restart()
        record = db.write_operation(self.c.conn, operation["operation_id"],
                                    self.c.workspace_id)
        self.assertEqual(record["state"], "applied")
        self.assertIsNotNone(record["finished_at"])
        # A second sweep finds nothing left to do and writes nothing twice.
        self.assertEqual(self.c.code.resume_writes(), [])

    def test_a_restart_with_nothing_outstanding_does_nothing(self):
        self.assertEqual(self.restart().resumed_writes, [])
        self.assertEqual(self.on_disk(), ORIGINAL)

    def test_startup_resumes_without_being_asked(self):
        self.approved_operation(("alpha.py",))
        fresh = self.restart()
        self.assertEqual([item["state"] for item in fresh.resumed_writes],
                         ["applied"])

    def test_a_full_access_write_is_also_recorded_durably(self):
        """Full access skips the approval, not the record."""
        self.c.code.set_mode(self.repo_id, "full")
        proposal = self.proposal(("alpha.py",))
        result = self.c.code.apply(self.repo_id, proposal["proposal_id"])
        self.assertEqual(result["state"], "applied")
        record = db.write_operation(self.c.conn, result["operation_id"],
                                    self.c.workspace_id)
        self.assertIsNone(record["approval_id"])
        self.assertEqual(record["state"], "applied")


if __name__ == "__main__":                                    # pragma: no cover
    unittest.main()
