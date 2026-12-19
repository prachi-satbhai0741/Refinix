"""Durable writes keep working under Windows' rule for flushing files.

Windows refuses FlushFileBuffers (os.fsync) on a handle opened read-only,
with EBADF. The update's data copy and every managed model download used to
flush such a handle; on the native Windows runner that failed every update
(2026-10-09). These checks apply the same rule on any operating system.

    python3 -m unittest backend.coordinator.test_windows_durability -v
"""

from __future__ import annotations

import errno
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.coordinator import install_methods, provisioning, recovery, updates

REAL_FSYNC = os.fsync


def windows_fsync(descriptor: int) -> None:
    import fcntl
    if fcntl.fcntl(descriptor, fcntl.F_GETFL) & os.O_ACCMODE == os.O_RDONLY \
            and not os.path.isdir(f"/dev/fd/{descriptor}"):
        raise OSError(errno.EBADF, "Bad file descriptor")
    REAL_FSYNC(descriptor)


@unittest.skipIf(sys.platform == "win32", "Windows applies the rule itself")
class TestWindowsFlushRule(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.base = Path(self.dir.name)
        self.source = self.base / "source.bin"
        self.source.write_bytes(b"workspace bytes" * 1000)

    def test_the_rule_is_applied(self):
        with open(self.source, "rb") as handle, patch.object(os, "fsync", windows_fsync):
            with self.assertRaises(OSError):
                os.fsync(handle.fileno())

    def test_the_update_data_copy_is_durable_under_it(self):
        target = self.base / "copy.bin"
        with patch.object(recovery.os, "fsync", windows_fsync):
            recovery._copy_durably(self.source, target)
        self.assertEqual(target.read_bytes(), self.source.read_bytes())

    def test_a_model_file_is_put_in_place_under_it(self):
        target = self.base / "model.gguf"
        with patch.object(provisioning.os, "fsync", windows_fsync):
            provisioning._durable_replace(self.source, target)
        self.assertEqual(target.read_bytes(), b"workspace bytes" * 1000)


class TestPreparation(unittest.TestCase):
    def test_replace_retries_only_transient_windows_locks(self):
        locked = PermissionError()
        locked.winerror = 32
        with patch.object(recovery.time, "sleep"), patch.object(os, "replace") as replace:
            replace.side_effect = [locked, None]
            recovery.replace_with_retry(Path("a"), Path("b"))
            self.assertEqual(replace.call_count, 2)
            replace.reset_mock()
            replace.side_effect = PermissionError()
            with self.assertRaises(PermissionError):
                recovery.replace_with_retry(Path("a"), Path("b"))
            replace.assert_called_once()
            replace.reset_mock()
            replace.side_effect = locked
            with self.assertRaises(PermissionError):
                recovery.replace_with_retry(Path("a"), Path("b"))
            self.assertEqual(replace.call_count, 5)

    def test_failed_digest_preserves_the_retained_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            source, target = Path(folder) / "new", Path(folder) / "old"
            source.write_bytes(b"changed")
            target.write_bytes(b"trusted")
            with self.assertRaises(install_methods.MethodError):
                install_methods._copy_verified({"package": source, "sha256": "0" * 64}, target)
            self.assertEqual(target.read_bytes(), b"trusted")
            self.assertEqual(set(Path(folder).iterdir()), {source, target})

    def test_space_is_reserved_before_writing_or_requesting_admission(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            package = root / "package"
            package.write_bytes(b"1234")
            service = updates.UpdateService(root, schema_version=1)
            verified = {"package": package, "recovery": {"package": package}}
            for method in (install_methods.WindowsSetup(service), install_methods.DebPackage(service)):
                with self.subTest(method=method.name), patch.object(
                        method, "location", return_value=(root, None)), patch.object(
                        install_methods.shutil, "disk_usage") as usage:
                    usage.return_value.free = updates.INSTALL_MARGIN + 5
                    with self.assertRaises(install_methods.MethodError) as caught:
                        method.prepare(verified, "attempt", root / "incoming")
                    self.assertEqual(caught.exception.code, "disk")
                    self.assertEqual(list(root.iterdir()), [package])


if __name__ == "__main__":
    unittest.main(verbosity=2)
