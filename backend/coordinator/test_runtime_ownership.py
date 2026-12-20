"""Synthetic regressions for runtime ownership and bounded startup."""
import hashlib
import io
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from backend.coordinator import db, engine, local_engine, provisioning
from backend.coordinator.test_engine import EngineBase, _StubProcess
from backend.coordinator.test_provisioning import Base as ProvisioningBase, ENTRY
from desktop import lifecycle
from desktop.test_lifecycle import DOWN, REACHABLE, FakeProcess, probes
from scripts import measure_performance


class TestOwnership(EngineBase):
    def test_record_failure_stops_child(self):
        child = FakeProcess()
        self.managed._spawn = lambda *a, **k: child
        child.pid = 42
        with patch.object(self.managed, "_record_process", side_effect=OSError("disk")):
            with self.assertRaisesRegex(engine.EngineError, "record engine ownership"):
                self.managed.ensure(self.model(), self.settings)
        self.assertTrue(child.terminated)
        self.assertIsNone(self.managed.process)

    def test_record_replace_failure_stops_child(self):
        child = FakeProcess()
        self.managed._spawn = lambda *a, **k: child
        child.pid = 42
        with patch.object(engine.os, "replace", side_effect=OSError("replace")):
            with self.assertRaisesRegex(engine.EngineError, "record engine ownership"):
                self.managed.ensure(self.model(), self.settings)
        self.assertTrue(child.terminated)
        self.assertIsNone(self.managed.process)

    def test_record_failure_survivor_cannot_be_unloaded_or_replaced(self):
        child = _StubProcess(dies_on=())
        spawn = Mock(return_value=child)
        self.managed._spawn = spawn
        try:
            with patch.object(self.managed, "_record_process", side_effect=OSError("disk")), \
                 patch.object(engine, "STOP_SECONDS", 0.01):
                with self.assertRaisesRegex(engine.EngineError, "did not stop"):
                    self.managed.ensure(self.model(), self.settings)
                with self.assertRaisesRegex(engine.EngineError, "did not stop"):
                    self.managed.stop_model(self.model().model_id)
                with self.assertRaisesRegex(engine.EngineError, "did not stop"):
                    self.managed.ensure(self.model(), self.settings)
            self.assertIs(self.managed.process, child)
            spawn.assert_called_once()
        finally:
            child.returncode = 0


class TestLoopback(unittest.TestCase):
    def test_child_ollama_binding_overrides_parent(self):
        spawn = Mock(return_value=FakeProcess())
        supervisor = lifecycle.EngineSupervisor(probe=probes(DOWN, REACHABLE),
                                                locate=lambda: "ollama", spawn=spawn)
        with patch.dict(os.environ, {"OLLAMA_HOST": "0.0.0.0:9999"}):
            supervisor.ensure()
            self.assertEqual(os.environ["OLLAMA_HOST"], "0.0.0.0:9999")
        self.assertEqual(spawn.call_args.kwargs["env"]["OLLAMA_HOST"], "127.0.0.1:11434")


