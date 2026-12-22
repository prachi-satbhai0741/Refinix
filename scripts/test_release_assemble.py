"""Release assembly: one commit, agreeing identities, unsigned Beta with truthful fields,
every published file bound to a passing native qualification record.

    python3 -m unittest scripts.test_release_assemble -v
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from backend.coordinator import release
from scripts import qualification_record
from scripts import release_assemble as assembly

COMMIT = "c" * 40
VERSION = "0.1.0-beta.1"
RUN = {"headSha": COMMIT, "event": "workflow_dispatch", "workflowName": "Beta packages",
       "conclusion": "success"}
LANE_FILES = {"macos-arm64": ("dmg", "zip"), "windows-x64": ("exe",), "linux-x64": ("deb",)}
HOSTS = {"linux-x64": {"os_release": "Ubuntu 24.04"},
         "windows-x64": {"platform": "Windows-11"},
         "macos-arm64": {"first": {"macos": "15.0"}, "floor": {"macos": "14.0"}}}


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.base = Path(self.dir.name)
        self.ci = self.base / "ci"
        self.ci.mkdir()
        self.mac_checks = []

    def package(self, lane, fmt, *, signing="unsigned", seal=None, name=None, **identity):
        lane_folder = self.ci / lane
        lane_folder.mkdir(exist_ok=True)
        name = name or (release.dmg_name(VERSION) if fmt == "dmg"
                        else release.asset_name(VERSION, lane, fmt))
        path = lane_folder / name
        path.write_bytes(f"{name} bytes".encode())
        embedded = {"version": VERSION, "channel": "beta", "maturity": "beta",
                    "bundle_build": 8, "source_commit": COMMIT,
                    "shared_snapshot_digest": "s" * 64, "trust_root": "r" * 64,
                    "update_feed": "f" * 64, "schema_version": 15, "lane": lane,
                    "signing": signing, "publishable": True,
                    "install_capability": "provisional",
                    "publisher": "ABCDE12345" if signing == "developer-id" else None,
                    **identity}
        if seal is None and lane == "macos-arm64" and signing == "unsigned":
            seal = "ad-hoc"
        record = {"artifact": name, "size": path.stat().st_size,
                  "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "lane": lane,
                  "minimum_os": "x", "seal": seal, "signing": signing,
                  "embedded_identity": embedded}
        Path(f"{path}.manifest.json").write_text(json.dumps(record))
        return path

    def qualify(self, lane, paths=None, **changes):
        """A passing release-bytes record for `lane`'s files, as they are now."""
        folder = self.ci / lane
        paths = paths or sorted(p for p in folder.iterdir()
                                if not p.name.endswith(".json"))
        checks = [{"check": name, "passed": True, "observed": "ok"}
                  for name in qualification_record.REQUIRED[lane]]
        record = qualification_record.build(
            lane=lane, host=HOSTS[lane], checks=checks, commit_tested=COMMIT,
            packages=[qualification_record.package_entry(p) for p in paths])
        record.update(changes)
        (folder / qualification_record.REPORT_NAME[lane]).write_text(json.dumps(record))
        return record

    def full_set(self, **kwargs):
        for lane, formats in LANE_FILES.items():
            for fmt in formats:
                self.package(lane, fmt, **kwargs.get(lane, {}))
            self.qualify(lane)

    def rebuild(self, path):
        """New bytes with a matching build record: what a later build leaves
        beside an earlier build's qualification report."""
        path.write_bytes(b"rebuilt " + path.read_bytes())
        manifest = Path(f"{path}.manifest.json")
        record = json.loads(manifest.read_text())
        record.update(size=path.stat().st_size,
                      sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        manifest.write_text(json.dumps(record))

    def mac_check(self, path, team, signing):
        self.mac_checks.append((path.suffix, team, signing))
        return None

    def assemble(self, **kwargs):
        values = dict(version=VERSION, commit=COMMIT, run=dict(RUN), inputs=[self.ci],
                      out=self.base / "out", mac_check=self.mac_check)
        values.update(kwargs)
        return assembly.assemble(**values)


class TestUnsignedBeta(Base):
    def test_a_consistent_unsigned_beta_set_is_publishable_and_truthful(self):
        self.full_set()
        site = self.assemble()
        self.assertEqual(site["name"], "Refinix Beta 0.1")
        self.assertEqual(site["device_testing"], "pending")
        for lane, entry in site["lanes"].items():
            with self.subTest(lane=lane):
                self.assertEqual(entry["status"], "available")
                self.assertEqual(entry["signing"], "unsigned")
                self.assertFalse(entry["notarized"])
                self.assertEqual(entry["device_testing"], "pending")
                self.assertEqual(entry["install_capability"], "provisional")
                self.assertTrue(entry["os_warning"])
        self.assertIn("Open Anyway", site["lanes"]["macos-arm64"]["os_warning"])
        self.assertIn("Smart App Control", site["lanes"]["windows-x64"]["os_warning"])
        self.assertEqual(site["lanes"]["macos-arm64"]["seal"], "ad-hoc")
        firsts = {f["name"]: f["first_install"] for lane in site["lanes"].values()
                  for f in lane["files"]}
        self.assertEqual(firsts, {release.dmg_name(VERSION): True,
                                  release.asset_name(VERSION, "macos-arm64", "zip"): False,
                                  release.asset_name(VERSION, "windows-x64", "exe"): True,
                                  release.asset_name(VERSION, "linux-x64", "deb"): True})
        out = self.base / "out"
        self.assertEqual(len((out / "SHA256SUMS").read_text().splitlines()), 4)
        for name in qualification_record.REPORT_NAME.values():
            self.assertTrue((out / name).is_file(), name)
        self.assertEqual(sorted(self.mac_checks),
                         [(".dmg", None, "unsigned"), (".zip", None, "unsigned")])
        notes = (out / "RELEASE-NOTES.md").read_text()
        self.assertIn("# Refinix Beta 0.1", notes)
        self.assertIn("Testing on people's own computers is still pending", notes)
        self.assertIn("Open Anyway", notes)
        self.assertNotIn("tester preview", notes.lower())
        self.assertNotIn("accepted", notes.lower())
        commands = (out / "PUBLISH-COMMANDS.md").read_text()
        self.assertIn("--draft \\", commands)
        self.assertNotIn("--prerelease", commands)
        self.assertIn(f"--target {COMMIT}", commands)

    def test_changed_bytes_mismatched_identity_or_private_builds_are_refused(self):
        cases = {
            "changed bytes": lambda: (self.ci / "linux-x64" /
                                      release.asset_name(VERSION, "linux-x64", "deb")
                                      ).write_bytes(b"changed"),
            "another source": lambda: self.package("windows-x64", "exe",
                                                   shared_snapshot_digest="t" * 64),
            "a scratch build": lambda: self.package("windows-x64", "exe", publishable=False),
            "an older identity without publishable": lambda: self.package(
                "windows-x64", "exe", publishable=None),
            "a signing its lane cannot carry": lambda: self.package(
                "linux-x64", "deb", signing="developer-id"),
            "an unsealed unsigned mac": lambda: [self.package("macos-arm64", fmt, seal="none")
                                                 for fmt in ("dmg", "zip")],
            "a capability the maturity forbids": lambda: self.package(
                "windows-x64", "exe", install_capability="preview-test"),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                self.setUp()
                self.full_set()
                change()
                with self.assertRaises(assembly.AssemblyError):
                    self.assemble()

    def test_a_broken_ad_hoc_seal_is_refused(self):
        self.full_set()
        with self.assertRaises(assembly.AssemblyError) as caught:
            self.assemble(mac_check=lambda path, team, signing:
                          "codesign --verify: invalid signature")
        self.assertIn("codesign", str(caught.exception))

    def test_a_name_a_release_asset_may_rewrite_is_refused(self):
        self.full_set()
        self.package("linux-x64", "deb", name="refinix_0.1.0~2.1_amd64.deb")
        with self.assertRaises(assembly.AssemblyError):
            self.assemble()


class TestBoundQualification(Base):
    def test_malformed_and_ambiguous_evidence_cannot_qualify(self):
        self.full_set()
        lane = "macos-arm64"
        folder = self.ci / lane
        artifact = folder / release.dmg_name(VERSION)
        manifest = json.loads(Path(f"{artifact}.manifest.json").read_text())
        record = self.qualify(lane)
        checks = record["checks"]
        packages = record["packages"]
        qualification_record.check(record, lane, artifact, manifest)
        for change in (
            {"commit_tested": "d" * 40},
            {"commit_tested": None},
            {"host": {"first": {"macos": "15.0"}, "floor": {"macos": " "}}},
            {"packages": {}},
            {"packages": [*packages, packages[0]]},
            {"packages": [*packages, None]},
            {"packages": [*packages, {**packages[0], "name": "other.zip",
                                      "source_commit": "d" * 40}]},
            {"checks": [*checks, checks[0]]},
            {"checks": [{**checks[0], "skipped": True}, *checks[1:]]},
            {"checks": [*checks, {"check": [], "passed": True, "observed": "ok"}]},
            {"checks": [*checks, {"check": " ", "passed": True, "observed": "ok"}]},
            {"checks": [*checks, {"check": "extra check", "passed": True}]},
        ):
            with self.subTest(change=change):
                altered = {**record, **change}
                with self.assertRaises(qualification_record.QualificationError):
                    qualification_record.check(altered, lane, artifact, manifest)
                rebuilt = qualification_record.build(
                    **{field: altered[field] for field in
                       ("lane", "host", "packages", "checks", "commit_tested")})
                self.assertIs(rebuilt["passed"], False)

    def test_inconsistent_inventory_or_manifest_cannot_qualify(self):
        lane = "windows-x64"
        artifact = self.package(lane, "exe")
        record = self.qualify(lane)
        manifest = json.loads(Path(f"{artifact}.manifest.json").read_text())
        for change in ({"missing": ["failed check"]}, {"required": []}):
            with self.subTest(change=change), self.assertRaises(qualification_record.QualificationError):
                qualification_record.check({**record, **change}, lane, artifact, manifest)
        with self.assertRaises(qualification_record.QualificationError):
            qualification_record.check(record, lane, artifact, {**manifest, "lane": "linux-x64"})

    def test_duplicate_json_keys_are_refused(self):
        report = self.base / "record.json"
        report.write_text('{"passed": false, "passed": true}')
        with self.assertRaisesRegex(qualification_record.QualificationError, "duplicate JSON key"):
            qualification_record.read(report)

    def test_public_verifier_can_observe_an_older_build_without_qualifying_it(self):
        lane = "windows-x64"
        artifact = self.package(lane, "exe")
        release_record = self.qualify(lane)
        record = qualification_record.build(
            lane=lane, host=release_record["host"], packages=release_record["packages"],
            checks=release_record["checks"], commit_tested="d" * 40, public_verification=True)
        self.assertIs(record["passed"], True)
        manifest = json.loads(Path(f"{artifact}.manifest.json").read_text())
        with self.assertRaises(qualification_record.QualificationError):
            qualification_record.check(record, lane, artifact, manifest)

    def test_every_published_file_needs_a_record_bound_to_its_bytes(self):
        deb_name = release.asset_name(VERSION, "linux-x64", "deb")
        cases = {
            "an old report beside new bytes": lambda: self.rebuild(
                self.ci / "linux-x64" / deb_name),
            "a fixture-only report": lambda: (
                self.ci / "linux-x64" / "deb-qualification.json").write_text(json.dumps(
                    {"kind": "fixture", "passed": True, "checks": []})),
            "passed as a string": lambda: self.qualify("linux-x64", passed="true"),
            "passed false": lambda: self.qualify("linux-x64", passed=False),
            "a missing required check": lambda: self.qualify(
                "linux-x64", checks=[{"check": "installed tree matches its file list",
                                      "passed": True}]),
            "a failed check": lambda: self.qualify(
                "linux-x64", checks=[{"check": n, "passed": n != "root entry refuses "
                                      "without pkexec"} for n in
                                     qualification_record.REQUIRED["linux-x64"]]),
            "malformed json": lambda: (self.ci / "linux-x64" /
                                       "deb-qualification.json").write_text("{not json"),
            "a record for another build": lambda: self.qualify(
                "linux-x64", packages=[{**qualification_record.package_entry(
                    self.ci / "linux-x64" / deb_name), "embedded_identity_sha256": "0" * 64}]),
            "no record at all": lambda: (self.ci / "linux-x64" /
                                         "deb-qualification.json").unlink(),
            "the mac record misses the zip": lambda: self.qualify(
                "macos-arm64", paths=[self.ci / "macos-arm64" / release.dmg_name(VERSION)]),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                self.setUp()
                self.full_set()
                change()
                with self.assertRaises(assembly.AssemblyError):
                    self.assemble()

    def test_the_signed_mac_path_is_kept_for_later(self):
        self.full_set(**{"macos-arm64": {"signing": "developer-id"}})
        self.qualify("macos-arm64")
        site = self.assemble()
        self.assertEqual(site["lanes"]["macos-arm64"]["signing"], "developer-id")
        self.assertTrue(site["lanes"]["macos-arm64"]["notarized"])
        self.assertEqual(sorted(self.mac_checks),
                         [(".dmg", "ABCDE12345", "developer-id"),
                          (".zip", "ABCDE12345", "developer-id")])


class TestRun(Base):
    def test_the_run_must_be_the_designated_manual_successful_one(self):
        self.full_set()
        for change in ({"headSha": "d" * 40}, {"event": "push"},
                       {"workflowName": "Main CI"}, {"conclusion": "failure"}):
            with self.subTest(change=change), self.assertRaises(assembly.AssemblyError):
                self.assemble(run={**RUN, **change}, out=self.base / f"o{len(change)}")


class TestRecordFormat(unittest.TestCase):
    def test_macos_floor_inherits_checks_only_from_identical_packages(self):
        from scripts import qualify_macos
        packages = [{"name": "app.zip", "sha256": "a", "size": 1},
                    {"name": "app.dmg", "sha256": "b", "size": 2}]
        earlier = qualification_record.build(
            lane="macos-arm64", host={"macos": "15.0"}, packages=packages,
            commit_tested=COMMIT, checks=[{"check": n, "passed": True, "observed": "ok"}
                for n in qualification_record.REQUIRED["macos-arm64"]
                if n != qualify_macos.FLOOR_CHECK])
        self.assertEqual(qualify_macos.partial_checks(earlier, packages, COMMIT), earlier["checks"])
        for changed in ([{**packages[0], "sha256": "z"}, packages[1]], packages[:1],
                        [{**packages[0], "embedded_identity_sha256": "z"}, packages[1]]):
            with self.assertRaises(qualification_record.QualificationError):
                qualify_macos.partial_checks(earlier, changed, COMMIT)
        with self.assertRaises(qualification_record.QualificationError):
            qualify_macos.partial_checks(earlier, packages, "d" * 40)
        public = {**earlier, "kind": qualification_record.PUBLIC_VERIFICATION_KIND}
        self.assertEqual(qualify_macos.partial_checks(public, packages, COMMIT,
                                                      public_verification=True), earlier["checks"])
        for record, public_verification in ((public, False), (earlier, True)):
            with self.assertRaises(qualification_record.QualificationError):
                qualify_macos.partial_checks(record, packages, COMMIT,
                                             public_verification=public_verification)
        first, *rest = earlier["checks"]
        malformed = ([{**first, "skipped": True}, *rest],
                     [{**first, "skipped": 0}, *rest],
                     [{k: v for k, v in first.items() if k != "observed"}, *rest],
                     [first, first, *rest])
        for checks in malformed:
            with self.subTest(checks=checks), self.assertRaises(qualification_record.QualificationError):
                qualify_macos.partial_checks({**earlier, "checks": checks}, packages, COMMIT)

    def test_staging_refuses_duplicate_manifest_keys(self):
        from scripts import update_repository
        with tempfile.TemporaryDirectory() as folder:
            artifact = Path(folder) / "setup.exe"
            artifact.write_bytes(b"fixture")
            Path(f"{artifact}.manifest.json").write_text(
                '{"lane":"windows-x64","lane":"linux-x64"}', encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "duplicate JSON key"):
                update_repository._package_from_record(artifact)

    def test_a_record_passes_only_with_every_required_check_passed(self):
        names = qualification_record.REQUIRED["windows-x64"]
        package = {"name": "setup.exe", "sha256": "a" * 64, "size": 1,
                   "embedded_identity_sha256": "b" * 64, "source_commit": COMMIT,
                   "shared_snapshot_digest": "e" * 64, "version": VERSION}
        checks = [{"check": n, "passed": True, "observed": None} for n in names]
        checks.append({"check": "extra check", "passed": True, "observed": "ok"})
        ok = qualification_record.build(
            lane="windows-x64", host=HOSTS["windows-x64"], packages=[package],
            commit_tested=COMMIT, checks=checks)
        self.assertIs(ok["passed"], True)
        missing = qualification_record.build(
            lane="windows-x64", host=HOSTS["windows-x64"], packages=[package],
            commit_tested=COMMIT, checks=checks[1:])
        self.assertIs(missing["passed"], False)
        self.assertEqual(missing["missing"], [names[0]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
