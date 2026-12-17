"""File-system capabilities for temporary, test-owned fixtures only."""

import os
import unittest


def fixture_symlink(link, target, *, directory=False):
    """Only unsupported fixture creation can skip, never application behavior."""
    try:
        link.symlink_to(target, target_is_directory=directory)
    except OSError as exc:
        if os.name == "nt" and getattr(exc, "winerror", None) == 1314:
            if os.environ.get("REFINIX_NATIVE_WINDOWS") == "1":
                raise
            raise unittest.SkipTest("Windows symlink privilege is unavailable") from exc
        raise
