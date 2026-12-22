"""Offline regressions for the release assembler's evidence and output."""

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

from scripts import qualification_record
from scripts import release_assemble as assembly
from scripts.test_release_assemble import Base


class TestReleaseEvidence(Base):
    def test_review_preview_identifies_private_evidence_without_publishing_it(self):
        self.full_set()
        site = self.assemble()
        out = self.base / "out"
        preview = json.loads((out / "publication-preview.json").read_text())
        self.assertEqual(preview["device_testing"], "pending")
        for lane, name in qualification_record.REPORT_NAME.items():
            item = preview["native_qualification"][lane]
            self.assertEqual(item["name"], name)
            self.assertEqual(item["sha256"], hashlib.sha256((out / name).read_bytes()).hexdigest())
            self.assertEqual(item["packages"], sorted(p["name"] for p in site["lanes"][lane]["files"]))
            self.assertNotIn(name, preview["publish"])
            self.assertNotIn(name, json.dumps(site))

    def test_a_report_cannot_cover_an_extra_build_in_the_same_lane(self):
        self.full_set()
        folder = self.ci / "windows-x64"
        report = folder / qualification_record.REPORT_NAME["windows-x64"]
        data = json.loads(report.read_text())
        data["packages"].append({**data["packages"][0], "name": "other.exe"})
        report.write_text(json.dumps(data))
        with self.assertRaisesRegex(assembly.AssemblyError, "additional packages"):
            self.assemble()

    def test_missing_beta_lane_is_refused_before_publication(self):
        self.full_set()
        (self.ci / "windows-x64").rename(self.base / "absent")
        with self.assertRaisesRegex(assembly.AssemblyError, "windows-x64 is missing"):
            self.assemble()
        self.assertFalse((self.base / "out").exists())

    def test_mismatched_manifest_lane_is_refused(self):
        self.full_set()
        manifest = next((self.ci / "windows-x64").glob("*.manifest.json"))
        manifest.write_text(json.dumps({**json.loads(manifest.read_text()), "lane": "linux-x64"}))
        with self.assertRaisesRegex(assembly.AssemblyError, "manifest identity"):
            self.assemble()

    def test_non_object_report_is_refused_without_publishing(self):
        self.full_set()
        report = self.ci / "linux-x64" / qualification_record.REPORT_NAME["linux-x64"]
        report.write_text("[]")
        with self.assertRaisesRegex(assembly.AssemblyError, "not a qualification record"):
            self.assemble()

    def test_conflicting_report_for_the_same_bytes_refuses_in_either_order(self):
        self.full_set()
        lane = "linux-x64"
        name = qualification_record.REPORT_NAME[lane]
        report = self.ci / lane / name
        passing = report.read_bytes()
        failing = json.dumps({**json.loads(passing), "passed": False}).encode()
        extra = self.base / "second"
        extra.mkdir()
        duplicate = extra / name
        out = self.base / "out"
        out.mkdir()
        for first, second in ((passing, failing), (failing, passing)):
            with self.subTest(first_passed=json.loads(first)["passed"]):
                report.write_bytes(first)
                duplicate.write_bytes(second)
                with self.assertRaisesRegex(assembly.AssemblyError, "qualification evidence"):
                    self.assemble(inputs=[self.ci, extra])
                self.assertEqual(list(out.iterdir()), [])
                self.assertEqual(report.read_bytes(), first)
                self.assertEqual(duplicate.read_bytes(), second)

    def test_copied_package_is_checked_before_candidate_is_published(self):
        self.full_set()
        copyfile = assembly.shutil.copyfile

        def corrupt_copy(source, destination):
            result = copyfile(source, destination)
            if Path(source).suffix == ".deb":
                destination.write_bytes(b"changed during copy")
            return result

        with patch.object(assembly.shutil, "copyfile", side_effect=corrupt_copy):
            with self.assertRaisesRegex(assembly.AssemblyError, "copy does not match"):
                self.assemble()
        self.assertFalse((self.base / "out").exists())
        self.assertFalse(list(self.base.glob(".release-*")))

    def test_assembly_keeps_the_manifest_and_report_bytes_it_checked(self):
        self.full_set()
        lane = "macos-arm64"
        report = self.ci / lane / qualification_record.REPORT_NAME[lane]
        report_bytes = report.read_bytes()
        manifests = {path.name: path.read_bytes()
                     for path in report.parent.glob("*.manifest.json")}
        check = qualification_record.check

        def replace_inputs(record, checked_lane, artifact, manifest):
            check(record, checked_lane, artifact, manifest)
            if checked_lane == lane:
                report.write_bytes(b"changed after read")
                for name in manifests:
                    report.with_name(name).write_bytes(b"changed after read")

        with patch.object(qualification_record, "check", side_effect=replace_inputs):
            self.assemble()
        out = self.base / "out"
        self.assertEqual((out / report.name).read_bytes(), report_bytes)
        for name, original in manifests.items():
            self.assertEqual((out / name).read_bytes(), original)

    def test_concurrent_output_files_are_preserved(self):
        self.full_set()
        out = self.base / "out"
        out.mkdir()
        existing = out / "existing"
        existing_bytes = b"written by another process"

        def populate_output(path, team, signing):
            existing.write_bytes(existing_bytes)

        with self.assertRaisesRegex(assembly.AssemblyError, "could not place candidate"):
            self.assemble(mac_check=populate_output)
        self.assertEqual(list(out.iterdir()), [existing])
        self.assertEqual(existing.read_bytes(), existing_bytes)
