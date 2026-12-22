"""AF-005 durable dispatch: the receipt that makes a 202 honest.

The worker API previously refused every job because "an in-memory dictionary is
not a durable receipt". This is the receipt. `POST /v1/jobs` writes the
validated envelope into a Redis Stream **before** it answers, so an API process
that dies one instruction after the 202 leaves work an executor can still find.

Every key and limit comes from `backend.contracts.v1`; none is redefined here.
`redis_key` fixes the layout:

    af:1.0:<relationship>:dispatch                  the work stream
    af:1.0:<relationship>:events:<attempt>          that attempt's event log
    af:1.0:<relationship>:lease:<attempt>           who owns it, and until when
    af:1.0:<relationship>:cancel:<attempt>          a cancellation request
    af:1.0:<relationship>:heartbeat:<attempt>       liveness of the owner
    af:1.0:<relationship>:idempotency:<key>         one answer per key

Dispatch entries and active envelopes survive replay expiry. The executor uses
a unique lease generation for every claim, fences each event and acknowledgement
in Redis, and keeps the terminal marker until its dispatch entry is retired.
"""

from __future__ import annotations

import json
import time
import uuid

from backend.contracts import v1
from backend.worker.redis_client import Redis, RedisError, RedisUnavailable

# A reserved-but-unfinished receipt is retried by the client, so it need only
# outlive one dispatch round trip; a completed one is kept for the contract's
# retention window so a client retry gets the same answer.
RESERVATION_SECONDS = 60

# --------------------------------------------------------------------------
# Atomic operations. Each exists because the read-then-write version has a
# window in which two callers both believe they won.
# --------------------------------------------------------------------------

# Queue the envelope and mark the receipt accepted together. Either the work is
# dispatched and the caller is told so, or neither happened.
# Active entries and their envelopes are retained independently of replay.
COMMIT_DISPATCH = """
if redis.call('GET', KEYS[2]) ~= ARGV[9] then return 'unknown' end
if redis.call('EXISTS', KEYS[5]) == 1 then
  redis.call('DEL', KEYS[2]); return 'revoked'
end
if redis.call('SCARD', KEYS[3]) >= tonumber(ARGV[8]) then
  redis.call('DEL', KEYS[2]); return 'full'
end
if redis.call('EXISTS', KEYS[4]) == 1 then
  redis.call('DEL', KEYS[2]); return 'duplicate'
end
local entry = redis.call('XADD', KEYS[1], '*',
                         'envelope', ARGV[2], 'attempt_id', ARGV[3],
                         'epoch', ARGV[4], 'enqueued_at', ARGV[5])
redis.call('SADD', KEYS[3], ARGV[3])
redis.call('SET', KEYS[4], ARGV[2])
redis.call('SET', KEYS[2], ARGV[6], 'EX', tonumber(ARGV[7]))
return entry
"""

CLEAR_RESERVATION = """
if redis.call('GET', KEYS[1]) ~= ARGV[1] then return 0 end
redis.call('DEL', KEYS[1])
return 1
"""

PUBLISH_EVENT = """
if redis.call('GET', KEYS[1]) ~= ARGV[1] then return 0 end
if ARGV[9] ~= '1' and (redis.call('EXISTS', KEYS[6]) == 1 or
                       redis.call('EXISTS', KEYS[7]) == 1) then return 0 end
redis.call('XADD', KEYS[2], 'MAXLEN', '~', ARGV[2], '*',
           'event', ARGV[3], 'sequence', ARGV[4])
redis.call('EXPIRE', KEYS[2], tonumber(ARGV[5]))
redis.call('SET', KEYS[3], ARGV[6])
if ARGV[7] == '1' then
  redis.call('SREM', KEYS[4], ARGV[8])
end
return 1
"""

