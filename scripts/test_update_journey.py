"""Offline evidence checks. All package, control and host operations are simulated."""

import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from scripts import qualify_update_journey as journey


class TestJourneyEvidence(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # Expected rejection diagnostics must not look like runner failures.
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
        self.root = Path(directory.name)
        self.old = self.root / "old.exe"
        self.new = self.root / "bundle.zip"
        self.old.write_bytes(b"old package")
        self.new.write_bytes(b"new bundle")
        self.args = SimpleNamespace(old=self.old, new_bundle=self.new,
                                    old_version="0.1.0-beta.1", new_version="0.1.0-beta.2",
                                    lane="windows-x64")

    def test_wrong_version_cannot_reach_install_even_for_rollback(self):
        for downloaded, prepared in (("other", self.args.new_version),
                                     (self.args.new_version, "other")):
            with self.subTest(downloaded=downloaded, prepared=prepared):
                report, app = journey.Report(), Mock()
                app.ask.return_value = {"updates": {"download": {"state": "verified",
                                                                 "version": downloaded}}}
                with patch.object(journey, "wait_for_app", return_value=(1, {})), \
                        patch.object(journey, "seed", return_value=[("1", "chat")]), \
                        patch.object(journey, "http", return_value={
                            "install": {"state": "ready", "version": prepared}}):
                    port, _ = journey.start_update(report, app, self.args, "rollback")
                self.assertIsNone(port)
                self.assertFalse(report.checks[-1]["passed"])

    def test_empty_synthetic_work_is_not_preservation_evidence(self):
        with patch.object(journey, "http", return_value={"chats": []}):
            with self.assertRaises(ValueError):
                journey.seed(1)

    def simulate(self, *, selected=(), mutate=False, report=None):
        def exercise(report, app, args):
            report.record(journey.OUTCOMES[app.data_root.name.removeprefix("data-")], True, "simulated")
            if mutate:
                self.new.write_bytes(b"replacement")

        if report is None:
            report = self.root / "journey.json"
        argv = ["--old", str(self.old), "--new-bundle", str(self.new), "--lane", self.args.lane,
                "--old-version", self.args.old_version, "--new-version", self.args.new_version,
                "--report", str(report), *selected]
        with patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1", GITHUB_SHA="a" * 40), \
                patch.dict(journey.JOURNEYS, dict.fromkeys(journey.JOURNEYS, exercise)), \
                patch.object(journey.tempfile, "mkdtemp", return_value=str(self.root)), \
                patch.object(journey, "install_old") as install, patch.object(journey, "stop_everything"), \
                patch.object(journey, "installed_version", return_value=self.args.old_version):
            try:
                result = journey.main(argv)
            except SystemExit:
                install.assert_not_called()
                raise
        return result, json.loads(report.read_text(encoding="utf-8"))

    def test_prior_evidence_is_preserved(self):
        path = self.root / "journey.json"
        path.write_bytes(b"previous failed attempt")
        with self.assertRaises(SystemExit) as exc:
            self.simulate()
        self.assertEqual(exc.exception.code, 2)
        self.assertEqual(path.read_bytes(), b"previous failed attempt")

    def test_dangling_report_symlink_is_refused_before_install(self):
        from fixtures.test_support import fixture_symlink
        path = self.root / "journey.json"
        target = self.root / "missing.json"
        fixture_symlink(path, target)
        with self.assertRaises(SystemExit) as exc:
            self.simulate()
        self.assertEqual(exc.exception.code, 2)
        self.assertTrue(path.is_symlink())
        self.assertFalse(target.exists())

    def test_nested_report_directory_is_created(self):
        report = self.root / "reports" / "nested" / "journey.json"
        result, record = self.simulate(report=report)
        self.assertEqual(result, 0)
        self.assertTrue(record["complete"])

    def test_input_replacement_prevents_a_pass(self):
        result, record = self.simulate(mutate=True)
        self.assertNotEqual(result, 0)
        self.assertFalse(record["passed"])

    def test_subset_is_labelled_and_does_not_qualify_all_journeys(self):
        result, record = self.simulate(selected=["--journey", "update"])
        self.assertEqual(result, 0)
        self.assertEqual(record["journeys"], ["update"])
        self.assertFalse(record["complete"])

    def test_full_report_binds_both_inputs_without_local_paths(self):
        result, record = self.simulate()
        self.assertEqual(result, 0)
        self.assertTrue(record["complete"])
        self.assertEqual(record["inputs"], journey.inputs(self.old, self.new))
        params = dict(lane=self.args.lane, old=self.old, bundle=self.new,
                      old_version=self.args.old_version, new_version=self.args.new_version)
        self.assertTrue(journey.covers_run(record, **params))
        self.assertFalse(journey.covers_run([], **params))
        for skipped in (True, 0, None, "false"):
            with self.subTest(skipped=skipped):
                record["checks"][0]["skipped"] = skipped
                self.assertFalse(journey.covers_run(record, **params))
        record["checks"][0]["skipped"] = False
        self.assertTrue(journey.covers_run(record, **params))
        self.new.unlink()
        self.assertFalse(journey.covers_run(record, **params))
        self.new.write_bytes(b"new bundle")
        self.assertTrue(journey.covers_run(record, **params))
        record["checks"].pop()
        self.assertFalse(journey.covers_run(record, **params))
        self.assertNotIn(str(self.root), json.dumps(record["inputs"]))
