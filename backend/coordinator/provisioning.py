"""Putting a catalogued model's exact files on this computer, and taking them off.

Three operations, each started by the person in Settings → Models and each
ending in the same verified install record (`db.record_model_install`):

* **Download** fetches the catalogue's pinned HTTPS files. Bytes are hashed as
  they arrive into a staging folder beside the models; a file is moved into
  place only when its size and SHA-256 match the pin. An interrupted download
  resumes from the staged bytes, which are re-hashed first, and never touches
  an installed file.
* **Import** copies files the person already has — from removable media or
  another computer — and accepts each one only if it hashes to one of the
  entry's pinned files. A name is never trusted; the bytes decide the role.
* **Removal** unloads the model, forgets its record and deletes its folder.
  Chats, documents and history are workspace data and are never touched.

Nothing here runs on its own: no startup check, no background refresh.
Bounded retries only continue a person's active transfer. Only HTTPS is
followed, including every redirect. The person
sees source, licence, revision, size and SHA-256 before confirming (the
catalogue's `as_dict`).

One operation runs at a time. Downloads and imports run on a background thread
and report through `state()`, which the status read includes.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import ssl
import sys
import threading
import time
from contextlib import ExitStack, nullcontext
from dataclasses import dataclass, field, replace
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from backend.coordinator import db, models
from backend.coordinator.recovery import replace_with_retry

STAGING = ".partial"
CHUNK = 1024 * 1024
# Room left free beyond the files themselves, so a download never fills the
# disk the workspace database and logs live on.
DISK_MARGIN_BYTES = 1024 ** 3
MAX_REDIRECTS = 10
MAX_STREAM_RETRIES = 3
ENGINE = "llama.cpp"

# The operating system's own root certificate files. A packaged Python's
# OpenSSL may look for certificates in a folder that only exists on the build
# computer; these are maintained by the OS and its updates.
SYSTEM_CA_FILES = ("/etc/ssl/cert.pem",                     # macOS, Alpine
                   "/etc/ssl/certs/ca-certificates.crt",    # Debian, Ubuntu
                   "/etc/pki/tls/certs/ca-bundle.crt")      # Fedora, RHEL


class ProvisioningError(RuntimeError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass
class Operation:
    """One download or import, as the interface shows it."""

    model_id: str
    kind: str                                  # "download" | "import"
    state: str = "running"                     # queued | running | done | failed | cancelled
    bytes_done: int = 0
    bytes_total: int = 0
    file: str | None = None
    error: str | None = None
    error_code: str | None = None
    started_at: float = field(default_factory=time.time)
    finished_at: float | None = None
    committing: bool = field(default=False, repr=False)
    cancel: threading.Event = field(default_factory=threading.Event, repr=False)

    def as_dict(self) -> dict:
        return {"model_id": self.model_id, "kind": self.kind, "state": self.state,
                "bytes_done": self.bytes_done, "bytes_total": self.bytes_total,
                "file": self.file, "error": self.error, "error_code": self.error_code,
                "started_at": self.started_at, "finished_at": self.finished_at}


def tls_context() -> ssl.SSLContext:
    """Certificate-verifying TLS, with the OS root file when Python has none."""
    context = ssl.create_default_context()
    if not context.cert_store_stats().get("x509_ca"):
        for candidate in SYSTEM_CA_FILES:
            if os.path.isfile(candidate):
                context.load_verify_locations(cafile=candidate)
                break
    return context


def _pool():
    """An urllib3 pool that honours an explicit HTTPS proxy setting only."""
    import urllib3
    timeout = urllib3.Timeout(connect=20, read=60)
    retries = urllib3.Retry(total=3, connect=3, read=3, redirect=False,
                            backoff_factor=1.0, status_forcelist=(502, 503, 504),
                            raise_on_status=False)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if proxy:
        return urllib3.ProxyManager(proxy, ssl_context=tls_context(),
                                    timeout=timeout, retries=retries)
    return urllib3.PoolManager(ssl_context=tls_context(), timeout=timeout,
                               retries=retries)


def _sha256_of(path: Path, digest=None, cancelled=None) -> "hashlib._Hash | None":
    digest = digest or hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(CHUNK), b""):
            if cancelled is not None and cancelled():
                return None
            digest.update(block)
    return digest


def _durable_replace(source: Path, target: Path) -> None:
    """Move a verified file into place so a crash leaves old or new, not half."""
    # Read/write: Windows refuses os.fsync on a read-only handle.
    with open(source, "r+b") as handle:
        os.fsync(handle.fileno())
    replace_with_retry(source, target)
    if sys.platform != "win32":
        descriptor = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


class Provisioner:
    """Download, import and removal for one workspace's managed models."""

    def __init__(self, conn, state_path: Path, *, unload=None, busy=None,
                 pool=None, disk_usage=shutil.disk_usage, reserve_removal=None):
        self.conn = conn
        self.root = db.models_root(state_path)
        self.unload = unload or (lambda model_id: None)    # stop an engine serving it
        self.reserve_removal = reserve_removal or (lambda _model_id: nullcontext())
        self._removing: set[str] = set()
        self._removal_active: set[str] = set()
        self.busy = busy or (lambda: False)                # True while jobs are running
        self._pool = pool
        self._disk_usage = disk_usage
        self._lock = threading.Lock()
        self._operations: dict[str, Operation] = {}
        self._thread: threading.Thread | None = None
        # Set by the coordinator: a running download or import is a writer an
        # update install waits for (server.Activity).
        self.writers = None
        # Downloads and imports the person chose while another was running,
        # started one at a time in the order they were chosen.
        self._queue: list[tuple[Operation, object]] = []
        # Entries resolved from a repository this session (Browse), pinned to
        # a revision, files, sizes and SHA-256 before any byte is fetched.
        self._plans: dict[str, models.Entry] = {}

    # -- resolved entries --------------------------------------------------
    def add_plan(self, entry: models.Entry) -> models.Entry:
        """Remember a pinned entry resolved from a repository, for download."""
        if entry.engine != ENGINE or not entry.files:
            raise ProvisioningError("unknown_model", "That is not a downloadable model.")
        for item in entry.files:
            if urlsplit(item.url).scheme != "https" or len(item.sha256) != 64:
                raise ProvisioningError("unsafe_source",
                                        f"{item.name} has no pinned HTTPS source and SHA-256.")
        with self._lock:
            known = self._known_entries()
            for previous in known.values():
                if (previous.repo, previous.revision, previous.files) == (
                        entry.repo, entry.revision, entry.files):
                    if previous.id in self._removing:
                        raise ProvisioningError("in_progress", "That model is being removed.")
                    return previous
            known_ids = set(known) | {r["model_id"] for r in db.model_installs(self.conn)}
            if entry.id in known_ids:
                model_id = models.managed_id_for(entry.repo, entry.files[0].name,
                                                 entry.revision, known_ids)
                entry = replace(entry, id=model_id, manifest_sha256=models.manifest_digest(
                    model_id, entry.revision, entry.files))
            if entry.id in self._removing:
                raise ProvisioningError("in_progress", "That model is being removed.")
            folder = self.root / STAGING / entry.id
            folder.mkdir(parents=True, exist_ok=True, mode=0o700)
            temporary = folder / "plan.json.part"
            temporary.write_text(models.record_source(entry, "download from"), encoding="utf-8")
            replace_with_retry(temporary, folder / "plan.json")
            self._plans[entry.id] = entry
            return entry

    def _known_entries(self) -> dict[str, models.Entry]:
        """Resolved entries in the workspace; call with the plan lock held."""
        entries = dict(self._plans)
        for folder in (self.root / STAGING).glob("*/plan.json"):
            if folder.parent.name not in entries:
                entry = self._staged_plan(folder.parent.name)
                if entry is not None:
                    entries[entry.id] = entry
        for row in db.model_installs(self.conn):
            entry = models.entry_from_record(row)
            if entry is not None:
                entries[entry.id] = entry
        return entries

    def pending_entries(self) -> list[models.Entry]:
        with self._lock:
            installed = {r["model_id"] for r in db.model_installs(self.conn)}
            return [entry for entry in self._known_entries().values()
                    if entry.id not in installed and entry.id not in models.BY_ID]

    def known_ids(self) -> set[str]:
        with self._lock:
            return set(self._known_entries()) | {r["model_id"] for r in db.model_installs(self.conn)}

    def free_bytes(self) -> int | None:
        try:
            return int(self._disk_usage(self.root if self.root.exists()
                                        else self.root.parent).free)
        except OSError:
            return None

    # -- what the interface reads ------------------------------------------
    def state(self) -> dict:
        with self._lock:
            state = {k: v.as_dict() for k, v in self._operations.items()}
            for entry in self._known_entries().values():
                path = self.root / STAGING / entry.id / "operation.json"
                if entry.id in state or not path.is_file():
                    continue
                try:
                    prior = json.loads(path.read_text(encoding="utf-8"))
                    if prior["state"] in ("queued", "running"):
                        prior["state"] = "cancelled"
                    if prior["state"] in ("cancelled", "failed"):
                        state[entry.id] = prior
                except (OSError, ValueError, TypeError, KeyError):
                    continue
            return state

    def _save_plan_operation(self, operation: Operation) -> None:
        folder = self.root / STAGING / operation.model_id
        if not (folder / "plan.json").is_file():
            return
        temporary = folder / "operation.json.part"
        try:
            temporary.write_text(json.dumps(operation.as_dict()), encoding="utf-8")
            replace_with_retry(temporary, folder / "operation.json")
        except OSError:
            # The plan and verified partial bytes still support manual retry.
            pass

    def plan(self, model_id: str) -> dict:
        """What a download of `model_id` would do, for the confirmation step."""
        entry = self._entry(model_id)
        missing = [f for f in entry.files if not self._installed_file_ok(entry, f)]
        staged = sum(self._staged_size(entry, f) for f in missing)
        needed = sum(f.size for f in missing) - staged
        try:
            free = int(self._disk_usage(self.root if self.root.exists()
                                        else self.root.parent).free)
        except OSError:
            free = None
        pending = self.pending_bytes(exclude=entry.id)
        return {"model_id": entry.id, "display_name": entry.display_name or entry.id,
                "source": entry.source, "licence": entry.licence,
                "revision": entry.revision, "manifest_sha256": entry.manifest_sha256,
                "files": [f.as_dict() for f in entry.files],
                "download_bytes": max(0, needed), "already_staged_bytes": staged,
                "storage_bytes": sum(f.size for f in entry.files),
                "free_bytes": free,
                # Space other chosen downloads and imports still need: free
                # space is shared, so it is counted before this one is allowed.
                "pending_bytes": pending,
                "enough_space": (free is None
                                 or free >= needed + pending + DISK_MARGIN_BYTES),
                "location": str(self.root / entry.id)}

    def pending_bytes(self, *, exclude: str | None = None) -> int:
        """Bytes still to be written by downloads and imports running or queued."""
        with self._lock:
            return sum(max(0, op.bytes_total - op.bytes_done)
                       for op in self._operations.values()
                       if op.state in ("running", "queued") and op.model_id != exclude)

    # -- starting work -----------------------------------------------------
    def start_download(self, model_id: str) -> dict:
        entry = self._entry(model_id)
        for item in entry.files:
            if urlsplit(item.url).scheme != "https":
                raise ProvisioningError("unsafe_source",
                                        f"{item.name} is not served over HTTPS.")
        plan = self.plan(model_id)
        if not plan["enough_space"]:
            others = (f", beside {plan['pending_bytes'] // 1024 ** 2} MB for the other "
                      "chosen models" if plan["pending_bytes"] else "")
            raise ProvisioningError(
                "insufficient_space",
                f"About {(plan['download_bytes'] + DISK_MARGIN_BYTES) // 1024 ** 2} MB "
                f"of free space is needed{others}; {plan['free_bytes'] // 1024 ** 2} MB "
                "is free.")
        operation = Operation(entry.id, "download", bytes_total=plan["storage_bytes"])
        self._begin(operation, lambda: self._download(entry, operation))
        return operation.as_dict()

    def start_import(self, model_id: str, paths: list[Path]) -> dict:
        entry = self._entry(model_id)
        candidates = []
        sizes = {f.size for f in entry.files}
        unmatched = []
        for path in paths:
            path = Path(path)
            if path.is_symlink() or not path.is_file():
                raise ProvisioningError("not_a_file",
                                        f"{path.name} is not an ordinary file.")
            # A file whose size matches no pinned file cannot be one of them,
            # so it is refused before a single byte is copied.
            if path.stat().st_size not in sizes:
                unmatched.append(path.name)
                continue
            candidates.append(path)
        if not candidates:
            raise ProvisioningError(
                "no_files", ("None of the chosen files is one of this model's files"
                             + (f" ({', '.join(unmatched)})" if unmatched else "") + "."
                             if unmatched else "No files were chosen."))
        total = sum(p.stat().st_size for p in candidates)
        try:
            free = int(self._disk_usage(self.root if self.root.exists()
                                        else self.root.parent).free)
        except OSError:
            free = None
        pending = self.pending_bytes(exclude=entry.id)
        if free is not None and free < total + pending + DISK_MARGIN_BYTES:
            raise ProvisioningError(
                "insufficient_space",
                f"About {(total + DISK_MARGIN_BYTES) // 1024 ** 2} MB of free space is "
                f"needed to import"
                + (f", beside {pending // 1024 ** 2} MB for the other chosen models"
                   if pending else "")
                + f"; {free // 1024 ** 2} MB is free.")
        operation = Operation(entry.id, "import", bytes_total=total)
        self._begin(operation, lambda: self._import(entry, candidates, operation,
                                                    rejected=unmatched))
        return operation.as_dict()

    def cancel(self, model_id: str) -> dict:
        with self._lock:
            operation = self._operations.get(model_id)
            if operation is not None and operation.state == "queued":
                # Never started: nothing to stop, nothing written.
                self._queue = [(op, work) for op, work in self._queue
                               if op is not operation]
                operation.state = "cancelled"
                operation.finished_at = time.time()
                self._save_plan_operation(operation)
                return {"model_id": model_id, "cancelled": True}
            if operation is None or operation.state != "running" or operation.committing:
                return {"model_id": model_id, "cancelled": False}
            operation.cancel.set()
            return {"model_id": model_id, "cancelled": True}

    def active(self) -> list[str]:
        """Models with a download or import running or waiting to start."""
        with self._lock:
            return sorted(model_id for model_id, operation in self._operations.items()
                          if operation.state in ("running", "queued"))

    def wait(self, timeout: float | None = None) -> None:
        """Until every running and queued operation has finished."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            # _start publishes only a successfully started thread under this lock.
            with self._lock:
                thread = self._thread
            if thread is None:
                return
            remaining = None if deadline is None else max(0.0, deadline - time.monotonic())
            thread.join(remaining)
            with self._lock:
                if self._thread is None:
                    return
            if deadline is not None and time.monotonic() >= deadline:
                return

    # -- removal -----------------------------------------------------------
    def remove(self, model_id: str) -> dict:
        """Forget and delete one installed model, after reserving its files."""
        with self._lock:
            running = self._operations.get(model_id)
            if model_id in self._removal_active or (
                    running is not None and running.state in ("running", "queued")):
                raise ProvisioningError("in_progress",
                                        "Wait for the current model operation to finish.")
            previously_pending = model_id in self._removing
            self._removing.add(model_id)
            self._removal_active.add(model_id)
        cleanup_pending = previously_pending
        try:
            if self.busy():
                raise ProvisioningError(
                    "in_use", "Work is running. Remove the model when it has finished.")
            if not previously_pending:
                self._entry(model_id)
            folder = self.root / model_id
            staging = self.root / STAGING / model_id
            if (not previously_pending and db.get_model_install(self.conn, model_id) is None
                    and not folder.exists()):
                raise ProvisioningError("not_installed", f"{model_id} is not installed.")
            with ExitStack() as reservation:
                try:
                    reservation.enter_context(self.reserve_removal(model_id))
                    self.unload(model_id)
                except Exception as exc:
                    raise ProvisioningError(
                        "unload_failed",
                        f"{model_id} could not be unloaded, so nothing was removed: {exc}") from exc
                # Delete the record first; interrupted cleanup leaves only
                # unreferenced files and can be retried explicitly.
                db.delete_model_install(self.conn, model_id)
                cleanup_pending = True
                shutil.rmtree(folder, ignore_errors=True)
                shutil.rmtree(staging, ignore_errors=True)
                cleanup_pending = folder.exists() or staging.exists()
                with self._lock:
                    self._operations.pop(model_id, None)
                    self._plans.pop(model_id, None)
                return {"model_id": model_id, "removed": True,
                        "files_left": cleanup_pending}
        finally:
            with self._lock:
                self._removal_active.remove(model_id)
                if not cleanup_pending:
                    self._removing.discard(model_id)

    # -- internals ---------------------------------------------------------
    def _entry(self, model_id: str) -> models.Entry:
        """A catalogue entry, a plan resolved this session, or a recorded one."""
        entry = models.entry_for(model_id)
        if entry is None:
            with self._lock:
                entry = self._plans.get(model_id)
        if entry is None:
            entry = models.entry_from_record(db.get_model_install(self.conn, model_id))
        if entry is None:
            entry = self._staged_plan(model_id)
        if entry is None or entry.engine != ENGINE or not entry.files:
            raise ProvisioningError("unknown_model",
                                    f"{model_id} is not a model Refinix can install.")
        return entry

    def _staged_plan(self, model_id: str) -> models.Entry | None:
        """A resolved plan kept beside its partial download, after a restart."""
        if not model_id or any(c in model_id for c in "/\\") or model_id.startswith("."):
            return None
        path = self.root / STAGING / model_id / "plan.json"
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return None
        entry = models.entry_from_record({"model_id": model_id, "source": text,
                                          "manifest_sha256": None})
        # Status now enumerates all staged folders. A damaged plan must not
        # break unrelated rows or expose a download with incomplete pins.
        if (entry is None or not entry.files or entry.files[0].role != "weights"
                or not isinstance(entry.revision, str)
                or not re.fullmatch(r"[0-9a-f]{40}", entry.revision)):
            return None
        for item in entry.files:
            if (not item.name.lower().endswith(".gguf") or "/" in item.name
                    or "\\" in item.name or ":" in item.name or "\0" in item.name
                    or item.size <= 0 or not re.fullmatch(r"[0-9a-f]{64}", item.sha256)
                    or not item.url.startswith("https://")):
                return None
        manifest = models.manifest_digest(model_id, entry.revision, entry.files)
        return replace(entry, manifest_sha256=manifest)

    def _begin(self, operation: Operation, work) -> None:
        """Start now, or queue behind the one running: one at a time, in order."""
        with self._lock:
            if operation.model_id in self._removing:
                raise ProvisioningError("in_progress", "This model is being removed.")
            current = self._operations.get(operation.model_id)
            if current is not None and current.state in ("running", "queued"):
                raise ProvisioningError("in_progress",
                                        f"{operation.model_id} is already being set up.")
            self._operations[operation.model_id] = operation
            if self._thread is not None:
                operation.state = "queued"
                self._save_plan_operation(operation)
                self._queue.append((operation, work))
                return
            self._start(operation, work)

    def _start(self, operation: Operation, work) -> None:
        """Run one operation on the provisioning thread. Holds `_lock`."""
        operation.state = "running"
        operation.started_at = time.time()
        self._save_plan_operation(operation)

        def run():
            try:
                if self.writers is not None:
                    with self.writers.hold("a model download or import"):
                        work()
                else:
                    work()
                with self._lock:
                    operation.state = "cancelled" if operation.cancel.is_set() else "done"
            except Exception as exc:                       # noqa: BLE001
                with self._lock:
                    if operation.cancel.is_set():
                        operation.state = "cancelled"
                    else:
                        operation.state = "failed"
                        operation.error = str(exc) if isinstance(exc, ProvisioningError) else f"{type(exc).__name__}: {exc}"
                        operation.error_code = exc.code if isinstance(exc, ProvisioningError) else "failed"
            finally:
                with self._lock:
                    operation.finished_at = time.time()
                    self._save_plan_operation(operation)
                    self._thread = None
                    while self._queue and self._thread is None:
                        following, following_work = self._queue.pop(0)
                        self._start(following, following_work)

        try:
            thread = threading.Thread(target=run, name="refinix-provisioning", daemon=True)
            thread.start()
        except (RuntimeError, OSError) as exc:
            operation.state = "failed"
            operation.error = f"{type(exc).__name__}: {exc}"
            operation.error_code = "failed"
            operation.finished_at = time.time()
            self._save_plan_operation(operation)
            return
        self._thread = thread

    def _final(self, entry: models.Entry, item: models.ModelFile) -> Path:
        return self.root / entry.id / item.name

    def _staged(self, entry: models.Entry, item: models.ModelFile) -> Path:
        return self.root / STAGING / entry.id / (item.name + ".part")

    def _staged_size(self, entry, item) -> int:
        try:
            size = self._staged(entry, item).stat().st_size
        except OSError:
            return 0
        return size if size <= item.size else 0

    def _installed_file_ok(self, entry, item, cancelled=None) -> bool:
        """True when the final file exists with the pinned size (bytes checked later)."""
        path = self._final(entry, item)
        try:
            info = path.lstat()
        except OSError:
            return False
        return path.is_file() and not path.is_symlink() and info.st_size == item.size

    def _verified_in_place(self, entry, item, operation) -> bool:
        """An already-installed file counts only after its bytes are re-read."""
        if not self._installed_file_ok(entry, item):
            return False
        digest = _sha256_of(self._final(entry, item), cancelled=operation.cancel.is_set)
        if digest is None:
            return False
        if digest.hexdigest() == item.sha256:
            return True
        self._final(entry, item).unlink()
        return False

    def _record(self, entry: models.Entry, source: str, operation: Operation) -> None:
        with self._lock:
            if operation.cancel.is_set():
                return
            operation.committing = True
        # Every file, in recorded order: a split model's parts are all kept,
        # and the first `weights` file is the one the engine is given.
        files = [{"role": f.role, "name": f.name, "path": f"{entry.id}/{f.name}",
                  "size": f.size, "sha256": f.sha256, "order": index}
                 for index, f in enumerate(entry.files)]
        if models.entry_for(entry.id) is None:
            # A resolved entry keeps its metadata in the same column, as
            # versioned JSON; older plain-text rows stay readable as before.
            source = models.record_source(entry, source)
        db.record_model_install(self.conn, model_id=entry.id,
                                manifest_sha256=entry.manifest_sha256, engine=ENGINE,
                                files=files, source=source)
        shutil.rmtree(self.root / STAGING / entry.id, ignore_errors=True)

    def _download(self, entry: models.Entry, operation: Operation) -> None:
        pool = self._pool if self._pool is not None else _pool()
        try:
            self._download_files(entry, operation, pool)
        finally:
            if self._pool is None:
                pool.clear()

    def _download_files(self, entry: models.Entry, operation: Operation, pool) -> None:
        (self.root / entry.id).mkdir(parents=True, exist_ok=True, mode=0o700)
        for item in entry.files:
            operation.file = item.name
            if self._verified_in_place(entry, item, operation):
                operation.bytes_done += item.size
                continue
            if operation.cancel.is_set():
                return
            staged = self._staged(entry, item)
            staged.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            if not self._fetch(item, staged, operation, pool):
                return                                     # cancelled; staged bytes kept
            _durable_replace(staged, self._final(entry, item))
        operation.file = None
        self._record(entry, f"download from {entry.source}", operation)

    def _fetch(self, item: models.ModelFile, staged: Path, operation: Operation, pool) -> bool:
        """Stream one pinned file into `staged`; True when complete and verified."""
        base = operation.bytes_done
        have = staged.stat().st_size if staged.exists() else 0
        if have > item.size:
            staged.unlink()
            have = 0
        digest = hashlib.sha256()
        if have:
            # Resume only from bytes re-read now, never from a remembered state.
            if _sha256_of(staged, digest, cancelled=operation.cancel.is_set) is None:
                return False
        operation.bytes_done = base + have
        if have == item.size:
            return self._check(item, staged, digest, have)
        from urllib3.exceptions import (ConnectTimeoutError, ProtocolError,
                                        ReadTimeoutError, IncompleteRead)
        for attempt in range(MAX_STREAM_RETRIES + 1):
            if operation.cancel.is_set():
                return False
            response = None
            complete = False
            try:
                response = self._request_file(item.url, have, operation, pool)
                if response is None:
                    return False
                if operation.cancel.is_set():
                    return False
                if response.status in (502, 503, 504) and attempt < MAX_STREAM_RETRIES:
                    response.close()
                    response.release_conn()
                    response = None
                    operation.cancel.wait(1 << attempt)
                    continue
                if have and response.status == 200:
                    # The server ignored the range: start this file again.
                    staged.unlink()
                    have, digest = 0, hashlib.sha256()
                    operation.bytes_done = base
                elif have and response.status == 206:
                    expected = f"bytes {have}-{item.size - 1}/{item.size}"
                    if response.headers.get("Content-Range") != expected:
                        raise ProvisioningError("bad_response", "Invalid Content-Range for the pinned file.")
                elif have or response.status != 200:
                    raise ProvisioningError("bad_response", f"The server answered {response.status}.")
                with open(staged, "ab") as handle:
                    try:
                        # read1 yields currently available bytes rather than accumulating
                        # an entire chunk before the cancellation check. The transport's
                        # short inactivity timeout also bounds a stalled read.
                        read_one = getattr(response, "read1", None)
                        blocks = iter(lambda: read_one(CHUNK), b"") if read_one else response.stream(CHUNK)
                        for block in blocks:
                            if operation.cancel.is_set():
                                return False
                            if have + len(block) > item.size:
                                raise ProvisioningError("size_mismatch", f"{item.name} is larger than its pin.")
                            handle.write(block)
                            digest.update(block)
                            have += len(block)
                            operation.bytes_done = base + have
                    finally:
                        handle.flush()
                        os.fsync(handle.fileno())
                complete = True
            except (ConnectTimeoutError, ProtocolError, ReadTimeoutError, IncompleteRead):
                if operation.cancel.is_set():
                    return False
                if attempt == MAX_STREAM_RETRIES:
                    raise
            finally:
                if response is not None:
                    if not complete:
                        response.close()
                    response.release_conn()
            if operation.cancel.is_set():
                return False
            if have == item.size:
                return self._check(item, staged, digest, have)
            if attempt == MAX_STREAM_RETRIES:
                raise ProvisioningError("bad_response", "The download ended before the pinned size.")
        raise AssertionError("unreachable")

    @staticmethod
    def _request_file(url, have, operation, pool):
        import urllib3
        headers = {"Range": f"bytes={have}-"} if have else {}
        for _ in range(MAX_REDIRECTS + 1):
            if operation.cancel.is_set():
                return None
            response = pool.request("GET", url, headers=headers, redirect=False,
                                    preload_content=False, retries=False,
                                    timeout=urllib3.Timeout(connect=20, read=5))
            if response.status not in (301, 302, 303, 307, 308):
                return response
            location = response.headers.get("Location")
            response.close()
            response.release_conn()
            if operation.cancel.is_set():
                return None
            if not location:
                raise ProvisioningError("bad_response", "A redirect had no target.")
            url = urljoin(url, location)
            if urlsplit(url).scheme != "https":
                raise ProvisioningError("unsafe_source", "The download was redirected away from HTTPS.")
        raise ProvisioningError("bad_response", "Too many redirects.")

    @staticmethod
    def _check(item, staged: Path, digest, have: int) -> bool:
        if have != item.size or digest.hexdigest() != item.sha256:
            staged.unlink(missing_ok=True)
            raise ProvisioningError(
                "integrity_mismatch",
                f"{item.name} did not match its pinned SHA-256 and was discarded.")
        return True

    def _import(self, entry: models.Entry, paths: list[Path], operation: Operation,
                rejected: list[str] | None = None) -> None:
        """Copy chosen files in, keeping each only if it is one of the pinned files."""
        (self.root / entry.id).mkdir(parents=True, exist_ok=True, mode=0o700)
        by_hash = {f.sha256: f for f in entry.files}
        staging = self.root / STAGING / entry.id
        staging.mkdir(parents=True, exist_ok=True, mode=0o700)
        unmatched, placed = list(rejected or ()), set()
        for path in paths:
            operation.file = path.name
            temporary = staging / (f"import-{os.getpid()}-{path.name}.part")
            digest = hashlib.sha256()
            try:
                with open(path, "rb") as source, open(temporary, "wb") as target:
                    for block in iter(lambda: source.read(CHUNK), b""):
                        if operation.cancel.is_set():
                            return
                        target.write(block)
                        digest.update(block)
                        operation.bytes_done += len(block)
                    target.flush()
                    os.fsync(target.fileno())
                item = by_hash.get(digest.hexdigest())
                if item is None or temporary.stat().st_size != item.size:
                    unmatched.append(path.name)
                    continue
                _durable_replace(temporary, self._final(entry, item))
                placed.add(item.name)
            finally:
                temporary.unlink(missing_ok=True)
        operation.file = None
        # Files copied now were hashed on the way in; any others must already
        # be installed, and are re-read rather than assumed.
        missing = [f.name for f in entry.files if f.name not in placed
                   and not self._verified_in_place(entry, f, operation)]
        if operation.cancel.is_set():
            return
        if missing:
            raise ProvisioningError(
                "incomplete",
                ("These files did not match any pinned file and were not kept: "
                 + ", ".join(unmatched) + ". " if unmatched else "")
                + "Still needed: " + ", ".join(missing) + ".")
        self._record(entry, "imported from files chosen on this computer", operation)