ACKNOWLEDGE_OWNED = """
if redis.call('GET', KEYS[1]) ~= ARGV[1] then return 0 end
redis.call('XACK', KEYS[2], ARGV[2], ARGV[3])
redis.call('XDEL', KEYS[2], ARGV[3])
redis.call('EXPIRE', KEYS[3], tonumber(ARGV[4]))
redis.call('EXPIRE', KEYS[4], tonumber(ARGV[4]))
return 1
"""


def _index(relationship_id, kind, attempt_id=None):
    prefix = v1.redis_key("dispatch", relationship_id)
    return f"{prefix}:{kind}" + (f":{attempt_id}" if attempt_id else "")


# Extend a lease only while we still hold it. A blind EXPIRE would let a slow
# executor keep alive a lease another executor legitimately reclaimed.
EXTEND_LEASE = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  redis.call('EXPIRE', KEYS[1], tonumber(ARGV[2]))
  redis.call('SET', KEYS[2], ARGV[3], 'EX', tonumber(ARGV[4]))
  return 1
end
return 0
"""

# Release only our own lease. Deleting unconditionally would drop the lease of
# whoever reclaimed the attempt after ours expired.
RELEASE_LEASE = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  redis.call('DEL', KEYS[1])
  redis.call('DEL', KEYS[2])
  return 1
end
return 0
"""


class DispatchError(Exception):
    """Carries the contract failure code the route should return."""

    def __init__(self, code: str, message: str, retryable: bool, status: int):
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable
        self.status = status


def _definite(detail: str) -> DispatchError:
    """No dispatch exists, and that is KNOWN.

    `redis_lost` is the code the coordinator treats as proof that nothing was
    accepted, so it authorises local fallback. Raise it only where the dispatch
    command provably never reached Redis.
    """
    return DispatchError("redis_lost", detail, True, 503)


def _unknown(detail: str) -> DispatchError:
    """A dispatch MAY exist and we could not find out.

    Deliberately not `redis_lost`. Atomic server-side mutation does not prove
    the client learned the outcome: Redis can run `COMMIT_DISPATCH` and the
    connection can die before the reply arrives, and reporting that as "nothing
    was accepted" lets the coordinator run locally while the executor is
    already running the same attempt. `internal_error` is outside the
    coordinator's `DEFINITE_REFUSALS`, so it becomes `ReceiptUnknown` there and
    no fallback follows.
    """
    return DispatchError(
        "internal_error",
        f"{detail} The dispatch state could not be confirmed; this attempt may "
        "be running. It was NOT refused.", True, 503)


