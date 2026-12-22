"""The release and feed workflows keep their triggers, permissions and pins.

Text checks with the standard library only (no YAML parser is installed in
CI): every action is pinned to a full commit SHA; the Beta package workflow
is manual, read-only and never publishes; the feed workflows share one queue,
deploy Pages explicitly from exactly the signed commit, keep signing secrets
out of the deploy and live-check jobs, and never force over a moved branch.

    python3 -m unittest scripts.test_workflows -v
"""

from __future__ import annotations

import re
import json
import contextlib
import io
import importlib.metadata
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
WORKFLOWS = REPO / ".github" / "workflows"
DISTRIBUTION = REPO / "deploy" / "distribution" / "workflows"
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*(\S+)", re.M)


def jobs(text: str) -> dict[str, str]:
    """Each job's block, split on two-space-indented job keys under `jobs:`."""
    body = text.split("\njobs:\n", 1)[1]
    found, name, lines = {}, None, []
    for line in body.splitlines():
        match = re.match(r"^  ([a-z][a-z0-9-]*):\s*$", line)
        if match:
            if name:
                found[name] = "\n".join(lines)
            name, lines = match.group(1), []
        elif name:
            lines.append(line)
    if name:
        found[name] = "\n".join(lines)
    return found


class TestRegressionGates(unittest.TestCase):
    def test_only_missing_local_windows_link_privilege_can_skip(self):
        from fixtures import test_support
        target = REPO / "fixtures"
        link = target / "uncreated-link"
        for platform, native, code, expected in (
                ("nt", "0", 1314, unittest.SkipTest),
                ("nt", "1", 1314, OSError),
                ("nt", "0", 5, OSError),
                ("posix", "0", 1314, OSError)):
            error = OSError("fixture creation failed")
            error.winerror = code
            with self.subTest(platform=platform, native=native, code=code), \
                    patch.object(test_support, "os") as host, \
                    patch.object(Path, "symlink_to", side_effect=error):
                host.name = platform
                host.environ = {"REFINIX_NATIVE_WINDOWS": native}
                with self.assertRaises(expected):
                    test_support.fixture_symlink(link, target)

    def test_skips_remain_visible_and_native_coverage_is_required(self):
        from scripts import desktop_checks as checks

        class Fixture(unittest.TestCase):
            def test_ok(self):
                pass

            @unittest.skip("simulated missing platform")
            def test_missing(self):
                pass

        for name, methods, expected in (
                ("test_lifecycle", ["test_ok"], True),
                ("test_lifecycle", ["test_missing"], False),
                ("test_lifecycle", ["test_ok", "test_missing"], True),
                ("test_update_windows_native", ["test_ok", "test_missing"], False)):
            stream = io.StringIO()
            suite = unittest.TestSuite(Fixture(m) for m in methods)
            with self.subTest(name=name, methods=methods), \
                    patch.object(unittest.defaultTestLoader, "loadTestsFromName", return_value=suite), \
                    contextlib.redirect_stderr(stream), contextlib.redirect_stdout(stream):
                self.assertEqual(checks.run_suite(name), expected)
                if "test_missing" in methods:
                    self.assertIn("simulated missing platform", stream.getvalue())
                    self.assertIn("skipped 1", stream.getvalue())
        with patch.object(unittest.defaultTestLoader, "loadTestsFromName",
                          return_value=unittest.TestSuite()), self.assertRaises(ValueError):
            checks.run_suite("test_review_fixes")

    def test_only_same_repository_dev_can_target_main(self):
        text = (WORKFLOWS / "pr-flow-guard.yml").read_text(encoding="utf-8")
        self.assertIn("shell: python", text)
        self.assertNotIn("actions/checkout", text)
        for key, expression in {
                "BASE_REF": "github.base_ref", "HEAD_REF": "github.head_ref",
                "BASE_REPO_ID": "github.event.pull_request.base.repo.id",
                "HEAD_REPO_ID": "github.event.pull_request.head.repo.id"}.items():
            self.assertIn(key + ": $" + "{{ " + expression + " }}", text)
        code = textwrap.dedent(text.split("        run: |\n", 1)[1])
        valid = dict(BASE_REF="main", HEAD_REF="dev", BASE_REPO_ID="42", HEAD_REPO_ID="42")
        for change in ({}, {"HEAD_REPO_ID": "7"}, {"HEAD_REPO_ID": ""},
                       {"BASE_REPO_ID": "", "HEAD_REPO_ID": ""},
                       {"HEAD_REF": "topic"}, {"BASE_REF": "dev"}):
            with self.subTest(change=change):
                result = subprocess.run([sys.executable, "-c", code],
                                        env={**os.environ, **valid, **change},
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, int(bool(change)), result.stderr)
                if change:
                    self.assertIn("Only this repository", result.stderr)

    def test_every_desktop_suite_is_assigned_and_scheduled(self):
        from scripts import desktop_checks as checks
        checks.inventory()
        offline = set(checks.selection("offline"))
        self.assertEqual(offline, {p.stem for p in checks.DESKTOP.glob("test_*.py")}
                         - {"test_update_windows_native"})
        self.assertIn("test_review_fixes", offline)
        ci = jobs((WORKFLOWS / "ci.yml").read_text(encoding="utf-8"))["ci"]
        self.assertIn("run: python -m scripts.desktop_checks offline", ci)
        native = jobs((WORKFLOWS / "qualify.yml").read_text(encoding="utf-8"))["lane"]
        self.assertIn('python -m scripts.desktop_checks "${{ matrix.lane }}" || status=1', native)
        self.assertIn("python -m unittest desktop.test_deb_root", native)
        self.assertIn("backend.coordinator.test_credentials.CredentialManagerBackend", native)
        self.assertIn("backend.coordinator.test_ownership_admission.TestAliases", native)
        self.assertIn("backend.coordinator.test_repo_windows.TestLiveWindowsDevice", native)
        self.assertIn("python -m unittest -v backend.coordinator.test_app_archive || status=1", native)
        for lane in ("macos-arm64", "windows-x64", "linux-x64"):
            self.assertIn(f'"lane": "{lane}"', native)
            self.assertEqual("test_update_windows_native" in checks.selection(lane),
                             lane == "windows-x64")

    def test_unassigned_or_deleted_suite_fails_the_inventory(self):
        from scripts import desktop_checks as checks
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path in checks.DESKTOP.glob("test_*.py"):
                (root / path.name).touch()
            checks.inventory(root)
            extra = root / "test_unassigned.py"
            extra.touch()
            with self.assertRaisesRegex(ValueError, "test_unassigned"):
                checks.inventory(root)
            extra.unlink()
            (root / "test_review_fixes.py").unlink()
            with self.assertRaisesRegex(ValueError, "test_review_fixes"):
                checks.inventory(root)


