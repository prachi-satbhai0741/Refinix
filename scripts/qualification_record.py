#!/usr/bin/env python3
"""One native qualification record, bound to the exact package bytes it checked.

Every published package carries one: the Ubuntu `.deb` (scripts/qualify_deb.py
--real), the Windows setup (scripts/qualify_windows.py) and the macOS DMG and
ZIP (scripts/qualify_macos.py). The release assembler and the feed's `stage`
step refuse a package unless a record here names its exact name, size,
SHA-256 and embedded build identity, says `passed: true` as a JSON boolean,
and carries every check its lane requires — each one passed.

A record says what was observed on which host. It is not device acceptance:
hosted runners are not people's own computers, and that stays pending.

    {"schema": "refinix-native-qualification/1", "kind": "release-bytes",
     "lane": "linux-x64", "host": {...}, "commit_tested": "<sha>",
     "packages": [{"name", "size", "sha256", "embedded_identity_sha256",
                   "version", "source_commit", "shared_snapshot_digest"}],
     "required": [...], "checks": [{"check", "passed", "observed"}],
     "passed": true, "created_at": "..."}

Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "refinix-native-qualification/1"
KIND = "release-bytes"
PUBLIC_VERIFICATION_KIND = "public-verification"
REPORT_NAME = {"linux-x64": "deb-qualification.json",
               "windows-x64": "windows-qualification.json",
               "macos-arm64": "macos-qualification.json"}

# The checks a lane's release-bytes record must contain, each passed. Names
# are the exact `check` strings the qualification scripts record.
REQUIRED = {
    "linux-x64": (
        "real package carries only supported control fields",
        "real package ships ./opt/refinix/Refinix",
        "real package ships ./opt/refinix/_internal/refinix-build.json",
        "real package ships ./opt/refinix/_internal/refinix-files.json",
        "real package ships ./usr/share/polkit-1/actions/com.refinix.desktop.policy",
        "real package ships ./usr/share/applications/refinix.desktop",
        "real package installs with its dependencies",
        "installed tree matches its file list",
        "root entry refuses without pkexec",
        "packaged app starts on scratch data only",
    ),
    "windows-x64": (
        "setup installs silently for this account",
        "installed program is this setup's build",
        "installed program matches its file list",
        "uninstall registration names this version",
        "packaged app starts on scratch data only",
        "setup uninstalls silently and leaves no registration",
    ),
    "macos-arm64": (
        "DMG verifies",
        "app in the DMG passes the strict ad-hoc seal check",
        "app in the ZIP passes the strict ad-hoc seal check",
        "DMG and ZIP carry the same app",
        "every shipped binary's minimum macOS is at or below the declared minimum",
        "packaged app starts on scratch data only",
        "packaged app starts on the oldest supported macOS runner",
    ),
}


class QualificationError(RuntimeError):
    pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_digest(value) -> str:
    """The same digest desktop/build.py writes as `embedded_identity_sha256`."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()


def artifact_bytes(path: Path) -> dict:
    path = Path(path)
    return {"name": path.name, "size": path.stat().st_size, "sha256": _sha256(path)}


def package_entry(path: Path, manifest: dict | None = None,
                  identity: dict | None = None) -> dict:
    """What a record says about one package: its bytes and its build identity.

    `manifest` is the build's `<artifact>.manifest.json`; without it, the
    manifest beside the file is read — or, for a downloaded public file that
    has none, `identity` is the build identity read out of the package itself
    (the same JSON the manifest records, so the digests agree).
    """
    path = Path(path)
    if identity is None:
        if manifest is None:
            manifest = read(Path(f"{path}.manifest.json"))
        identity = manifest.get("embedded_identity") or {}
    return {**artifact_bytes(path),
            "embedded_identity_sha256": canonical_digest(identity),
            "version": identity.get("version"),
            "source_commit": identity.get("source_commit"),
            "shared_snapshot_digest": identity.get("shared_snapshot_digest")}


def _nonblank(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _host_field(host, field: str) -> bool:
    return isinstance(host, dict) and _nonblank(host.get(field))


def _valid_host(lane: str, host) -> bool:
    if lane == "macos-arm64":
        return isinstance(host, dict) and all(
            _host_field(host.get(stage), "macos") for stage in ("first", "floor"))
    return _host_field(host, {"linux-x64": "os_release", "windows-x64": "platform"}[lane])


def _hex(value, digits: int) -> bool:
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{digits}}}", value) is not None