class DispatchQueue:
    """The worker API's half: enqueue, cancel, replay. It never executes work."""

    def __init__(self, redis: Redis):
        self.redis = redis

    # ------------------------------------------------------------- receipt ---

    def enqueue(self, envelope: v1.JobEnvelope, *, scope: str, body_digest: str,
                idempotency_key: str, epoch: int, attempt_payload: dict,
                max_active: int = v1.MAX_DISPATCH_ENTRIES) -> dict:
        """Persist the envelope, then return the attempt payload for the 202.

        Returns the *stored* payload on a replayed key, so a retried request and
        the original answer describe the same attempt rather than two.
        """
        relationship_id = envelope.relationship_id
        key = v1.redis_key("idempotency", relationship_id, idempotency_key)
        record = {"scope": scope, "body": body_digest, "state": "reserved",
                  "attempt": attempt_payload, "reservation": str(uuid.uuid4())}

        # PHASE ONE — reserve. Nothing has been queued yet, so a failure here
        # is definite: the dispatch command was never sent.
        try:
            reserved = self.redis.set(key, json.dumps(record), nx=True,
                                      ex=RESERVATION_SECONDS)
        except RedisUnavailable as exc:
            raise _definite("the dispatch queue is unavailable and nothing was "
                            "sent to it.") from exc
        except RedisError as exc:
            raise _definite(f"the dispatch queue refused the reservation: {exc}") from exc

        if not reserved:
            return self._replay_receipt(key, scope, body_digest)

        # PHASE TWO — commit. From here the outcome is NOT knowable from the
        # exception alone. The command is atomic on the server, which says
        # nothing about whether its reply reached this process.
        reservation = json.dumps(record)
        record["state"] = "accepted"
        try:
            result = self.redis.eval(
                COMMIT_DISPATCH,
                [v1.redis_key("dispatch", relationship_id), key,
                 _index(relationship_id, "active"),
                 _index(relationship_id, "envelope", envelope.attempt_id),
                 v1.redis_key("cancel", relationship_id, relationship_id)],
                [v1.MAX_DISPATCH_ENTRIES, envelope.model_dump_json(),
                 envelope.attempt_id, str(epoch), _now(),
                 json.dumps(record), v1.RETENTION_SECONDS,
                 min(max_active, v1.MAX_DISPATCH_ENTRIES), reservation])
            if result in (b"full", b"revoked", b"duplicate"):
                if result == b"full":
                    raise DispatchError("unavailable", "worker capacity is full", True, 429)
                raise DispatchError("idempotency_conflict", "attempt unavailable", False, 409)
            if result == b"unknown":
                raise _unknown("the reservation changed before commit.")
            return attempt_payload
        except (RedisUnavailable, RedisError) as exc:
            return self._after_ambiguous_commit(key, reservation, record, exc)

    def _after_ambiguous_commit(self, key: str, reservation: str, record: dict,
                                cause: Exception) -> dict:
        """Resolve a lost commit reply against the exact reservation."""
        try:
            stored = self.redis.get(key)
            if stored is not None:
                observed = json.loads(stored)
                if observed == record:
                    return observed["attempt"]
                if stored == reservation and self.redis.eval(
                        CLEAR_RESERVATION, [key], [reservation]):
                    raise _definite("the dispatch did not commit.") from cause
        except (RedisUnavailable, RedisError, ValueError) as exc:
            raise _unknown("the dispatch queue stopped answering while "
                           "confirming the commit.") from exc
        raise _unknown("the dispatch state could not be read back.") from cause

    def replay_receipt(self, relationship_id: str, *, idempotency_key: str,
                       scope: str, body_digest: str) -> dict | None:
        key = v1.redis_key("idempotency", relationship_id, idempotency_key)
        try:
            if self.redis.get(key) is None:
                return None
        except (RedisError, RedisUnavailable) as exc:
            raise _unknown("the stored receipt could not be read.") from exc
        return self._replay_receipt(key, scope, body_digest)

    def _replay_receipt(self, key: str, scope: str, body_digest: str) -> dict:
        """Answer a request whose key was already reserved.

        A reservation this request did not make belongs to an earlier attempt
        at the SAME dispatch — the coordinator uses one key per attempt — so a
        reservation whose outcome is not yet recorded is UNKNOWN, not a
        refusal. Reporting it as definite would let the coordinator run locally
        while the earlier request's dispatch is on its way to an executor.
        """
        try:
            stored = self.redis.get(key)
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("the stored receipt could not be read.") from exc
        if stored is None:
            # Reserved a moment ago and now gone: expired, or another process
            # is mid-commit. Either way this cannot prove non-acceptance.
            raise _unknown("a request for this key is in flight and its "
                           "receipt is not readable.")
        try:
            record = json.loads(stored)
            same = (record["scope"] == scope and record["body"] == body_digest)
        except (ValueError, KeyError, TypeError) as exc:
            raise _unknown("the stored receipt is unreadable.") from exc
        if not same:
            # A definite refusal: this key names a different request, so this
            # one was never accepted under it.
            raise DispatchError("idempotency_conflict",
                                "this key was used with a different request body",
                                False, 409)
        if record.get("state") != "accepted":
            raise _unknown("a request for this key is still in flight.")
        return record["attempt"]

    # -------------------------------------------------------- cancellation ---

    def request_cancel(self, relationship_id: str, attempt_id: str) -> None:
        """Set the cancellation flag the executor polls.

        Cancellation is written to Redis rather than held in the API process,
        so it reaches an executor in another Pod — the boundary the coordinator
        must be able to cross to cancel remote work.
        """
        try:
            self.redis.set(v1.redis_key("cancel", relationship_id, attempt_id),
                           "1", ex=v1.RETENTION_SECONDS)
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("cancellation could not be recorded") from exc

    def cancelled(self, relationship_id: str, attempt_id: str) -> bool:
        """Whether a cancellation has been recorded for this attempt.

        Read by the streaming route so a cancelled attempt stops streaming
        promptly instead of waiting out its deadline.
        """
        try:
            return self.redis.get(
                v1.redis_key("cancel", relationship_id, attempt_id)) is not None
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("the cancellation flag is unavailable") from exc

    def revoke_relationship(self, relationship_id: str) -> None:
        """Fence every attempt of a revoked relationship.

        A relationship-scoped cancel key: the identifier is the relationship's
        own ID, which `redis_key` accepts because it is a valid contract `Id`.
        The executor checks it before starting an attempt and while running one,
        so revocation stops work in flight rather than only refusing new work —
        `security.md` 4.1 requires exactly that.
        """
        try:
            self.redis.set(
                v1.redis_key("cancel", relationship_id, relationship_id),
                "revoked")
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("the relationship revocation fence was not confirmed.") from exc

    # ------------------------------------------------------ attempt lookup ---

    def find_attempt(self, relationship_id: str, attempt_id: str) -> v1.JobEnvelope | None:
        """Read an admitted envelope independently of replay retention."""
        try:
            body = self.redis.get(_index(relationship_id, "envelope", attempt_id))
            if body is not None:
                return v1.parse_message(v1.JobEnvelope, body.encode("utf-8"))
            # Retained legacy receipts remain readable during a drained upgrade.
            for _, fields in self._pages(v1.redis_key("dispatch", relationship_id),
                                         v1.MAX_DISPATCH_ENTRIES):
                if fields.get("attempt_id") == attempt_id:
                    return v1.parse_message(v1.JobEnvelope, fields["envelope"].encode("utf-8"))
        except (RedisUnavailable, RedisError, ValueError) as exc:
            raise _unknown("the dispatch record is unavailable.") from exc
        return None

    def active_attempts(self, relationship_id: str) -> int:
        try:
            return self.redis.scard(_index(relationship_id, "active"))
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("active capacity is unavailable.") from exc

    def is_active(self, relationship_id: str, attempt_id: str) -> bool:
        try:
            return self.redis.sismember(_index(relationship_id, "active"), attempt_id)
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("active capacity is unavailable.") from exc

    def _pages(self, key, limit):
        # Allow approximate trimming overhead but bound a moving stream.
        remaining = limit * 2
        start = "-"
        while True:
            entries = self.redis.xrange(key, start=start, count=16)
            if not entries:
                return
            remaining -= len(entries)
            cursor = "(" + entries[-1][0]
            if remaining < 0 or cursor == start:
                raise _unknown("the replay window could not be read safely.")
            yield from entries
            start = cursor

    # -------------------------------------------------------------- events ---

    def terminal_state(self, relationship_id: str, attempt_id: str) -> str | None:
        """Read the durable outcome, with legacy replay as a fallback."""
        progress = self._progress(relationship_id, attempt_id)
        if progress:
            current = progress["state"]
            return current if current in v1.TERMINAL_ATTEMPT_STATES else None
        events = self._stored_events(relationship_id, attempt_id)
        state = None
        for event in events:
            if event.data.kind == "attempt.state":
                state = event.data.current
        return state if state in v1.TERMINAL_ATTEMPT_STATES else None

    def _stored_events(self, relationship_id: str, attempt_id: str) -> list:
        key = v1.redis_key("events", relationship_id, attempt_id)
        try:
            entries = list(self._pages(key, v1.MAX_EVENT_ENTRIES))
        except (RedisUnavailable, RedisError) as exc:
            raise _unknown("the event log is unavailable.") from exc
        events = []
        for _, fields in entries:
            body = fields.get("event")
            if not body:
                continue
            try:
                events.append(v1.parse_message(v1.Event, body.encode("utf-8")))
            except Exception:                                  # noqa: BLE001
                continue        # a record that fails the contract is dropped
        events.sort(key=lambda item: item.sequence)
        return events

    def read_events(self, relationship_id: str, attempt_id: str,
                    after_sequence: int = 0, *, admitted: bool = False) -> list[dict]:
        """Replay stored worker events in sequence order.

        `events_expired` means the record is gone, which a caller must be able
        to tell from "nothing has happened yet" — an empty list would read as a
        completed attempt with no output. But an attempt the worker has
        *admitted* and not yet started legitimately has no events, and calling
        that expired would fail work that is about to run. `admitted=True` says
        the caller already confirmed the receipt exists, so an empty log is
        "not yet", not "gone".
        """
        events = self._stored_events(relationship_id, attempt_id)
        pending = [event for event in events if event.sequence > after_sequence]
        gap = any(event.sequence != expected for expected, event in
                  enumerate(pending, start=after_sequence + 1))
        if gap or (not events and (not admitted or self._progress(relationship_id, attempt_id))):
            raise DispatchError(
                "events_expired",
                "this attempt's events are no longer available for replay",
                False, 410)
        return [json.loads(event.model_dump_json()) for event in pending]

    def _progress(self, relationship_id, attempt_id):
        try:
            progress = self.redis.get(_index(relationship_id, "progress", attempt_id))
            return json.loads(progress) if progress else None
        except (RedisError, RedisUnavailable, ValueError) as exc:
            raise _unknown("the attempt state is unavailable.") from exc

    def is_live(self) -> bool:
        return self.redis.ping()


