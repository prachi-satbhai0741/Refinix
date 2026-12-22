"""Requested public versions must agree with the website and packaged identities."""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace

from scripts import (qualification_record, qualify_macos, qualify_package_launch,
                     qualify_update_journey, qualify_windows, verify_public)


class TestPublicVersion(unittest.TestCase):
    def test_developer_id_seal_requires_the_effective_release_entitlements(self):
        import plistlib
        identity = {"signing": "developer-id", "publisher": "ABCDE12345"}
        allowed = {"com.apple.security.cs.allow-unsigned-executable-memory": True}
        for entitlements, passed in ((allowed, True), ({}, False),
                                     ({key: 1 for key in allowed}, False),
                                     ({**allowed, "com.apple.security.cs.disable-library-validation": True}, False)):
            result = SimpleNamespace(returncode=0, stdout=plistlib.dumps(entitlements).decode(), stderr="")
            with patch.object(qualify_macos, "run", return_value=result) as run:
                self.assertEqual(qualify_macos.seal_check(Path("Refinix.app"), identity)[0], passed)
                self.assertIn("--entitlements", run.call_args.args[0])

    def test_ubuntu_journeys_place_their_requests_inside_the_users_home(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            home, elsewhere = base / "home", base / "system-temp"
            (base / "old.deb").write_bytes(b"deb")
            (base / "bundle.zip").write_bytes(b"bundle")
            home.mkdir()
            elsewhere.mkdir()
            roots = []
            mkdtemp = tempfile.mkdtemp
            def make_work(**kwargs):
                return mkdtemp(prefix=kwargs["prefix"], dir=kwargs.get("dir") or elsewhere)
            def observe(report, app, args):
                roots.append(app.data_root)
                (app.data_root.parent / "app.log").write_text("synthetic startup diagnostic")
                helper = app.data_root / "updates" / "install" / "fixture"
                helper.mkdir(parents=True)
                (helper / "helper.json").write_text('{"state":"error"}')
                (app.data_root / "state.sqlite3").write_text("must not upload")
                report.record(qualify_update_journey.OUTCOMES["update"], True, None)
            with patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1"), \
                    patch.object(Path, "home", return_value=home), \
                    patch.object(qualify_update_journey.tempfile, "mkdtemp", side_effect=make_work), \
                    patch.object(qualify_update_journey, "allow_refinix_prompts_for_this_runner"), \
                    patch.object(qualify_update_journey, "stop_everything"), \
                    patch.object(qualify_update_journey, "install_old"), \
                    patch.object(qualify_update_journey, "installed_version", return_value="0.1.0"), \
                    patch.dict(qualify_update_journey.JOURNEYS, update=observe), \
                    contextlib.redirect_stdout(io.StringIO()):
                result = qualify_update_journey.main([
                    "--lane", "linux-x64", "--old", str(base / "old.deb"),
                    "--new-bundle", str(base / "bundle.zip"),
                    "--old-version", "0.1.0", "--new-version", "0.1.1", "--journey", "update",
                    "--report", str(base / "report.json")])
            self.assertEqual(result, 0)
            self.assertEqual(len(roots), 1)
            self.assertTrue(roots[0].is_relative_to(home))
            self.assertFalse(any(elsewhere.iterdir()))
            debug = base / "journey-debug"
            self.assertEqual((debug / "app.log").read_text(), "synthetic startup diagnostic")
            self.assertEqual({p.name for p in debug.rglob("*") if p.is_file()},
                             {"app.log", "helper.json"})

    def test_journeys_stop_when_bundle_import_or_preparation_fails(self):
        for download, install in (("failed", "ready"), ("verified", "failed"),
                                   ("verified", "ready")):
            with self.subTest(download=download, install=install), \
                    tempfile.TemporaryDirectory() as folder:
                app = Mock(data_root=Path(folder))
                app.ask.return_value = {"updates": {"download": {"state": download, "version": "new"}}}
                args = SimpleNamespace(old_version="old", new_version="new", new_bundle=Path("bundle.zip"))
                report = qualify_update_journey.Report()
                with patch.object(qualify_update_journey, "wait_for_app", return_value=(1, {})), \
                        patch.object(qualify_update_journey, "seed", return_value=["saved"]), \
                        patch.object(qualify_update_journey, "http", return_value={
                            "install": {"state": install, "version": "new"}}) as http, \
                        contextlib.redirect_stdout(io.StringIO()):
                    port, work = qualify_update_journey.start_update(report, app, args, "update")
                success = download == "verified" and install == "ready"
                self.assertEqual(port, 1 if success else None)
                self.assertEqual(work, ["saved"])
                self.assertEqual(all(c["passed"] for c in report.checks), success)
                if download == "failed":
                    http.assert_not_called()

    def test_an_interrupted_setup_may_discard_the_update_only_with_the_old_tree_intact(self):
        for version, problem, matches, success in (("old", None, True, True),
                ("new", None, True, False), ("old", "missing shipped file", True, False),
                ("old", None, False, False)):
            with self.subTest(version=version, problem=problem, matches=matches), \
                    tempfile.TemporaryDirectory() as folder:
                base = Path(folder)
                (base / "Refinix.exe").touch()
                args = SimpleNamespace(lane="windows-x64", old_version="old", new_version="new")
                app = Mock(data_root=base, env={})
                helper = {"pid": 123, "create_time": 42, "exe": "private helper"}
                process = Mock()
                report = qualify_update_journey.Report()
                with patch.dict(qualify_update_journey.INSTALL, {args.lane: base}), \
                        patch.object(qualify_update_journey, "start_update", return_value=(1, [])), \
                        patch.object(qualify_update_journey, "journal", side_effect=[
                            {"state": "installer_running", "helper": helper},
                            {"state": "installer_running", "helper": helper},
                            {"state": "installer_running", "helper": helper},
                            {"state": "discarded"}, {"state": "discarded"},
                            {"state": "discarded"}, {"state": "discarded"},
                            {"state": "discarded"}]), \
                        patch.object(qualify_update_journey, "installed_version", return_value=version), \
                        patch.object(qualify_update_journey, "wait_for_app", return_value=(1, {})), \
                        patch.object(qualify_update_journey, "saved", return_value=[]), \
                        patch.object(qualify_update_journey, "stop_everything"), \
                        patch.object(qualify_update_journey.time, "sleep"), \
                        patch("desktop.update_apply.System.same", return_value=matches), \
                        patch("psutil.Process", return_value=process) as process_for_pid, \
                        patch("desktop.install_check.completeness_problem", return_value=problem), \
                        contextlib.redirect_stdout(io.StringIO()):
                    qualify_update_journey.journey_interrupt(report, app, args)
                self.assertEqual(all(c["passed"] for c in report.checks), success)
                if matches:
                    process_for_pid.assert_called_once_with(helper["pid"])
                    process.kill.assert_called_once()
                    process.wait.assert_called_once_with(timeout=10)
                else:
                    process_for_pid.assert_not_called()

    def test_launch_and_journey_wait_for_a_slow_status_but_require_the_scratch_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            status = {"process": {"data_root": str(root)}, "build": {"version": "fixture"}}
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    time.sleep(2)
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(json.dumps(status).encode())
                def log_message(self, *args):
                    pass
            server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                port = server.server_port
                for module, find in ((qualify_package_launch, qualify_package_launch._find),
                                     (qualify_update_journey, qualify_update_journey.find)):
                    with self.subTest(module=module.__name__), \
                            patch.object(module, "PORTS", (port,)):
                        self.assertEqual(find(root), (port, status))
                        self.assertEqual(find(root / "other"), (None, None))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(5)

    def test_an_older_self_consistent_website_fails_the_requested_version(self):
        release = {"version": "0.1.0-beta.1", "checksums": "https://example.test/SHA256SUMS",
                   "lanes": {}}
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(verify_public, "fetch", side_effect=[
                    (b"<html></html>", ""), (json.dumps(release).encode(), ""), (b"", "")]), \
                contextlib.redirect_stdout(io.StringIO()):
            result = verify_public.check("https://example.test", None, Path(folder),
                                         "0.1.0-beta.2")
        self.assertFalse(result["passed"])
        self.assertFalse(result["checks"][0]["passed"])

    def test_native_qualifiers_refuse_an_older_embedded_version(self):
        for module, lane, platform in ((qualify_macos, "macos-arm64", "darwin"),
                                       (qualify_windows, "windows-x64", "win32")):
            for wanted, success in (("0.1.0-beta.1", True), ("0.1.0-beta.2", False)):
                with self.subTest(lane=lane, wanted=wanted), \
                        tempfile.TemporaryDirectory() as folder:
                    base = Path(folder)
                    identity = {"version": "0.1.0-beta.1", "lane": lane, "source_commit": "a" * 40,
                                "shared_snapshot_digest": "c" * 64}
                    package = base / "package"
                    package.write_bytes(b"stand-in package")
                    Path(f"{package}.manifest.json").write_text(json.dumps(
                        {"embedded_identity": identity}))
                    report_path = base / "report.json"

                    def qualify(report, *args):
                        for name in qualification_record.REQUIRED[lane]:
                            report.record(name, True, "simulated native check")
                        return identity

                    if lane == "macos-arm64":
                        import zipfile
                        archive_path = base / "package.zip"
                        with zipfile.ZipFile(archive_path, "w") as archive:
                            archive.writestr("Refinix.app/Contents/Resources/refinix-build.json",
                                             json.dumps(identity))
                        args = ["--dmg", str(package), "--zip", str(archive_path)]
                    else:
                        args = ["--setup", str(package)]
                    args += ["--expect-version", wanted, "--report", str(report_path),
                             "--commit-tested", "b" * 40]
                    with patch.object(module.sys, "platform", platform), \
                            patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1"), \
                            patch.object(module, "qualify", side_effect=qualify), \
                            patch.object(module, "host", return_value={"platform": "Windows", "macos": "15"}), \
                            patch.object(module.subprocess, "run"), \
                            contextlib.redirect_stdout(io.StringIO()):
                        code = module.main(args)
                    self.assertEqual(code, 0 if success else 1)
                    record = json.loads(report_path.read_text())
                    version_check = next(c for c in record["checks"]
                                         if c["check"] == "package is the requested public version")
                    self.assertEqual(version_check["passed"], success)

    def test_floor_refuses_a_different_dmg_identity_before_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            resources = work / "mount" / "Refinix.app" / "Contents" / "Resources"

            def simulate_mount(argv):
                if "attach" in argv:
                    resources.mkdir(parents=True)
                    (resources / "refinix-build.json").write_text('{"version": "other"}')
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch.object(qualify_macos, "run", side_effect=simulate_mount), patch.object(
                    qualify_macos, "launch") as launch:
                with self.assertRaises(qualification_record.QualificationError):
                    qualify_macos.qualify(qualify_macos.Report(), work / "app.dmg", work / "app.zip",
                                          {"version": "expected"}, work, True)
                launch.assert_not_called()

    def test_launch_captures_only_reported_runtime_and_probe_scope(self):
        from scripts.qualify_package_launch import launch_context
        observed = launch_context({"engine": {"kind": "ollama", "release": "test",
                                             "path": "private-path"},
                                   "bounded": {"profile_id": "offered"},
                                   "bind": "127.0.0.1", "workspace_id": "private-id"})
        self.assertEqual(observed["runtime"], {"kind": "ollama", "release": "test"})
        self.assertEqual(observed["reported_chat_profile"], "offered")
        self.assertIsNone(observed["effective_inference_profile"])
        self.assertIsNone(observed["network"]["external_traffic_observed"])
        self.assertNotIn("private", json.dumps(observed))
        self.assertIsNone(launch_context({})["reported_chat_profile"])

    def test_windows_qualifier_rejects_replaced_setup(self):
        with tempfile.TemporaryDirectory() as folder:
            setup, output = Path(folder) / "setup.exe", Path(folder) / "observed.json"
            setup.write_bytes(b"original")

            def replace(report, path, manifest, work):
                path.write_bytes(b"modified")
                for name in qualification_record.REQUIRED["windows-x64"]:
                    report.record(name, True, "simulated")
                return {"version": "0.1.0", "source_commit": "a" * 40,
                        "shared_snapshot_digest": "b" * 64}

            with patch.object(qualify_windows.sys, "platform", "win32"), \
                    patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1"), \
                    patch.object(qualify_windows, "host", return_value={"platform": "Windows"}), \
                    patch.object(qualify_windows, "qualify", side_effect=replace), \
                    contextlib.redirect_stdout(io.StringIO()):
                result = qualify_windows.main(["--setup", str(setup), "--report", str(output),
                                               "--commit-tested", "a" * 40])
            self.assertEqual(result, 1)
            record = json.loads(output.read_text())
            self.assertFalse(record["passed"])
            self.assertIn("bytes changed", record["checks"][-1]["observed"])

    def test_windows_qualifier_records_removed_setup(self):
        with tempfile.TemporaryDirectory() as folder:
            setup, output = Path(folder) / "setup.exe", Path(folder) / "observed.json"
            setup.write_bytes(b"original")
            before = qualification_record.artifact_bytes(setup)

            def remove(report, path, manifest, work):
                path.unlink()
                for name in qualification_record.REQUIRED["windows-x64"]:
                    report.record(name, True, "simulated")
                return {"version": "0.1.0", "source_commit": "a" * 40,
                        "shared_snapshot_digest": "b" * 64}

            with patch.object(qualify_windows.sys, "platform", "win32"), \
                    patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1"), \
                    patch.object(qualify_windows, "host", return_value={"platform": "Windows"}), \
                    patch.object(qualify_windows, "qualify", side_effect=remove), \
                    contextlib.redirect_stdout(io.StringIO()):
                result = qualify_windows.main(["--setup", str(setup), "--report", str(output),
                                               "--commit-tested", "a" * 40])
            self.assertEqual(result, 1)
            record = json.loads(output.read_text())
            self.assertFalse(record["passed"])
            self.assertFalse(record["checks"][-1]["passed"])
            self.assertEqual(record["checks"][-1]["check"], "setup remained unchanged during qualification")
            self.assertEqual(record["packages"][0]["sha256"], before["sha256"])

    def test_macos_floor_refuses_changed_zip_with_the_same_embedded_identity(self):
        import zipfile
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            dmg, archive_path = base / "app.dmg", base / "app.zip"
            dmg.write_bytes(b"dmg")
            identity = {"version": "0.1.0-beta.1", "lane": "macos-arm64", "source_commit": "c" * 40,
                        "shared_snapshot_digest": "a" * 64}
            def write_zip(contents):
                with zipfile.ZipFile(archive_path, "w") as archive:
                    archive.writestr("Refinix.app/Contents/Resources/refinix-build.json",
                                     json.dumps(identity))
                    archive.writestr("Refinix.app/Contents/MacOS/Refinix", contents)
            write_zip(b"first")
            first, floor = base / "first.json", base / "floor.json"
            args = ["--dmg", str(dmg), "--zip", str(archive_path), "--commit-tested", "c" * 40]
            def qualify(report, *args):
                checks = qualification_record.REQUIRED["macos-arm64"]
                for name in ([qualify_macos.FLOOR_CHECK] if args[-1] else checks[:-1]):
                    report.record(name, True, "simulated native check")
            with patch.object(qualify_macos.sys, "platform", "darwin"), \
                    patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1"), \
                    patch.object(qualify_macos, "qualify", side_effect=qualify) as native, \
                    patch.object(qualify_macos, "host", return_value={"macos": "15.0"}), \
                    patch.object(qualify_macos.subprocess, "run"), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(qualify_macos.main(args + ["--report", str(first)]), 0)
                floor_args = args + ["--floor", "--merge", str(first), "--report", str(floor)]
                self.assertEqual(qualify_macos.main(floor_args), 0)
                self.assertTrue(json.loads(floor.read_text())["passed"])
                write_zip(b"changed")
                self.assertEqual(qualify_macos.main(floor_args), 1)
                self.assertEqual(native.call_count, 2)

    def test_macos_public_floor_and_removed_package(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            dmg, archive_path = base / "app.dmg", base / "app.zip"
            dmg.write_bytes(b"dmg")
            archive_path.write_bytes(b"zip")
            identity = {"version": "0.1.0-beta.1", "lane": "macos-arm64", "source_commit": "c" * 40,
                        "shared_snapshot_digest": "a" * 64}
            first, floor = base / "first.json", base / "floor.json"
            args = ["--dmg", str(dmg), "--zip", str(archive_path), "--commit-tested", "d" * 40,
                    "--expect-version", identity["version"]]

            def qualify(report, *args):
                for name in qualification_record.REQUIRED["macos-arm64"]:
                    if (name == qualify_macos.FLOOR_CHECK) == args[-1]:
                        report.record(name, True, "simulated")

            def remove(report, *args):
                qualify(report, *args)
                dmg.unlink()

            with patch.object(qualify_macos.sys, "platform", "darwin"), \
                    patch.dict(os.environ, REFINIX_QUALIFY_DISPOSABLE="1"), \
                    patch.object(qualify_macos, "packaged_identity", return_value=identity), \
                    patch.object(qualify_macos, "qualify", side_effect=qualify) as native, \
                    patch.object(qualify_macos, "host", return_value={"macos": "15.0"}), \
                    patch.object(qualify_macos.subprocess, "run"), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(qualify_macos.main(args + ["--report", str(first)]), 0)
                floor_args = args + ["--floor", "--merge", str(first), "--report", str(floor)]
                self.assertEqual(qualify_macos.main(floor_args), 0)
                self.assertTrue(json.loads(floor.read_text())["passed"])
                native.side_effect = remove
                self.assertEqual(qualify_macos.main(floor_args), 1)
                record = json.loads(floor.read_text())
                self.assertFalse(record["passed"])
                self.assertEqual(record["checks"][-1]["check"],
                                 "packages remained unchanged during qualification")

    def test_deb_real_qualification_preserves_both_install_diagnostics(self):
        # These Linux-only imports are harmless stubs on a non-POSIX test host.
        platform_modules = {name: Mock() for name in ("pwd", "fcntl") if name not in sys.modules}
        with patch.dict(sys.modules, platform_modules):
            import desktop
            from desktop import install_check
            from scripts import qualify_deb

            with tempfile.TemporaryDirectory() as folder:
                report = qualify_deb.Report()
                installed = {"version": "0.1.0"}
                expected = {"version": "0.2.0"}
                command = SimpleNamespace(returncode=0, stdout="", stderr="")
                account = SimpleNamespace(pw_dir=folder, pw_uid=1000, pw_gid=1000)
                with patch.object(desktop, "deb_root", SimpleNamespace(ALLOWED_FIELDS=()), create=True), \
                        patch.object(qualify_deb, "run", return_value=command), \
                        patch.object(qualify_deb, "qa_account", return_value=account), \
                        patch.object(install_check, "installed_identity", return_value=installed), \
                        patch.object(install_check, "completeness_problem", return_value="missing executable"), \
                        patch.object(qualify_package_launch, "launch_check", return_value={
                            "check": "launch", "passed": True, "observed": "simulated"}), \
                        contextlib.redirect_stdout(io.StringIO()):
                    qualify_deb.qualify_real(report, Path(folder) / "app.deb", expected)
                check = next(c for c in report.checks if c["check"] == "installed tree matches its file list")
                self.assertFalse(check["passed"])
                self.assertIn("missing executable", check["observed"])
                self.assertIn("installed build identity differs from the package manifest", check["observed"])


class TestPublicVerifier(unittest.TestCase):
    def fixture(self):
        version = "0.1.0-beta.2"
        folder = verify_public.DOWNLOADS + "v" + version + "/"
        digest = hashlib.sha256(b"fixture").hexdigest()
        release = {"version": version, "checksums": folder + "SHA256SUMS", "lanes": {}}
        cards, sums = [], []
        for lane, formats in verify_public.PUBLISHED.items():
            entry = {"status": "available", "architecture": lane, "os_warning": f"Warning {lane}",
                     "files": []}
            release["lanes"][lane] = entry
            for fmt in formats:
                name = f"{lane}.{fmt}"
                item = {"name": name, "format": fmt, "size": 7, "sha256": digest,
                        "minimum_os": f"Minimum {lane}", "url": folder + name,
                        "first_install": fmt in verify_public.FIRST_INSTALL}
                entry["files"].append(item)
                sums.append(f"{digest}  {name}\n")
                if item["first_install"]:
                    cards.append(f'<article class="build" data-status="available"><p class="dl-req">Needs {item["minimum_os"]} · {lane}</p>'
                                 f'<p class="dl-warn">{entry["os_warning"]}</p><a href="{item["url"]}">Get</a></article>')
        return release, "".join(cards), "".join(sums)

    def verify_fixture(self, release, page, sums, keep=None, expect_site=None):
        def fixture_download(url, target, size, digest):
            target.write_bytes(b"fixture")
            return size, digest, url

        with patch.object(verify_public, "fetch", side_effect=[
                (page.encode(), ""), (json.dumps(release).encode(), ""), (sums.encode(), "")]) as fetch, \
                patch.object(verify_public, "download", side_effect=fixture_download) as download, \
                contextlib.redirect_stdout(io.StringIO()):
            result = verify_public.check("https://example.test", expect_site, keep,
                                         release["version"])
        return result, fetch.call_count, download.call_count

    def test_complete_inventory_and_cards_pass_with_verified_output(self):
        with tempfile.TemporaryDirectory() as root:
            keep = Path(root) / "packages"
            result, requests, downloads = self.verify_fixture(*self.fixture(), keep=keep)
            self.assertTrue(result["passed"], result)
            self.assertEqual((requests, downloads), (3, 4))
            self.assertEqual(len(list(keep.iterdir())), 4)
            self.assertEqual(list(Path(root).iterdir()), [keep])

    def test_identity_mismatch_and_zero_available_lanes_stop_before_download(self):
        release, page, sums = self.fixture()
        with tempfile.TemporaryDirectory() as root:
            expected = Path(root)
            (expected / "index.html").write_text("wrong bytes")
            (expected / "release.json").write_text(json.dumps(release))
            result, requests, downloads = self.verify_fixture(release, page, sums, expect_site=expected)
            self.assertFalse(result["passed"])
            self.assertEqual((requests, downloads), (2, 0))
        release["lanes"] = {}
        result, requests, downloads = self.verify_fixture(release, page, sums)
        self.assertFalse(result["passed"])
        self.assertEqual((requests, downloads), (2, 0))

    def test_rejects_unsafe_duplicate_names_and_existing_output(self):
        for name in ("../outside", "C:/outside", "CON.exe", "windows-x64.exe", "bad\\name"):
            with self.subTest(name=name):
                release, page, sums = self.fixture()
                item = release["lanes"]["macos-arm64"]["files"][0]
                item["url"] = item["url"].replace(item["name"], name)
                item["name"] = name
                result, requests, downloads = self.verify_fixture(release, page, sums)
                self.assertFalse(result["passed"])
                self.assertEqual((requests, downloads), (2, 0))
        with tempfile.TemporaryDirectory() as root:
            keep = Path(root)
            existing = keep / "windows-x64.exe"
            existing.write_bytes(b"preserve")
            result, requests, downloads = self.verify_fixture(*self.fixture(), keep=keep)
            self.assertFalse(result["passed"])
            self.assertEqual((requests, downloads), (2, 0))
            self.assertEqual(existing.read_bytes(), b"preserve")

    def test_card_labels_cannot_be_moved_or_omitted(self):
        release, page, sums = self.fixture()
        for broken in (page.replace("Minimum linux-x64", "Minimum windows-x64"),
                       page.replace('<p class="dl-warn">Warning linux-x64</p>', '') +
                       '<p class="dl-warn">Warning linux-x64</p>'):
            result, requests, downloads = self.verify_fixture(release, broken, sums)
            self.assertFalse(result["passed"])
            self.assertEqual((requests, downloads), (2, 0))

    def test_checksum_grammar_and_inventory(self):
        release, page, sums = self.fixture()
        digest = hashlib.sha256(b"fixture").hexdigest()
        self.assertEqual(verify_public.parse_sums(f"# comment\n{digest} *Refinix.zip\n".encode()),
                         {"Refinix.zip": digest})
        for broken in (sums + sums, sums + "invalid\n", sums.replace(digest, "0" * 64, 1)):
            result, requests, downloads = self.verify_fixture(release, page, broken)
            self.assertFalse(result["passed"])
            self.assertEqual((requests, downloads), (3, 0))

    def test_transport_and_download_failures_leave_no_files(self):
        digest = hashlib.sha256(b"fixture").hexdigest()
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "package.zip"
            with patch.object(verify_public.urllib.request, "build_opener") as opener:
                with self.assertRaises(ValueError):
                    verify_public.download("http://github.com/package.zip", target, 7, digest)
                opener.assert_not_called()
            self.assertFalse(target.exists())
            handler = verify_public.StrictRedirect(verify_public.ASSET_HOSTS)
            for url in ("http://github.com/file", "https://untrusted.test/file"):
                with self.assertRaises(ValueError):
                    handler.redirect_request(None, None, 302, "", {}, url)
            for stream in ([b"short", b""], [b"fixture", b"too long"],
                           [b"fixtur", OSError("interrupted")]):
                response = Mock()
                response.__enter__ = Mock(return_value=response)
                response.__exit__ = Mock(return_value=False)
                response.read.side_effect = stream
                with patch.object(verify_public, "open_https", return_value=response):
                    with self.assertRaises((ValueError, OSError)):
                        verify_public.download("https://github.com/package.zip", target, 7, digest)
                self.assertEqual(list(Path(root).iterdir()), [])


    def test_verified_download_is_published_without_replacing_an_existing_file(self):
        digest = hashlib.sha256(b"fixture").hexdigest()
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "Refinix.zip"
            response = Mock()
            response.__enter__ = Mock(return_value=response)
            response.__exit__ = Mock(return_value=False)
            response.geturl.return_value = "https://release-assets.githubusercontent.com/package.zip"
            with patch.object(verify_public, "open_https", return_value=response):
                response.read.side_effect = [b"fixture", b""]
                self.assertEqual(verify_public.download("https://github.com/package.zip", target, 7, digest),
                                 (7, digest, response.geturl()))
                self.assertEqual(target.read_bytes(), b"fixture")
                target.write_bytes(b"keep me")
                response.read.side_effect = [b"fixture", b""]
                with self.assertRaises(FileExistsError):
                    verify_public.download("https://github.com/package.zip", target, 7, digest)
                self.assertEqual(target.read_bytes(), b"keep me")
                self.assertEqual(list(Path(root).iterdir()), [target])