def _package_problems(packages, commit, *, public_verification: bool = False) -> list[str]:
    if not _hex(commit, 40):
        return ["it has no valid commit_tested"]
    if not isinstance(packages, list) or not packages:
        return ["it has no package evidence"]
    names = set()
    problems = []
    for item in packages:
        if not isinstance(item, dict):
            problems.append("a package entry is malformed")
            continue
        name = item.get("name")
        if (not _nonblank(name) or name != name.strip() or name in (".", "..")
                or any(char in name for char in "/\\:\x00")
                or type(item.get("size")) is not int or item["size"] <= 0
                or not _hex(item.get("sha256"), 64)
                or not _hex(item.get("embedded_identity_sha256"), 64)
                or not _nonblank(item.get("version"))
                or not _nonblank(item.get("shared_snapshot_digest"))):
            problems.append("a package entry is malformed")
            continue
        if name.casefold() in names:
            problems.append(f"a package entry is duplicated: {name!r}")
        names.add(name.casefold())
        source = item.get("source_commit")
        if not _hex(source, 40):
            problems.append(f"{name!r} has no valid source_commit")
        elif source != commit and not public_verification:
            problems.append(f"{name!r} has source_commit different from commit_tested")
    return problems


def _check_evidence(lane: str, checks) -> tuple[list[str], list[str]]:
    problems = []
    names = set()
    if not isinstance(checks, list) or not checks:
        problems.append("it has no checks")
        checks = []
    for item in checks:
        name = item.get("check") if isinstance(item, dict) else None
        if not _nonblank(name) or name != name.strip() or "observed" not in item:
            problems.append("a check is malformed")
            continue
        if name in names:
            problems.append(f"a check is duplicated: {name!r}")
        names.add(name)
        if item.get("passed") is not True or item.get("skipped", False) is not False:
            problems.append(f"a check did not pass: {name!r}")
    return problems, [name for name in REQUIRED[lane] if name not in names]


def build(*, lane: str, host: dict, packages: list[dict], checks: list[dict],
          commit_tested: str | None, public_verification: bool = False) -> dict:
    """Build a record with a release verdict derived from its evidence."""
    problems, missing = _check_evidence(lane, checks)
    passed = (not problems and not missing and _valid_host(lane, host)
              and not _package_problems(packages, commit_tested,
                                        public_verification=public_verification))
    kind = PUBLIC_VERIFICATION_KIND if public_verification else KIND
    return {"schema": SCHEMA, "kind": kind, "lane": lane, "host": host,
            "commit_tested": commit_tested, "packages": packages,
            "required": list(REQUIRED[lane]), "missing": missing, "checks": checks,
            "passed": passed,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def _unique_object(items) -> dict:
    value = {}
    for key, item in items:
        if key in value:
            raise ValueError(f"duplicate JSON key {key!r}")
        value[key] = item
    return value


def parse(data: bytes) -> dict:
    """Decode a qualification report, rejecting ambiguous JSON objects."""
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object)
    except ValueError as exc:
        raise QualificationError(f"the qualification report is unreadable: {exc}") from exc


def read(path: Path) -> dict:
    """Read a manifest or qualification report without losing duplicate keys."""
    try:
        return parse(Path(path).read_bytes())
    except OSError as exc:
        raise QualificationError(f"the qualification report is unreadable: {exc}") from exc


def check(record, lane: str, artifact: Path, manifest: dict) -> None:
    """The record qualifies exactly this artifact; QualificationError otherwise."""
    if isinstance(record, (str, Path)):
        record = read(record)
    if not isinstance(record, dict):
        raise QualificationError("the qualification report is not a record")
    if lane not in REQUIRED:
        raise QualificationError(f"unknown qualification lane: {lane!r}")
    if record.get("schema") != SCHEMA or record.get("kind") != KIND:
        raise QualificationError("the qualification report is not a "
                                 f"{SCHEMA} release-bytes record")
    problems, missing = _check_evidence(lane, record.get("checks"))
    if record.get("lane") != lane:
        problems.append(f"it is for {record.get('lane')!r}, not {lane}")
    if record.get("missing") != [] or record.get("required") != list(REQUIRED[lane]):
        problems.append("the declared check inventory is incomplete or inconsistent")
    if record.get("passed") is not True:
        problems.append(f"it says passed={record.get('passed')!r}")
    if not _valid_host(lane, record.get("host")):
        problems.append("it has no valid host context")
    if missing:
        problems.append(f"these required checks are missing: {missing}")
    if (manifest.get("lane") != lane or manifest.get("artifact") != Path(artifact).name
            or not isinstance(manifest.get("embedded_identity"), dict)
            or manifest["embedded_identity"].get("lane") != lane):
        raise QualificationError("the package manifest names a different artifact or lane")
    wanted = package_entry(artifact, manifest)
    packages = record.get("packages")
    problems.extend(_package_problems(packages, record.get("commit_tested")))
    entries = [p for p in (packages if isinstance(packages, list) else [])
               if isinstance(p, dict)
               and p.get("name") == wanted["name"]]
    if not entries:
        problems.append(f"it does not name {wanted['name']}")
    elif entries[0] != wanted:
        differ = sorted(k for k in wanted if entries[0].get(k) != wanted[k])
        problems.append(f"it describes other bytes or another build of "
                        f"{wanted['name']} ({differ})")
    if problems:
        raise QualificationError(f"{Path(artifact).name}: " + "; ".join(problems))
