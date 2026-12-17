"""Reviewed desktop test inventory for main CI and disposable qualification."""

import argparse
from importlib import metadata
import os
from pathlib import Path
import sys
import unittest


DESKTOP = Path(__file__).resolve().parents[1] / "desktop"
# These run in Ubuntu CI and again under the build interpreter on each lane.
PORTABLE = (
    "test_build", "test_dependency_pins", "test_engine_fetch",
    "test_install_flow", "test_lifecycle", "test_packaging",
    "test_qualify_control", "test_review_fixes", "test_update_apply",
    "test_update_methods",
)
# Ubuntu CI has the feed tooling. Native Ubuntu runs this separately after
# building both packages, so the signing dependencies stay out of the build.
LINUX = ("test_deb_root",)
WINDOWS_NATIVE = ("test_update_windows_native",)
PLATFORMS = {"offline": "linux", "linux-x64": "linux",
             "macos-arm64": "darwin", "windows-x64": "win32"}


def inventory(root=DESKTOP):
    expected = PORTABLE + LINUX + WINDOWS_NATIVE
    actual = set()
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in {"build", "dist", "out"}]
        for filename in files:
            if filename.startswith("test_") and filename.endswith(".py"):
                relative = (Path(folder) / filename).relative_to(root)
                actual.add(".".join(relative.with_suffix("").parts))
    if len(set(expected)) != len(expected) or actual != set(expected):
        raise ValueError(f"Desktop test inventory mismatch. Missing {sorted(set(expected) - actual)}, "
                         f"unassigned {sorted(actual - set(expected))}. Check for duplicates.")


def selection(lane):
    if lane == "offline":
        return PORTABLE + LINUX
    if lane == "windows-x64":
        return PORTABLE + WINDOWS_NATIVE
    return PORTABLE


def run_suite(name):
    suite = unittest.defaultTestLoader.loadTestsFromName("desktop." + name)
    if not suite.countTestCases():
        raise ValueError(f"No tests collected for {name}")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(f"{name} ran {result.testsRun}, skipped {len(result.skipped)}", flush=True)
    if not result.wasSuccessful() or len(result.skipped) == result.testsRun:
        return False
    return not (name in WINDOWS_NATIVE and result.skipped)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lane", choices=PLATFORMS)
    lane = parser.parse_args().lane
    inventory()
    if sys.platform != PLATFORMS[lane]:
        parser.error(f"{lane} needs {PLATFORMS[lane]}")
    if lane == "windows-x64" and os.environ.get("REFINIX_NATIVE_WINDOWS") != "1":
        parser.error("Native Windows tests require the disposable qualification runner")
    print(lane, sys.executable, sys.version, flush=True)
    for package in sorted(metadata.distributions(), key=lambda d: d.name.lower()):
        print(f"{package.name}=={package.version}", flush=True)

    failed = [name for name in selection(lane) if not run_suite(name)]
    if failed:
        print("Desktop suites failed or lacked required coverage:", ", ".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