class TestPins(unittest.TestCase):
    def test_every_action_is_pinned_to_a_commit(self):
        files = list(WORKFLOWS.glob("*.yml")) + list(DISTRIBUTION.glob("*.yml"))
        self.assertTrue(files)
        for path in files:
            for action in USES.findall(path.read_text(encoding="utf-8")):
                with self.subTest(file=path.name, action=action):
                    if action.startswith("./.github/actions/"):
                        # This repository's own composite action, at the same commit.
                        self.assertTrue((REPO / action[2:] / "action.yml").is_file())
                        continue
                    self.assertRegex(action, r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")

    def test_no_job_level_env_uses_the_runner_context(self):
        # GitHub rejects the whole file ("Unrecognized named-value: 'runner'"):
        # the runner context exists only inside steps (observed on the
        # 1b6936f push, 2026-10-08, for release.yml and package.yml).
        for path in WORKFLOWS.glob("*.yml"):
            for name, block in jobs(path.read_text(encoding="utf-8")).items():
                env = re.search(r"^    env:\n((?:      .*\n)+)", block + "\n", re.M)
                with self.subTest(file=path.name, job=name):
                    self.assertNotIn("runner.", env.group(1) if env else "")

    def test_ubuntu_exposes_only_its_toolkit_bindings(self):
        from fixtures.test_support import fixture_symlink
        action = (REPO / ".github/actions/refinix-python/action.yml").read_text()
        self.assertNotIn("--system-site-packages", action)
        if os.name == "nt":
            with tempfile.TemporaryDirectory() as probe:
                folder = Path(probe)
                (folder / "target").mkdir()
                fixture_symlink(folder / "link", folder / "target", directory=True)
        code = textwrap.dedent(action.split("<<'PY'\n", 1)[1].split("\n        PY", 1)[0])
        with tempfile.TemporaryDirectory() as folder:
            system, destination = Path(folder) / "system", Path(folder) / "venv"
            system.mkdir()
            destination.mkdir()
            for name in ("gi", "cairo", "boto3", "OpenSSL"):
                (system / name).mkdir()
            metadata = ("PyGObject-3.48.2.egg-info", "pycairo-1.25.1.egg-info")
            for name, version, folder_name in (("PyGObject", "3.48.2", metadata[0]),
                                                ("pycairo", "1.25.1", metadata[1])):
                (system / folder_name).mkdir()
                (system / folder_name / "PKG-INFO").write_text(
                    f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n")
            def paths(value):
                return system if value == "/usr/lib/python3/dist-packages" else Path(value)
            with patch("pathlib.Path", side_effect=paths), \
                    patch("sysconfig.get_path", return_value=str(destination)):
                exec(code, {})
            self.assertEqual({p.name for p in destination.iterdir()}, {"gi", "cairo", *metadata})
            distributions = {d.metadata["Name"]: d.version for d in
                             importlib.metadata.Distribution.discover(path=[str(destination)])}
            self.assertEqual(distributions, {"PyGObject": "3.48.2", "pycairo": "1.25.1"})
            for name in ("gi", "cairo"):
                self.assertEqual((destination / name).resolve(), (system / name).resolve())
            (system / "cairo").rmdir()
            destination = Path(folder) / "missing-binding"
            destination.mkdir()
            with patch("pathlib.Path", side_effect=paths), \
                    patch("sysconfig.get_path", return_value=str(destination)), \
                    self.assertRaisesRegex(SystemExit, "Ubuntu binding missing"):
                exec(code, {})


class TestBetaPackages(unittest.TestCase):
    text = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")

    def test_started_by_hand_only_and_read_only(self):
        triggers = self.text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
        self.assertIn("workflow_dispatch:", triggers)
        for other in ("push:", "pull_request", "schedule:", "workflow_run"):
            self.assertNotIn(other, triggers)
        self.assertRegex(self.text, r"\npermissions:\n  contents: read\n")
        self.assertNotIn("contents: write", self.text)

    def test_it_builds_only_the_designated_main_commit(self):
        check = jobs(self.text)["check"]
        self.assertIn('[ "$GITHUB_REF" = "refs/heads/main" ]', check)
        self.assertIn('[ "$GITHUB_SHA" = "$REFINIX_COMMIT" ]', check)
        self.assertIn("release.parse", check)

    def test_it_never_publishes(self):
        for word in ("gh release", "softprops/", "upload-release", "git push", "git tag",
                     "deploy-pages"):
            self.assertNotIn(word, self.text)

    def test_the_ubuntu_build_has_the_shared_python_library(self):
        # PyInstaller refuses Ubuntu's system Python without libpython3.12
        # (observed in an Ubuntu 24.04 container, 2026-10-08).
        for name in ("release.yml", "package.yml"):
            self.assertIn("libpython3.12",
                          (WORKFLOWS / name).read_text(encoding="utf-8"), name)

    def test_the_ubuntu_qualification_runs_on_the_built_package_as_root(self):
        package = jobs(self.text)["package"]
        self.assertIn("sudo env REFINIX_QUALIFY_DISPOSABLE=1", package)
        self.assertIn("scripts/qualify_deb.py --real out/refinix_*_amd64.deb", package)
        # Release tooling is installed after the build, never into the package.
        self.assertLess(package.index("desktop/build.py --channel beta"),
                        package.index("requirements-release.lock"))
        # Tests that sign throwaway feeds run only once that lock is installed.
        self.assertLess(package.index("requirements-release.lock"),
                        package.index("desktop.test_deb_root"))

    def test_every_lane_is_qualified_on_its_exact_bytes(self):
        package = jobs(self.text)["package"]
        self.assertIn('{"lane": "macos-arm64", "runner": "macos-15"', self.text)
        self.assertIn("scripts/qualify_windows.py --setup out/", package)
        self.assertIn("scripts/qualify_macos.py --dmg out/", package)
        self.assertIn("uses: ./.github/actions/refinix-python", package)
        self.assertNotIn("setup-python", self.text)
        floor = jobs(self.text)["macos-floor"]
        self.assertIn("runs-on: ${{ inputs.macos_floor_runner }}", floor)
        self.assertIn("--floor", floor)
        self.assertIn("--macos-minimum", package)
        # Public builds are never --scratch.
        self.assertNotIn("--scratch", self.text)

    def test_signing_secrets_appear_only_in_the_signing_environment_job(self):
        package = jobs(self.text)["package"]
        self.assertIn("'beta-sign'", package)
        self.assertNotIn("secrets.", jobs(self.text)["check"])


class TestQualificationAndPublicChecks(unittest.TestCase):
    def test_missing_reports_and_failed_mac_checks_fail_the_summary(self):
        from scripts.qualification_record import REQUIRED
        from scripts.qualify_update_journey import OUTCOMES, inputs
        text = (WORKFLOWS / "qualify.yml").read_text()
        summary = text.split("      - name: Summarise\n", 1)[1]
        code = textwrap.dedent(summary.split("          python - <<'PY'\n", 1)[1]
                               .split("          PY\n", 1)[0])
        checks = [{"check": name, "passed": True} for name in REQUIRED["macos-arm64"]
                  if name != "packaged app starts on the oldest supported macOS runner"]
        for failure in (None, "missing journey", "failed mac check", "missing mac check",
                        "old commit", "string pass", "partial", "changed bytes", "wrong lane",
                        "missing bundle", "corrupt native", "duplicate key", "non-object native"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                reports = Path(folder) / "reports"
                reports.mkdir()
                native = {"checks": [dict(c) for c in checks], "passed": False,
                          "commit_tested": "current"}
                old = Path(folder) / "build-901" / "old.zip"
                old.parent.mkdir()
                old.write_bytes(b"old")
                bundle = Path(folder) / "bundle-N1.zip"
                bundle.write_bytes(b"new")
                journey = {"checks": [{"check": n, "passed": True} for n in OUTCOMES.values()],
                           "passed": True, "commit_tested": "current", "old": "N", "new": "N1",
                           "kind": "update-journey", "lane": "macos-arm64", "complete": True,
                           "journeys": ["update", "rollback", "interrupt"], "inputs": inputs(old, bundle)}
                if failure == "partial":
                    journey["journeys"].remove("interrupt")
                elif failure == "changed bytes":
                    bundle.write_bytes(b"different")
                elif failure == "missing bundle":
                    bundle.unlink()
                elif failure == "wrong lane":
                    journey["lane"] = "windows-x64"
                if failure == "failed mac check":
                    native["checks"][0]["passed"] = False
                elif failure == "missing mac check":
                    native["checks"].pop()
                elif failure == "old commit":
                    native["commit_tested"] = "older"
                elif failure == "string pass":
                    journey["passed"] = "true"
                native_text = {"corrupt native": "{", "duplicate key": '{"checks": [], "checks": []}',
                               "non-object native": "[]"}.get(failure, json.dumps(native))
                malformed = failure in ("corrupt native", "duplicate key", "non-object native")
                lane = "windows-x64" if malformed else "macos-arm64"
                native_name = "windows-n.json" if malformed else "macos-n-partial.json"
                if malformed:
                    windows_old = old.with_suffix(".exe")
                    old.rename(windows_old)
                    journey["lane"] = lane
                    journey["inputs"] = inputs(windows_old, bundle)
                (reports / native_name).write_text(native_text)
                if failure != "missing journey":
                    (reports / "journey.json").write_text(json.dumps(journey))
                result = subprocess.run([sys.executable, "-c", code], cwd=REPO,
                                        env={**os.environ, "Q": folder,
                                             "OLD": "N", "NEW": "N1", "LANE": lane,
                                             "GITHUB_SHA": "current"},
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, failure is None,
                                 result.stdout + result.stderr)
                if malformed:
                    self.assertIn(f"FAILED {native_name}", result.stdout)
                    self.assertIn("journey.json: 3/3 passed", result.stdout)

    def test_qualification_failures_propagate_and_artifacts_are_kept(self):
        text = (WORKFLOWS / "qualify.yml").read_text()
        self.assertNotIn("|| true", text)
        self.assertIn("if: always()", text.split("actions/upload-artifact@", 1)[1])

    def test_native_qualification_runs_only_when_asked_and_only_private_builds(self):
        text = (WORKFLOWS / "qualify.yml").read_text(encoding="utf-8")
        triggers = text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
        self.assertIn('      - "qualify/**"', triggers)
        self.assertIn("workflow_dispatch:", triggers)
        for other in ("pull_request", "schedule:", "branches:\n      - main"):
            self.assertNotIn(other, triggers)
        self.assertRegex(text, r"\npermissions:\n  contents: read\n")
        self.assertNotIn("secrets.", text)
        self.assertIn("desktop/build.py --channel beta --scratch", text)
        self.assertIn("stage --fixture", text)
        for script in ("qualify_update_journey.py", "qualify_sandbox.py", "qualify_deb.py",
                       "qualify_windows.py", "qualify_macos.py"):
            self.assertIn(script, text)

    def test_public_verification_is_anonymous_and_read_only(self):
        text = (WORKFLOWS / "verify-public.yml").read_text(encoding="utf-8")
        self.assertRegex(text, r"\npermissions:\n  contents: read\n")
        for word in ("secrets.", "GH_TOKEN", "github.token", "gh release"):
            self.assertNotIn(word, text)
        self.assertIn("scripts/verify_public.py", text)
        # OS warnings contain arrows; Windows' redirected stdout defaults to cp1252.
        self.assertIn('PYTHONUTF8: "1"', jobs(text)["install"])

    def test_live_feed_verifiers_install_their_contract_dependencies(self):
        # The default HTTPS pool imports provisioning -> db -> pydantic.
        # The contract lock's native wheel requires Linux CPython 3.13.
        paths = [WORKFLOWS / "verify-public.yml",
                 DISTRIBUTION / "advance-feed.yml", DISTRIBUTION / "refresh-feed.yml"]
        for path in paths:
            block = jobs(path.read_text())["site" if path.parent == WORKFLOWS else "live"]
            with self.subTest(workflow=path.name):
                pins = set()
                for lock in re.findall(r"-r ([^\s\\]+)", block):
                    text = (REPO / lock.removeprefix("tooling/")).read_text()
                    pins.update(re.findall(r"^([\w-]+)==", text, re.M))
                self.assertTrue({"pydantic", "pydantic-core", "tuf", "urllib3",
                                 "securesystemslib"}.issubset(pins), pins)
                self.assertIn('python-version: "3.13"', block)
                self.assertIn("--require-hashes", block)


class TestPackageLocks(unittest.TestCase):
    """A packaging workflow installs exactly the locks the packaging plan ships
    and builds with for that lane: a missing lock is a package without, say,
    its update client, and PyInstaller would build it without complaint."""

    def test_each_lane_installs_the_packaging_plan_locks(self):
        import sys
        sys.path.insert(0, str(REPO))
        from desktop import packaging_plan
        for name in ("release.yml", "package.yml"):
            text = (WORKFLOWS / name).read_text(encoding="utf-8")
            for lane, locks in re.findall(
                    r'\{"lane": "([a-z0-9-]+)", "runner": "[^"]+",\s*"locks": "([^"]+)"\}',
                    text):
                with self.subTest(workflow=name, lane=lane):
                    entry = packaging_plan.LANES[lane]
                    self.assertEqual(sorted(locks.split()),
                                     sorted(entry.locks + entry.build_locks))


class TestFeedWorkflows(unittest.TestCase):
    def read(self, name):
        return (DISTRIBUTION / name).read_text(encoding="utf-8")

    @unittest.skipUnless(os.name == "posix", "requires Bash and POSIX 0700/0600 permissions")
    def test_temporary_signing_keys_are_private_and_removed_on_exit(self):
        check = '''
"$CHECK_PYTHON" - "$keys" <<'PY'
import stat, sys
from pathlib import Path
p = Path(sys.argv[1])
assert stat.S_IMODE(p.stat().st_mode) == 0o700
for name in ("snapshot.pem", "timestamp.pem"):
    assert stat.S_IMODE((p / name).stat().st_mode) == 0o600
(p.parent / "created-key-directory").write_text(str(p))
PY
'''
        for name in ("advance-feed.yml", "refresh-feed.yml"):
            setup = re.search(r"(?ms)^          umask 077\n.*?(?=^          before=)",
                              self.read(name)).group()
            for exit_code in (0, 23):
                with self.subTest(workflow=name, exit_code=exit_code):
                    with tempfile.TemporaryDirectory() as folder:
                        result = subprocess.run(
                            ["bash", "-e", "-c", textwrap.dedent(setup)
                             + check + f"exit {exit_code}\n"],
                            env={"PATH": os.environ["PATH"], "RUNNER_TEMP": folder,
                                 "CHECK_PYTHON": sys.executable,
                                 "SNAPSHOT_KEY": "synthetic snapshot fixture",
                                 "TIMESTAMP_KEY": "synthetic timestamp fixture"},
                            capture_output=True, text=True)
                        self.assertEqual(result.returncode, exit_code, result.stderr)
                        created = Path((Path(folder) / "created-key-directory").read_text())
                        self.assertEqual(created.parent, Path(folder))
                        self.assertFalse(created.exists())

    def test_every_deploy_and_feed_change_shares_one_queue(self):
        for name in ("deploy-site.yml", "advance-feed.yml", "refresh-feed.yml"):
            with self.subTest(name=name):
                text = self.read(name)
                self.assertRegex(text, r"concurrency:\n  group: beta-feed\n"
                                       r"  cancel-in-progress: false")
                self.assertRegex(text, r"\npermissions:\n  contents: read\n")

    def test_pages_is_deployed_explicitly_from_the_signed_commit(self):
        for name in ("advance-feed.yml", "refresh-feed.yml"):
            with self.subTest(name=name):
                parts = jobs(self.read(name))
                self.assertIn("contents: write", parts["sign"])
                self.assertNotIn("pages: write", parts["sign"])
                deploy = parts["deploy"]
                if "package" in parts:
                    package = parts["package"]
                    self.assertIn("needs: sign", package)
                    self.assertIn("ref: ${{ needs.sign.outputs.commit }}", package)
                    self.assertIn("actions/upload-pages-artifact@", package)
                    self.assertNotIn("secrets.", package)
                    self.assertNotIn("pages: write", package)
                    self.assertIn("needs: package", deploy)
                else:
                    self.assertIn("ref: ${{ needs.sign.outputs.commit }}", deploy)
                self.assertIn("pages: write", deploy)
                self.assertIn("id-token: write", deploy)
                self.assertIn("actions/deploy-pages@", deploy)
                for job in ("deploy", "live"):
                    self.assertNotIn("secrets.", parts[job], job)
                live = parts["live"]
                self.assertIn("--trust-root", live)
                # Exactly the signed commit's feed, never merely a valid one.
                self.assertIn("ref: ${{ needs.sign.outputs.commit }}", live)
                self.assertIn("update_repository.py expected", live)
                self.assertIn("--expect", live)

    def test_signing_never_forces_over_a_moved_branch(self):
        for name in ("advance-feed.yml", "refresh-feed.yml"):
            with self.subTest(name=name):
                sign = jobs(self.read(name))["sign"]
                self.assertIn('--force-with-lease="main:$before"', sign)
                self.assertNotIn("--force ", sign)
                self.assertNotIn("reset --hard", sign)

    def test_advancing_needs_a_reviewer_environment_and_refreshing_runs_daily(self):
        advance = self.read("advance-feed.yml")
        self.assertIn("environment: beta-publish", advance)
        self.assertIn("--packages-url", advance)
        self.assertIn("--feed-config", advance)
        self.assertIn("verify_public.py", advance)
        refresh = self.read("refresh-feed.yml")
        self.assertIn("environment: beta-feed-refresh", refresh)
        self.assertRegex(refresh, r"schedule:\n    - cron: ")
        self.assertIn("--monitor", refresh)
        alert = jobs(refresh)["alert"]
        self.assertIn("issues: write", alert)
        self.assertIn("needs: [sign, package, deploy, live]", alert)

    def test_the_site_deploy_never_replaces_a_newer_tree(self):
        deploy = self.read("deploy-site.yml")
        self.assertIn("git ls-remote", deploy)
        self.assertIn("skip=1", deploy)


if __name__ == "__main__":
    unittest.main(verbosity=2)
