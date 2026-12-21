"""Worker API — the `/v1` surface reserved by the shared contract.

**The job routes are open only when both C06 prerequisites are actually present**,
and the gate is evaluated per request rather than at import:

* **OD-06 pairing** (`backend.worker.pairing`) — at least one confirmed
  relationship, verified against a stored credential *hash*. An empty store
  keeps every job route closed, which is still the default state.
* **AF-005 durable receipt** (`backend.worker.dispatch`) — a reachable Redis
  Stream. The envelope is written to it *before* the 202, so an API process that
  dies immediately after answering leaves work an executor can still find.

If either is missing the routes return a typed `unavailable`, exactly as before.
Losing Redis at runtime closes them again with `redis_lost` rather than falling
back to an in-memory queue that would acknowledge work nobody will run.

Authority is split so a compromised half is bounded. `AEGIS_WORKER_TOKEN` is a
bootstrap credential for **preflight only** — `/v1/health` and `/v1/capabilities`,
which is what the kubelet probes use. Dispatched work requires a per-relationship
credential issued by pairing; the bootstrap token cannot submit, stream or cancel
a job, and a relationship credential authorises only its own relationship.

`/v1/health` and `/v1/capabilities` remain read-only and disclose only what was
actually observed.

The listener speaks plain HTTP inside the Pod. TLS termination with the pinned
OD-06 certificate is the Service/manifest boundary; the coordinator pins that
certificate as its sole trust anchor and aborts on a mismatch.
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import os
import platform
import threading
import time
import uuid
from datetime import datetime, timezone
from contextlib import nullcontext
from pathlib import Path

from fastapi import FastAPI, Header, Query, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import TypeAdapter

from backend.contracts import profiles as inference_profiles
from backend.contracts import v1
from backend.worker import dispatch as dispatch_module
from backend.worker import codegen
from backend.worker import packages as packages_module
from backend.worker import pairing as pairing_module
from backend.worker import runtime
from backend.worker.redis_client import Redis

# ---------------------------------------------------------------- limits ---

MAX_ACTIVE = int(os.environ.get("AEGIS_MAX_ACTIVE", "2"))

# Event streaming is a bounded wait, never an open-ended one.
STREAM_POLL_SECONDS = 0.25    # how often the stored log is re-read
STREAM_IDLE_LIMIT = 90.0      # no new event: assume the executor is gone
STREAM_WALL_LIMIT = 1800.0    # hard ceiling, matching Limits.runtime_seconds

# What this worker executes, per task type. Adding C09 does not widen chat:
# a chat envelope still may not carry a package, and a code envelope still may
# not ask for a capability outside this table.
SUPPORTED_TASK_TYPES = {"chat", "code"}
SUPPORTED_CAPABILITIES = {"text.generate", "code.generate", "code.validate"}
SUPPORTED_OUTPUT_KINDS = {"text", "patch"}

TASK_PROFILES = {
    "chat": {"outputs": {"text"}, "resources": False},
    "code": {"outputs": {"patch"}, "resources": True},
}

VERSION_HEADER = "X-AegisForge-Contract"
_ID = TypeAdapter(v1.Id)

# --------------------------------------------------------------- identity ---

def _node_identity() -> str:
    """A distinct, persistent identity. A shared default would make two workers
    indistinguishable to a coordinator."""
    supplied = os.environ.get("AEGIS_NODE_ID", "").strip()
    if supplied:
        return _ID.validate_python(supplied)
    path = os.environ.get("AEGIS_NODE_ID_FILE", "/tmp/aegisforge-node-id")
    try:
        with open(path) as handle:
            return _ID.validate_python(handle.read().strip())
    except Exception:                                          # noqa: BLE001
        generated = str(uuid.uuid4())
        try:
            with open(path, "w") as handle:
                handle.write(generated)
        except OSError:
            pass          # an ephemeral identity is still distinct per process
        return generated


_CREDENTIAL = os.environ.get("AEGIS_WORKER_TOKEN", "")
if not _CREDENTIAL or len(_CREDENTIAL) < 32:
    # Refuse to START, not merely to answer.
    raise SystemExit(
        "AEGIS_WORKER_TOKEN must be set to at least 32 characters. "
        "The worker will not start without a credential.")

NODE_ID = _node_identity()
DISPLAY_NAME = os.environ.get("AEGIS_NODE_NAME", "aegisforge-worker")
APP_VERSION = os.environ.get("AEGIS_APP_VERSION", "0.1.0")

app = FastAPI(title="AegisForge worker", docs_url=None, redoc_url=None,
              openapi_url=None)

# OD-06 state. The default path is inside the Pod's own writable volume; an
# empty store is the honest starting state and keeps the job routes closed.
PAIRING_PATH = Path(os.environ.get("AEGIS_PAIRING_STATE",
                                   "/var/lib/aegisforge/pairing.json"))
_pairing = pairing_module.PairingStore(PAIRING_PATH)

# AF-010 resource packages. A SEPARATE root from the pairing state above, and
# a separate volume in the manifests: the executor is given the job packages
# and must never be given the relationship credentials.
_packages = packages_module.PackageStore(
    os.environ.get("AEGIS_PACKAGE_ROOT", packages_module.DEFAULT_ROOT))

# AF-005 durable receipt. Constructed only when an address was configured;
# reachability is re-checked per request, because a Redis that answered at
# startup and is gone now must close the routes rather than silently queue.
_receipt_backend: dispatch_module.DispatchQueue | None = None
if os.environ.get("AEGIS_REDIS_HOST"):
    _receipt_backend = dispatch_module.DispatchQueue(Redis(
        os.environ["AEGIS_REDIS_HOST"],
        int(os.environ.get("AEGIS_REDIS_PORT", "6379")),
        password=os.environ.get("AEGIS_REDIS_PASSWORD") or None))

# NO PROCESS-LOCAL ATTEMPT STATE. Everything the job routes need is in Redis,
# which is what lets a restarted API Pod answer for work it never admitted.


def _reconcile_revocations() -> bool:
    for relationship_id in _pairing.pending_revocations():
        if _receipt_backend is None:
            return False
        try:
            _receipt_backend.revoke_relationship(relationship_id)
        except dispatch_module.DispatchError:
            return False
        _pairing.acknowledge_revocation(relationship_id)
    return True


async def _revocation_loop():
    while True:
        try:
            await asyncio.to_thread(_reconcile_revocations)
        except OSError:
            # Persistent pending state survives transient file/lock failures.
            pass
        await asyncio.sleep(5)


@app.on_event("startup")
async def _start_revocation_loop():
    app.state.revocation_task = asyncio.create_task(_revocation_loop())


@app.on_event("shutdown")
async def _stop_revocation_loop():
    task = app.state.revocation_task
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


def _validation_qualified() -> bool:
    # Explicit operator qualification of the deployed sandbox. Redis and
    # inference health cannot establish its isolation or admission behavior.
    return os.environ.get("AEGIS_VALIDATION_QUALIFIED") == "1"


def missing_prerequisites() -> list[str]:
    """What must exist before this worker may accept dispatched work.

    Evaluated per request. Both halves are observations, not configuration: a
    relationship that was revoked and a Redis that stopped answering both close
    the routes again without a restart.
    """
    missing = []
    if _pairing.pending_revocations():
        missing.append("reconciled relationship revocation fences")
    if not _pairing.relationships():
        missing.append("a confirmed pairing relationship (OD-06)")
    if _receipt_backend is None:
        missing.append("a durable dispatch receipt backend (AF-005)")
    elif not _receipt_backend.is_live():
        missing.append("a reachable dispatch queue (AF-005)")
    return missing


# ----------------------------------------------------------------- errors ---

def _failure(code: str, message: str, retryable: bool, status: int) -> JSONResponse:
    """Metadata-only. Never a prompt, path, credential, traceback or raw input."""
    return JSONResponse(
        status_code=status,
        content={"code": code, "message": message[:256], "retryable": retryable},
        headers={VERSION_HEADER: v1.CONTRACT_VERSION})


def _bearer(authorization: str | None) -> str:
    return (authorization or "").removeprefix("Bearer ").strip()


def _contract_guard(contract: str | None, *, allow_legacy: bool = False) -> JSONResponse | None:
    if contract is None:
        return _failure("invalid_request", f"{VERSION_HEADER} is required", False, 400)
    if contract != v1.CONTRACT_VERSION and not (
            allow_legacy and contract == v1.LEGACY_CONTRACT_VERSION):
        return _failure("incompatible_contract",
                        "contract version is not supported by this worker", False, 409)
    return None


def _guard(authorization: str | None, contract: str | None,
           *, allow_legacy: bool = False) -> JSONResponse | None:
    """Preflight authority: the bootstrap token OR any relationship credential.

    `/v1/health` is what the kubelet probes call with `AEGIS_WORKER_TOKEN`, and
    what a paired coordinator calls with its own credential. Neither is
    sufficient for a job route — `_job_guard` below requires the relationship.
    """
    supplied = _bearer(authorization)
    if not supplied:
        return _failure("permission_denied", "unknown or missing worker credential",
                        False, 401)
    if not hmac.compare_digest(supplied, _CREDENTIAL) and _identify(supplied) is None:
        return _failure("permission_denied", "unknown or missing worker credential",
                        False, 401)
    return _contract_guard(contract, allow_legacy=allow_legacy)


def _identify(credential: str) -> dict | None:
    """Which relationship this credential belongs to, or None.

    Every candidate is compared even after a match, so the time taken does not
    reveal the position of a relationship in the store. At most
    `pairing.MAX_RELATIONSHIPS` comparisons, so this stays constant-ish and
    cheap; there is no per-request cache, because a revoked credential must stop
    working immediately rather than at the end of a cache window.
    """
    found = None
    for relationship_id in _pairing.relationships():
        try:
            record = _pairing.authorise(relationship_id, credential)
        except pairing_module.PairingError:
            continue
        found = found or record
    return found


def _job_guard(authorization: str | None, contract: str | None):
    """Job-route authority. Returns (relationship record, None) or (None, refusal).

    The bootstrap token is deliberately rejected here. It is mounted into the
    Pod for probes and is visible to anything that can read the Deployment's
    Secret reference; letting it dispatch work would make pairing decorative.
    """
    supplied = _bearer(authorization)
    denied = _failure("permission_denied",
                      "dispatched work requires a paired relationship credential",
                      False, 401)
    if not supplied:
        return None, denied
    record = _identify(supplied)
    if record is None:
        return None, denied
    if (refusal := _contract_guard(contract)) is not None:
        return None, refusal
    return record, None


def _closed() -> JSONResponse | None:
    """The fail-closed gate on every job route."""
    blockers = missing_prerequisites()
    if not blockers:
        return None
    return _failure(
        "unavailable",
        "this worker cannot accept dispatched work without " + " and ".join(blockers),
        True, 503)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _seconds_until(stamp: str) -> float:
    deadline = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (deadline - datetime.now(timezone.utc)).total_seconds()


# ------------------------------------------------------------------- node ---

def _node(observed: bool, *, contract_version: str = v1.CONTRACT_VERSION) -> dict:
    if not observed:
        node = v1.Node(
            contract_version=contract_version, node_id=NODE_ID,
            display_name=DISPLAY_NAME, app_version=APP_VERSION,
            platform=f"{platform.system()} {platform.machine()}",
            supported_contract_versions=[v1.CONTRACT_VERSION],
            capabilities=[], models=[], inference_profiles=[], health="unknown",
            observed_at=None,
            queue_depth=None, available_memory_bytes=None,
            loaded_model_id=None)
        return node.model_dump(exclude={"inference_profiles"}
                               if contract_version == v1.LEGACY_CONTRACT_VERSION
                               else set())

    probe = runtime.probe()
    models, loaded = [], None
    if probe["reachable"]:
        models = [v1.ModelRef(model_id=model, manifest_sha256=digest,
                              runtime="ollama",
                              runtime_version=probe["server_version"] or "unknown")
                  for model, digest in sorted((probe.get("digests") or {}).items())
                  if model and len(digest) == 64][:16]
        # Installed is not loaded: only an /api/ps residency observation sets this.
        if probe.get("loaded") in {item.model_id for item in models}:
            loaded = probe["loaded"]
    qualified = inference_profiles.for_observation(
        target_profile_id=runtime.TARGET_PROFILE_ID, models=models)
    # Capability is advertised only when this worker could actually accept work.
    eligible = not missing_prerequisites()
    capabilities = set()
    if _validation_qualified() and contract_version == v1.CONTRACT_VERSION:
        capabilities.add("code.validate")
    if any(item.workflow_mode == inference_profiles.CHAT for item in qualified):
        capabilities.add("text.generate")
    if any(item.workflow_mode == inference_profiles.CODE for item in qualified):
        capabilities.add("code.generate")
    # Queue depth is an observation of Redis, and stays `None` when it cannot be
    # observed. A restarted API reporting 0 while work runs would be a
    # measurement the coordinator routes on and that was never true.
    active = None
    if _receipt_backend is not None and _receipt_backend.is_live():
        try:
            depths = [_receipt_backend.active_attempts(relationship_id)
                      for relationship_id in _pairing.relationships()]
            active = sum(depths) if depths else 0
        except dispatch_module.DispatchError:
            pass
    eligible = eligible and active is not None
    node = v1.Node(
        contract_version=contract_version, node_id=NODE_ID,
        display_name=DISPLAY_NAME, app_version=APP_VERSION,
        platform=f"{platform.system()} {platform.machine()}",
        supported_contract_versions=[v1.CONTRACT_VERSION],
        capabilities=sorted(capabilities) if eligible else [],
        models=models,
        inference_profiles=(qualified if contract_version == v1.CONTRACT_VERSION else []),
        health=("healthy" if capabilities and eligible
                else "degraded" if probe["reachable"] or active is not None
                else "unavailable"),
        observed_at=_now(), queue_depth=active,
        available_memory_bytes=None, loaded_model_id=loaded)
    return node.model_dump(exclude={"inference_profiles"}
                           if contract_version == v1.LEGACY_CONTRACT_VERSION
                           else set())


@app.get("/v1/health")
async def health(authorization: str | None = Header(None),
                 x_aegisforge_contract: str | None = Header(None)):
    denied = _guard(authorization, x_aegisforge_contract, allow_legacy=True)
    version = (v1.LEGACY_CONTRACT_VERSION
               if x_aegisforge_contract == v1.LEGACY_CONTRACT_VERSION
               else v1.CONTRACT_VERSION)
    return denied or JSONResponse(_node(observed=True, contract_version=version),
                                  headers={VERSION_HEADER: v1.CONTRACT_VERSION})


@app.get("/v1/capabilities")
async def capabilities(authorization: str | None = Header(None),
                       x_aegisforge_contract: str | None = Header(None)):
    denied = _guard(authorization, x_aegisforge_contract, allow_legacy=True)
    version = (v1.LEGACY_CONTRACT_VERSION
               if x_aegisforge_contract == v1.LEGACY_CONTRACT_VERSION
               else v1.CONTRACT_VERSION)
    return denied or JSONResponse(_node(observed=True, contract_version=version),
                                  headers={VERSION_HEADER: v1.CONTRACT_VERSION})


# ---------------------------------------------------------------- pairing ---

@app.post("/v1/pairing/confirm")
async def pairing_confirm(request: Request,
                          x_aegisforge_contract: str | None = Header(None)):
    """Redeem a one-time code for this relationship's credential.

    Deliberately **not** behind the bootstrap token. Its authority is the
    short-lived single-use code, which reached the coordinator out of band and
    is presented inside the already-pinned TLS channel — OD-06's whole point is
    that a human confirmed the certificate fingerprint before this call.

    The credential is returned once and never again. The worker keeps only a
    salted hash, so this response cannot be reconstructed from worker state.
    """
    if (refusal := _contract_guard(x_aegisforge_contract)) is not None:
        return refusal
    raw = await _read_bounded(request)
    if raw is None:
        return _failure("invalid_request", "request body is too large", False, 413)
    try:
        body = json.loads(raw or b"{}")
        relationship_id = _ID.validate_python(body["relationship_id"])
        workspace_id = _ID.validate_python(body["workspace_id"])
        code = body["pairing_code"]
    except Exception:                                          # noqa: BLE001
        return _failure("invalid_request",
                        "relationship_id, workspace_id and pairing_code are required",
                        False, 422)
    try:
        credential = _pairing.redeem(code, relationship_id=relationship_id,
                                     workspace_id=workspace_id)
    except pairing_module.PairingError as exc:
        status = 409 if exc.code == "idempotency_conflict" else 403
        return _failure(exc.code, exc.message, False, status)
    # The only place the plaintext exists outside the coordinator's Keychain.
    return JSONResponse(
        status_code=201,
        content={"relationship_id": relationship_id, "credential": credential,
                 "node_id": NODE_ID, "contract_version": v1.CONTRACT_VERSION},
        headers={VERSION_HEADER: v1.CONTRACT_VERSION, "Cache-Control": "no-store"})


@app.delete("/v1/pairing/{relationship_id}")
async def pairing_revoke(relationship_id: str,
                         authorization: str | None = Header(None),
                         x_aegisforge_contract: str | None = Header(None)):
    """Delete the stored hash and fence work in flight.

    A relationship may revoke only itself: presenting relationship A's
    credential to delete relationship B is refused as if B did not exist.
    """
    record, refusal = _job_guard(authorization, x_aegisforge_contract)
    if refusal is not None:
        return refusal
    if record["relationship_id"] != relationship_id:
        return _failure("permission_denied",
                        "a credential may revoke only its own relationship",
                        False, 403)
    _pairing.revoke(relationship_id)
    # Fence first-class: the relationship-scoped cancel key stops attempts
    # already running in the executor Pod. A loop over process memory would
    # have fenced nothing — the work is not in this process.
    if not _reconcile_revocations():
        return _failure("redis_lost", "credential revoked; execution fence pending",
                        True, 503)
    return Response(status_code=204, headers={VERSION_HEADER: v1.CONTRACT_VERSION})


# ------------------------------------------------------------- admission ---

def _unsupported(envelope: v1.JobEnvelope) -> str | None:
    """Refuse what this worker cannot execute, rather than ignoring it.

    The task profile is checked as a whole rather than field by field, so a
    chat envelope cannot borrow the Code workflow's package resolution and a
    code envelope cannot ask for the text validator that would let it skip
    `patch.applies`.
    """
    profile = TASK_PROFILES.get(envelope.task_type)
    if profile is None:
        return f"this worker executes only {sorted(SUPPORTED_TASK_TYPES)}"
    capabilities = set(envelope.required_capabilities)
    allowed_capability_sets = ({"text.generate"},) if envelope.task_type == "chat" \
        else ({"code.generate"}, {"code.validate"})
    if capabilities not in allowed_capability_sets:
        return (f"a {envelope.task_type} envelope may require only "
                "one exact supported operation")
    if envelope.output.kind not in profile["outputs"]:
        return (f"a {envelope.task_type} envelope produces only "
                f"{sorted(profile['outputs'])} output")
    validation = capabilities == {"code.validate"}
    expected_validators = ({"patch.applies", "sandbox.exit_zero"}
                           if validation else {"patch.applies"}
                           if envelope.task_type == "code" else {"text.nonempty"})
    if set(envelope.output.validators) != expected_validators:
        return (f"a {envelope.task_type} envelope runs only "
                f"{sorted(expected_validators)}")
    if envelope.attachments:
        return "this worker resolves selected context only, never attachments"
    if envelope.context and not profile["resources"]:
        return "this worker cannot resolve a context package for this task type"
    if profile["resources"] and not envelope.context:
        return "a code envelope must name the files it was packaged with"
    if envelope.target_node_id != NODE_ID:
        return "this envelope targets a different node"
    if envelope.relationship_id is None:
        return "a dispatched envelope must carry a relationship"
    if not _pairing.is_active(envelope.relationship_id):
        # Verification, not merely presence. An empty or revoked store closes.
        return "this relationship has not been confirmed by pairing"
    if validation and not _validation_qualified():
        return "sandbox validation is not qualified on this worker"
    if validation and envelope.model is not None:
        return "sandbox validation does not run a model"
    if not validation:
        if envelope.model is None:
            return "a generation envelope must name its selected model"
        observed = runtime.probe()
        digest = (observed.get("digests") or {}).get(envelope.model.model_id)
        if digest != envelope.model.manifest_sha256:
            return "the selected model is not installed with the advertised digest"
        if envelope.inference is None:
            return "generation requires qualified inference semantics"
        qualified = runtime.resolve_profile(envelope.inference.profile_id, observed)
        if qualified is None:
            return "the requested inference profile is stale or not qualified here"
        try:
            inference_profiles.validate_request(
                qualified, envelope.inference, envelope.model)
        except ValueError:
            return "the requested inference semantics are incompatible"
        expected_workflow = (inference_profiles.CHAT if envelope.task_type == "chat"
                             else inference_profiles.CODE)
        if envelope.inference.workflow_mode != expected_workflow:
            return "the requested workflow mode does not match this task"
        if envelope.task_type == "chat":
            if envelope.inference.decoder != "text" or \
                    envelope.inference.decoder_schema_sha256 is not None:
                return "chat requires the qualified text decoder"
        else:
            schema_hash = inference_profiles.schema_sha256(codegen.PROPOSAL_SCHEMA)
            if envelope.inference.decoder != "json_schema" or \
                    envelope.inference.decoder_schema_sha256 != schema_hash:
                return "code requires the qualified whole-file JSON decoder"
    if profile["resources"]:
        # The envelope may only reference what was actually uploaded for THIS
        # attempt. A submission whose package is missing, belongs to another
        # attempt, or does not contain every named resource is refused before
        # a receipt exists, so nothing is queued that could not be resolved.
        stored = _packages.manifest(
            relationship_id=envelope.relationship_id,
            workspace_id=envelope.workspace_id, attempt_id=envelope.attempt_id)
        if stored is None:
            return "no resource package has been uploaded for this attempt"
        available = {entry["resource_id"]: entry
                     for entry in stored.get("resources", [])}
        for reference in envelope.context:
            entry = available.get(reference.resource_id)
            if entry is None:
                return "this envelope references a resource that was not packaged"
            if entry["sha256"] != reference.sha256 or \
                    entry["size_bytes"] != reference.size_bytes:
                return "a referenced resource does not match the stored package"
    return None


def idempotency_scope(key: str | None, envelope: v1.JobEnvelope) -> str:
    """A UUIDv4 key, scoped to the verified relationship, route and resource.

    The contract's `Id` is a UUIDv4; an arbitrary string is not an idempotency
    key. Scoping includes the relationship so a key cannot cross relationships.
    """
    validated = _ID.validate_python(key)          # raises on anything else
    return hashlib.sha256(
        f"POST:/v1/jobs:{envelope.relationship_id}:{envelope.workspace_id}"
        f":{envelope.job_id}:{validated}".encode()).hexdigest()


async def _read_bounded(request: Request) -> bytes | None:
    """Stop reading past the limit instead of buffering the whole body first."""
    total, chunks = 0, []
    async for chunk in request.stream():
        total += len(chunk)
        if total > v1.MAX_REQUEST_BYTES:
            return None
        chunks.append(chunk)
    return b"".join(chunks)


# ------------------------------------------------------------- packages ---

async def _read_package_body(request: Request) -> bytes | None:
    """A larger ceiling than a job envelope, and still a hard stop."""
    total, chunks = 0, []
    async for chunk in request.stream():
        total += len(chunk)
        if total > packages_module.MAX_BODY_BYTES:
            return None
        chunks.append(chunk)
    return b"".join(chunks)


@app.post("/v1/packages")
async def upload_package(request: Request,
                         authorization: str | None = Header(None),
                         x_aegisforge_contract: str | None = Header(None),
                         content_type: str | None = Header(None),
                         content_encoding: str | None = Header(None)):
    """Store one attempt's selected files, before its envelope is dispatched.

    Bound to the authenticated relationship, the relationship's workspace and
    one attempt. An identical retry replays the stored receipt; a different
    package for the same attempt is a conflict, because the attempt has already
    been told what it is running against.
    """
    relationship, denied = _job_guard(authorization, x_aegisforge_contract)
    if denied:
        return denied
    if (shut := _closed()) is not None:
        return shut
    if content_encoding:
        return _failure("invalid_request", "compressed request bodies are not accepted",
                        False, 415)
    if not (content_type or "").startswith("application/json"):
        return _failure("invalid_request", "Content-Type must be application/json",
                        False, 415)

    raw = await _read_package_body(request)
    if raw is None:
        return _failure("invalid_request", "package body is too large", False, 413)
    try:
        payload = json.loads(raw)
    except ValueError:
        return _failure("invalid_request", "package body is not JSON", False, 400)
    if not isinstance(payload, dict):
        return _failure("invalid_request", "package body is not an object", False, 400)
    if payload.get("contract_version") != v1.CONTRACT_VERSION:
        return _failure("incompatible_contract",
                        "package contract version is not supported", False, 409)

    # Authority first: the credential that authenticated decides which
    # relationship and workspace this package may belong to. A body naming
    # another one is a permission failure, not a validation failure.
    if payload.get("relationship_id") != relationship["relationship_id"]:
        return _failure("permission_denied",
                        "this package belongs to a different relationship", False, 403)
    if payload.get("workspace_id") != relationship["workspace_id"]:
        return _failure("permission_denied",
                        "this package belongs to a different workspace", False, 403)
    attempt_id = payload.get("attempt_id")
    try:
        _ID.validate_python(attempt_id)
    except Exception:                                          # noqa: BLE001
        return _failure("invalid_request", "attempt_id must be a UUIDv4", False, 400)

    try:
        validated = packages_module.validate(payload)
        _packages.purge_expired(is_active=_receipt_backend.is_active)
        stored = _packages.store(
            relationship_id=relationship["relationship_id"],
            workspace_id=relationship["workspace_id"],
            attempt_id=attempt_id, validated=validated)
    except packages_module.PackageError as exc:
        return _failure(exc.code, exc.message, exc.code in ("internal_error", "unavailable"),
                        exc.status)
    except dispatch_module.DispatchError as exc:
        return _failure(exc.code, exc.message, exc.retryable, exc.status)
    except OSError:
        return _failure("internal_error", "package storage is unavailable", True, 503)

    receipt = {"attempt_id": attempt_id,
               "package_sha256": stored["package_sha256"],
               "file_count": stored["file_count"],
               "total_bytes": stored["total_bytes"],
               "stored_at": stored["stored_at"],
               "replayed": bool(stored.get("replayed"))}
    return JSONResponse(status_code=200 if receipt["replayed"] else 201,
                        content=receipt,
                        headers={VERSION_HEADER: v1.CONTRACT_VERSION})


@app.post("/v1/jobs")
async def submit(request: Request,
                 authorization: str | None = Header(None),
                 x_aegisforge_contract: str | None = Header(None),
                 idempotency_key: str | None = Header(None),
                 content_type: str | None = Header(None),
                 content_encoding: str | None = Header(None)):
    relationship, denied = _job_guard(authorization, x_aegisforge_contract)
    if denied:
        return denied
    if content_encoding:
        return _failure("invalid_request", "compressed request bodies are not accepted",
                        False, 415)
    if not (content_type or "").startswith("application/json"):
        return _failure("invalid_request", "Content-Type must be application/json",
                        False, 415)

    raw = await _read_bounded(request)
    if raw is None:
        return _failure("invalid_request", "request body is too large", False, 413)
    try:
        envelope = v1.parse_message(v1.JobEnvelope, raw)
    except Exception:                                          # noqa: BLE001
        return _failure("invalid_request", "job envelope failed contract validation",
                        False, 422)
    try:
        scope = idempotency_scope(idempotency_key, envelope)
    except Exception:                                          # noqa: BLE001
        return _failure("invalid_request",
                        "Idempotency-Key must be a UUIDv4", False, 400)

    if envelope.relationship_id != relationship["relationship_id"]:
        # The credential that authenticated is the one whose work this must be.
        # Without this, any paired coordinator could dispatch into another
        # relationship's queue and read its events.
        return _failure("permission_denied",
                        "this envelope belongs to a different relationship",
                        False, 403)
    if envelope.workspace_id != relationship["workspace_id"]:
        return _failure("permission_denied",
                        "this envelope belongs to a different workspace", False, 403)
    body_digest = hashlib.sha256(raw).hexdigest()
    relationship_id = relationship["relationship_id"]
    if _receipt_backend is None:
        return _closed()
    try:
        replay = _receipt_backend.replay_receipt(
            relationship_id, idempotency_key=idempotency_key,
            scope=scope, body_digest=body_digest)
    except dispatch_module.DispatchError as exc:
        return _failure(exc.code, exc.message, exc.retryable, exc.status)
    if replay is not None:
        return JSONResponse(status_code=202, content=replay,
                            headers={VERSION_HEADER: v1.CONTRACT_VERSION})
    if (shut := _closed()) is not None:
        return shut
    if envelope.cancel_requested:
        return _failure("cancelled_by_user",
                        "this envelope was already cancelled before dispatch", False, 409)
    remaining = _seconds_until(envelope.deadline_at)
    if remaining <= 0:
        return _failure("deadline_exceeded", "this envelope expired before admission",
                        False, 409)

    try:
        # Lock package expiry against admission from the manifest check
        # through the durable receipt. Chat has no package dependency.
        with (_packages.locked() if envelope.task_type == "code" else nullcontext()):
            if (reason := _unsupported(envelope)) is not None:
                semantic_terms = ("profile", "inference", "reasoning", "decoder",
                                  "context", "workflow mode")
                code = ("incompatible_profile" if any(term in reason for term in semantic_terms)
                        else "invalid_request")
                return _failure(code, reason, False, 422)
            if not _pairing.is_active(relationship_id):
                return _failure("permission_denied", "relationship was revoked", False, 403)
            # Unknown depth closes admission. Capacity itself is enforced
            # atomically by enqueue, including concurrent receipt replay.
            _receipt_backend.active_attempts(relationship_id)
            payload = _attempt_record(envelope, "queued").model_dump()
            stored = _receipt_backend.enqueue(
                envelope, scope=scope, body_digest=body_digest,
                idempotency_key=idempotency_key, epoch=relationship["epoch"],
                attempt_payload=payload, max_active=MAX_ACTIVE)
    except dispatch_module.DispatchError as exc:
        return _failure(exc.code, exc.message, exc.retryable, exc.status)
    except OSError:
        return _failure("internal_error", "package storage is unavailable", True, 503)

    return JSONResponse(status_code=202, content=stored,
                        headers={VERSION_HEADER: v1.CONTRACT_VERSION})


# ----------------------------------------------------------------- reads ---
#
# NOTHING HERE CONSULTS PROCESS MEMORY. Execution moved to the executor Pod at
# C06 and the receipt lives in Redis, so an API Pod that restarts mid-attempt
# must still answer for work it no longer remembers. Every route below resolves
# the attempt through `find_attempt`, which reads the dispatch stream the
# receipt was written to. A dictionary here would answer 404 for running work.


def _resolve(job_id: str, attempt_id: str, relationship: dict):
    """The envelope this worker admitted, or None if it never did.

    Also the authorization check: an envelope belongs to exactly one
    relationship, workspace and job, so a caller holding relationship A's
    credential cannot read or cancel B's attempt by guessing its ID.
    """
    if _receipt_backend is None:
        return None
    try:
        envelope = _receipt_backend.find_attempt(
            relationship["relationship_id"], attempt_id)
    except dispatch_module.DispatchError:
        return None
    if envelope is None or envelope.job_id != job_id:
        return None
    if (envelope.relationship_id != relationship["relationship_id"]
            or envelope.workspace_id != relationship["workspace_id"]):
        return None
    return envelope


def _attempt_record(envelope: v1.JobEnvelope, state: str) -> v1.Attempt:
    """Build the contract record from the envelope plus the observed state.

    Reconstructed rather than remembered: the envelope is durable and the state
    comes from the executor's event log, so the same answer survives a restart.
    """
    stamp = _now()
    started = stamp if state in {"running", "validating", "completed"} else None
    finished = stamp if state in v1.TERMINAL_ATTEMPT_STATES else None
    return v1.Attempt(
        contract_version=v1.CONTRACT_VERSION, workspace_id=envelope.workspace_id,
        job_id=envelope.job_id, step_id=envelope.step_id,
        attempt_id=envelope.attempt_id, retry_of=None, node_id=NODE_ID,
        model=envelope.model, state=state,
        route_reason="worker: enqueued for executor dispatch",
        created_at=envelope.created_at, started_at=started,
        finished_at=finished, queue_ms=None, runtime_ms=None,
        error=_stop_reason(state), artifacts=[])


def _observed_state(relationship_id: str, attempt_id: str) -> str:
    """The attempt's state, derived from the executor's own events.

    "queued" when the log is empty: an admitted attempt the executor has not
    picked up yet has genuinely not started, and inventing a terminal state
    would be a claim about work that has not happened.
    """
    if _receipt_backend is None:
        return "queued"
    try:
        events = _receipt_backend.read_events(relationship_id, attempt_id,
                                              admitted=True)
    except dispatch_module.DispatchError:
        return "queued"
    state = "queued"
    for event in events:
        if event.get("data", {}).get("kind") == "attempt.state":
            state = event["data"]["current"]
    return state


def _stop_reason(state: str) -> dict | None:
    """The Attempt validator requires exactly one typed reason on a stop.

    The executor reports the state change; the reason here is the generic one
    for that state, because the API did not observe the cause. It never claims
    `cancelled_by_user` for a failure — the contract forbids that pairing.
    """
    return {
        "cancelled": {"code": "cancelled_by_user",
                      "message": "cancelled before completion", "retryable": True},
        "failed": {"code": "internal_error",
                   "message": "the executor reported a failed attempt",
                   "retryable": True},
        "interrupted": {"code": "worker_lost",
                        "message": "the executor stopped without finishing",
                        "retryable": True},
    }.get(state)


@app.get("/v1/jobs/{job_id}")
async def poll(job_id: str, attempt_id: str = Query(...),
               authorization: str | None = Header(None),
               x_aegisforge_contract: str | None = Header(None)):
    relationship, denied = _job_guard(authorization, x_aegisforge_contract)
    if denied:
        return denied
    if (shut := _closed()) is not None:
        return shut
    envelope = _resolve(job_id, attempt_id, relationship)
    if envelope is None:
        return _failure("unavailable", "no such attempt for this job", False, 404)
    state = _observed_state(relationship["relationship_id"], attempt_id)
    # Exactly the contract's Attempt: no metrics, no counts, no extra fields.
    return JSONResponse(_attempt_record(envelope, state).model_dump(),
                        headers={VERSION_HEADER: v1.CONTRACT_VERSION})


@app.get("/v1/jobs/{job_id}/events")
async def events(job_id: str, attempt_id: str = Query(...), after: int = Query(0),
                 authorization: str | None = Header(None),
                 x_aegisforge_contract: str | None = Header(None)):
    """Stream this attempt's events until it reaches a terminal state.

    **This waits.** A single snapshot of the log was the earlier behaviour and
    it was wrong: immediately after submission the log is empty or holds only
    `queued`, so the coordinator saw a stream end with no terminal state and
    marked perfectly good work `interrupted`. The executor is a different Pod,
    so there is no in-process queue to attach to; the connection is held open
    and the log is re-read instead.

    Three bounds, because an unbounded wait is its own failure:

    * the attempt's own `deadline_at` — the work cannot outlive it;
    * `STREAM_IDLE_LIMIT` with no new event, which catches an executor that
      died between its last event and its terminal one;
    * the cancellation key, so a cancelled attempt stops streaming promptly
      rather than waiting out the deadline.

    `after` makes it resumable: a coordinator that reconnects passes the last
    sequence it persisted and receives only what it missed, so a reconnect
    cannot duplicate output.
    """
    relationship, denied = _job_guard(authorization, x_aegisforge_contract)
    if denied:
        return denied
    if (shut := _closed()) is not None:
        return shut
    envelope = _resolve(job_id, attempt_id, relationship)
    if envelope is None:
        # No receipt at all. Distinct from an admitted attempt with no events
        # yet, which is handled below by waiting rather than refusing.
        try:
            _receipt_backend.read_events(relationship["relationship_id"], attempt_id)
        except dispatch_module.DispatchError as exc:
            return _failure(exc.code, exc.message, exc.retryable, exc.status)
        return _failure("unavailable", "no such attempt for this job", False, 404)

    relationship_id = relationship["relationship_id"]
    budget = min(_seconds_until(envelope.deadline_at), STREAM_WALL_LIMIT)

    async def stream():
        cursor = max(0, after)
        deadline = time.monotonic() + max(0.0, budget)
        quiet_since = time.monotonic()
        while True:
            try:
                pending = _receipt_backend.read_events(
                    relationship_id, attempt_id, after_sequence=cursor,
                    admitted=True)
            except dispatch_module.DispatchError:
                return          # Redis went away; the coordinator sees the cut
            for payload in pending:
                try:
                    event = v1.Event.model_validate(payload)
                except Exception:                              # noqa: BLE001
                    continue    # never forward a record the contract rejects
                cursor = max(cursor, event.sequence)
                quiet_since = time.monotonic()
                yield v1.sse_frame(event)
            state = _observed_state(relationship_id, attempt_id)
            if state in v1.TERMINAL_ATTEMPT_STATES:
                return
            now = time.monotonic()
            if now >= deadline or now - quiet_since > STREAM_IDLE_LIMIT:
                return
            try:
                if _receipt_backend.cancelled(relationship_id, attempt_id):
                    # Keep reading briefly so the executor's own cancelled
                    # event is delivered rather than cut off mid-flight.
                    deadline = min(deadline, now + STREAM_POLL_SECONDS * 4)
            except dispatch_module.DispatchError:
                return
            await asyncio.sleep(STREAM_POLL_SECONDS)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-store",
                                      VERSION_HEADER: v1.CONTRACT_VERSION})


@app.delete("/v1/jobs/{job_id}")
async def cancel(job_id: str, attempt_id: str = Query(...),
                 authorization: str | None = Header(None),
                 x_aegisforge_contract: str | None = Header(None)):
    """Record the cancellation where the executor will see it.

    Setting a flag in this process would cancel nothing: the work is running in
    another Pod, and after an API restart this process never admitted it at all.
    The Redis key is the cancellation boundary, and the executor polls it.
    """
    relationship, denied = _job_guard(authorization, x_aegisforge_contract)
    if denied:
        return denied
    if (shut := _closed()) is not None:
        return shut
    if _resolve(job_id, attempt_id, relationship) is None:
        return _failure("unavailable", "no such attempt for this job", False, 404)
    try:
        _receipt_backend.request_cancel(relationship["relationship_id"], attempt_id)
    except dispatch_module.DispatchError as exc:
        return _failure(exc.code, exc.message, exc.retryable, exc.status)
    # A cancelled attempt will never read its package again. Removing exactly
    # this attempt's directory — never a wider tree — keeps selected repository
    # text from outliving the request that sent it.
    try:
        _packages.purge(relationship_id=relationship["relationship_id"],
                        workspace_id=relationship["workspace_id"],
                        attempt_id=attempt_id)
    except (OSError, packages_module.PackageError):
        pass
    return Response(status_code=202, headers={VERSION_HEADER: v1.CONTRACT_VERSION})