class TestChecks(unittest.TestCase):
    def test_identical_checks_share_one_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model"
            path.write_bytes(b"weights")
            digest = hashlib.sha256(b"weights").hexdigest()
            record = local_engine.InstalledModel("model", "a", path, components=(
                local_engine.ModelComponent("weights", path, 7, digest),))
            started, release, second_done = threading.Event(), threading.Event(), threading.Event()
            def hash_file(path, cancelled):
                started.set()
                release.wait(3)
                return digest
            hasher = Mock(side_effect=hash_file)
            checks = local_engine.FileChecks(hasher)
            cancelled = threading.Event()
            first = threading.Thread(target=lambda: checks.confirm(record))
            second = threading.Thread(target=lambda: (checks.confirm(record, cancelled.is_set), second_done.set()))
            first.start()
            self.assertTrue(started.wait(2))
            second.start()
            cancelled.set()
            try:
                self.assertTrue(second_done.wait(1))
            finally:
                release.set()
                first.join(3)
                second.join(3)
            self.assertEqual(hasher.call_count, 1)

    def test_waiter_reuses_completed_hash_and_replacement_is_rechecked(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model"
            path.write_bytes(b"weights")
            digest = hashlib.sha256(b"weights").hexdigest()
            record = local_engine.InstalledModel("model", "a", path, components=(
                local_engine.ModelComponent("weights", path, 7, digest),))
            started, release = threading.Event(), threading.Event()
            results = []

            def hash_file(path, cancelled):
                started.set()
                release.wait(3)
                return local_engine._sha256(path, cancelled)

            hasher = Mock(side_effect=hash_file)
            checks = local_engine.FileChecks(hasher)
            first = threading.Thread(target=lambda: results.append(checks.confirm(record)))
            second = threading.Thread(target=lambda: results.append(checks.confirm(record)))
            first.start()
            self.assertTrue(started.wait(2))
            second.start()
            release.set()
            first.join(3)
            second.join(3)
            self.assertEqual([state for state, _ in results], ["verified", "verified"])
            self.assertEqual(hasher.call_count, 1)
            replacement = path.with_suffix(".new")
            replacement.write_bytes(b"changed")
            os.replace(replacement, path)
            self.assertEqual(checks.confirm(record)[0], "mismatch")
            self.assertEqual(hasher.call_count, 2)

    def test_failed_owner_does_not_leave_the_check_reserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model"
            path.write_bytes(b"weights")
            digest = hashlib.sha256(b"weights").hexdigest()
            record = local_engine.InstalledModel("model", "a", path, components=(
                local_engine.ModelComponent("weights", path, 7, digest),))
            checks = local_engine.FileChecks(Mock(side_effect=[OSError("read"), digest]))
            with self.assertRaises(OSError):
                checks.confirm(record)
            self.assertEqual(checks.confirm(record)[0], "verified")


class TestRemoval(unittest.TestCase):
    def test_reservation_refuses_new_lease(self):
        backend = local_engine.LocalEngine(Mock(manifest=None), Path("."),
                                           registry=lambda: {}, settings_for=lambda _: None)
        lease = ("model", object(), object())
        with backend.reserve_removal("model"):
            with self.assertRaisesRegex(RuntimeError, "remov"):
                backend._enter(lease, None, RuntimeError)
        self.assertTrue(backend._enter(lease, None, RuntimeError))
        backend._leave(lease)


class TestRemovalCleanup(ProvisioningBase):
    def test_removal_reserves_until_cleanup_and_failed_cleanup_is_retryable(self):
        p = self.provisioner()
        self.assertEqual(self.finish(p, lambda: p.start_download(ENTRY.id))["state"], "done")
        backend = local_engine.LocalEngine(Mock(manifest=None), self.state.parent,
                                           registry=lambda: {}, settings_for=lambda _: None)
        p.reserve_removal = backend.reserve_removal
        lease = (ENTRY.id, object(), object())

        def failed_cleanup(_path, **_kwargs):
            with self.assertRaisesRegex(RuntimeError, "remov"):
                backend._enter(lease, None, RuntimeError)
            with self.assertRaisesRegex(provisioning.ProvisioningError, "removed"):
                p.start_download(ENTRY.id)

        with patch.object(provisioning.shutil, "rmtree", side_effect=failed_cleanup):
            self.assertTrue(p.remove(ENTRY.id)["files_left"])
        self.assertIsNone(db.get_model_install(self.conn, ENTRY.id))
        with self.assertRaisesRegex(provisioning.ProvisioningError, "removed"):
            p.start_download(ENTRY.id)
        self.assertFalse(p.remove(ENTRY.id)["files_left"])
        self.assertEqual(self.finish(p, lambda: p.start_download(ENTRY.id))["state"], "done")


class TestBenchmark(unittest.TestCase):
    def test_timeout_never_reads_a_live_child_to_eof(self):
        process = Mock()
        process.poll.return_value = None
        class Log(io.BytesIO):
            def read(self, size=-1):
                if size < 0:
                    raise AssertionError("unbounded read")
                return super().read(size)
        process.stderr = Log(b"startup failed")
        with patch.object(measure_performance, "_get", side_effect=OSError()), \
             patch.object(measure_performance, "_free_port", return_value=123), \
             patch.object(measure_performance.subprocess, "Popen", return_value=process), \
             patch.object(measure_performance.time, "perf_counter", side_effect=[0, 0, 121]):
            with self.assertRaisesRegex(SystemExit, "startup failed"):
                measure_performance.measure_server(Path("."), 1, 0)
        process.wait.assert_called()