class ExecutorSession:
    """The executor's half: claim, lease, heartbeat, emit, acknowledge."""

    def __init__(self, redis: Redis, relationship_id: str, consumer: str):
        self.redis = redis
        self.relationship_id = relationship_id
        self.consumer = consumer
        self._owners = {}
        self._states = {}

    def _key(self, kind: str, identifier: str) -> str:
        return v1.redis_key(kind, self.relationship_id, identifier)

    def ensure_group(self) -> None:
        self.redis.xgroup_create(
            v1.redis_key("dispatch", self.relationship_id), v1.REDIS_GROUP)

    def claim(self, attempt_id: str, epoch: int) -> bool:
        """Take the lease, or report that someone else holds it.

        `SET NX` on the lease key is what makes duplicate delivery harmless and
        what fences two executors off the same attempt. The stored value carries
        the consumer name and the pairing epoch, so `still_owned` can tell "my
        lease" from "someone else re-claimed it after mine expired".
        """
        owner = f"{self.consumer}:{epoch}:{uuid.uuid4()}"
        claimed = self.redis.set(self._key("lease", attempt_id), owner, nx=True,
                                 ex=v1.LEASE_SECONDS)
        if claimed:
            self._owners[attempt_id] = owner
        return claimed

    def still_owned(self, attempt_id: str, epoch: int) -> bool:
        owner = self._owners.get(attempt_id)
        return owner is not None and self.redis.get(self._key("lease", attempt_id)) == owner

    def heartbeat(self, attempt_id: str, epoch: int) -> bool:
        """Extend the lease, atomically, and only while it is still ours.

        The check and the extension are one `EVAL`. As two commands they raced:
        an executor could confirm ownership, lose the lease to a reclaim, and
        then extend the lease it no longer held — keeping alive work another
        executor had legitimately taken over.
        """
        return bool(self.redis.eval(
            EXTEND_LEASE,
            [self._key("lease", attempt_id), self._key("heartbeat", attempt_id)],
            [self._owners.get(attempt_id, ""), v1.LEASE_SECONDS, _now(),
             v1.HEARTBEAT_TTL_SECONDS]))

    def release(self, attempt_id: str, epoch: int) -> bool:
        """Drop our own lease and nothing else.

        An unconditional delete would remove the lease of whoever reclaimed the
        attempt after ours expired, letting two executors run it at once.
        """
        owner = self._owners.pop(attempt_id, "")
        self._states.pop(attempt_id, None)
        return bool(self.redis.eval(
            RELEASE_LEASE,
            [self._key("lease", attempt_id), self._key("heartbeat", attempt_id)],
            [owner]))

    def terminal_state(self, attempt_id: str) -> str | None:
        """Whether this attempt already finished, from its own event log."""
        try:
            return DispatchQueue(self.redis).terminal_state(self.relationship_id, attempt_id)
        except DispatchError as exc:
            raise RedisUnavailable(str(exc)) from exc

    def cancelled(self, attempt_id: str) -> bool:
        return self.redis.get(self._key("cancel", attempt_id)) is not None

    def revoked(self) -> bool:
        return self.redis.get(
            self._key("cancel", self.relationship_id)) is not None

    def progress(self, attempt_id):
        queue = DispatchQueue(self.redis)
        try:
            progress = queue._progress(self.relationship_id, attempt_id)
            if progress:
                return progress
            events = queue._stored_events(self.relationship_id, attempt_id)
        except DispatchError as exc:
            raise RedisUnavailable(str(exc)) from exc
        # Legacy replay evidence, if retained, can still identify a partial run.
        if events:
            states = [event.data.current for event in events if event.data.kind == "attempt.state"]
            if states:
                return {"sequence": events[-1].sequence, "state": states[-1]}
        return None

    def emit(self, event: v1.Event) -> None:
        attempt = event.attempt_id
        if event.data.kind == "attempt.state":
            self._states[attempt] = event.data.current
        current = self._states[attempt]
        published = self.redis.eval(
            PUBLISH_EVENT,
            [self._key("lease", attempt), self._key("events", attempt),
             _index(self.relationship_id, "progress", attempt),
             _index(self.relationship_id, "active"),
             _index(self.relationship_id, "envelope", attempt),
             self._key("cancel", attempt), self._key("cancel", self.relationship_id)],
            [self._owners.get(attempt, ""), v1.MAX_EVENT_ENTRIES,
             event.model_dump_json(), event.sequence, v1.RETENTION_SECONDS,
             json.dumps({"state": current, "sequence": event.sequence}),
             "1" if current in v1.TERMINAL_ATTEMPT_STATES else "0", attempt,
             "1" if event.data.kind == "attempt.state" and current in
             {"queued", "cancelled", "interrupted"} else "0"])
        if not published:
            raise RedisUnavailable("executor lost publication authority")

    def acknowledge_owned(self, attempt_id, entry_id):
        return bool(self.redis.eval(
            ACKNOWLEDGE_OWNED,
            [self._key("lease", attempt_id), v1.redis_key("dispatch", self.relationship_id),
             _index(self.relationship_id, "progress", attempt_id),
             _index(self.relationship_id, "envelope", attempt_id)],
            [self._owners.get(attempt_id, ""), v1.REDIS_GROUP, entry_id,
             v1.RETENTION_SECONDS]))

    def acknowledge(self, entry_id: str) -> None:
        self.redis.xack(v1.redis_key("dispatch", self.relationship_id),
                        v1.REDIS_GROUP, entry_id)

    def next_entries(self, *, block_ms: int, count: int = 1) -> list:
        return self.redis.xreadgroup(
            v1.redis_key("dispatch", self.relationship_id), v1.REDIS_GROUP,
            self.consumer, count=count, block_ms=block_ms)

    def recover_pending(self, *, count: int = 8) -> list:
        """Claim entries abandoned by an executor that stopped.

        Idle longer than the lease means the previous owner is not heartbeating.
        This is the "a killed executor leaves recoverable pending work" path.
        """
        return self.redis.xautoclaim(
            v1.redis_key("dispatch", self.relationship_id), v1.REDIS_GROUP,
            self.consumer, v1.LEASE_SECONDS * 1000, count=count)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
