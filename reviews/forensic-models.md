# Model lifecycle and execution evidence

[Batch 4](forensic-batch-4.md) records merged fixes and offline results for these 15 historical findings, NM01 and NM02. [PR #103](forensic-batch-4.md#pr-103-defensive-fixes) adds startup failure recovery, response release before backoff, context declaration checks and menu fixes including R60 from the worker chapter. The observations and reproductions below describe the baseline.

Scope at cc5de37. Paths without directories are in `backend/coordinator/`. UI means `frontend/app/app.js`. These 15 historical findings are in both review records. All affect standalone Windows, macOS and Ubuntu unless marked tooling or website. Confidence is high for code ordering, medium for user frequency and native effects. P1 blocks my recommendation, P2 needs a fix or explicit scoped risk acceptance, P3 can follow. This is engineering triage, independent of contractual publication gates.

| ID | Original | Reassessed | Disposition | Evidence | Current exposure | Recommended action | Verification status |
|---|---|---|---|---|---|---|---|
| R17 | P2 | P2 | CONFIRMED | admission.py:78–109 _window/candidate and context.py:45–58 input_budget leave no prompt | Small unmeasured local models | Derive bounded usable output | Synthetic zero budget |
| R34 | P2 | P2 | CONFIRMED | server.py:986–1024,1102,3995,4053 model_inventory and UI:3485,3561,3928,4141 hubResolve lose pending identity | Browse outside catalogue | Render unmatched plans | Source |
| R35 | P2 | P2 | CONFIRMED | server.py:4585–4595 resolve → hub.py:310 resolve → models.py:632–647 managed_id_for suffixes identical choice | Repeat Browse in session or after install | Reconcile full pin first | Source |
| R39 | P2 | P2 | CONFIRMED | engine.py:473–491,576–586 _start calls _record_process outside cleanup | Managed launch with I/O error | Guard immediately after spawn | Source |
| R45 | P2 | P3 | CONFIRMED | UI:3463–3525 renderModelsCard and 3953–3956 renderCategories recreate rows on poll at 6067 | Settings | Retain expanded identity and focus | Source |
| R46 | P2 | P2 | CONFIRMED | provisioning.py:319–352 remove and local_engine.py:189–207,408–425 unload test activity without reserving deletion | Overlapping self-test or inference | Per-model exclusion | Source and adjacent tests |
| R47 | P2 | P2 | CONFIRMED | server.py:582–591 refresh_hardware,4044 cached disk → capacity.py:241 categories → UI:3935–3947 categoryOption | Free space changes | Refresh volume fact | Source |
| R58 | P2 | P2 | CONFIRMED | server.py:674–695 _document_execution,795–818 fallback vs 1024–1040,1158–1184 select_model and UI:1125 | Limited Documents | Represent limited eligibility explicitly | Source |
| R63 | P2 | P1 | CONFIRMED | desktop/lifecycle.py:365–411 ensure passes parent environment unchanged vs runtime.py:46 HOST | App-started Ollama with nonlocal inherited bind setting | Set child loopback explicitly | Source inheritance only |
| R66 | P2 | P3 | CONFIRMED | scripts/measure_performance.py:67–87,107–113 measure_server reads stderr before termination | Operator benchmark only | Bounded log and cleanup first | Source |
| R71 | P2 | P2 | CONFIRMED | provisioning.py:282–295 cancel vs 519–565 _fetch follows redirect after acceptance | Managed transfer | Check before requests and interrupt reads | Synthetic second request |
| R73 | P2 | P3 | CONFIRMED | frontend/design/docs.html:212–223,588–595 and frontend/design/site.html:357–361 exported by scripts/build-site.sh:153–170 | Website source | Correct setup guidance | Source |
| R80 | P2 | P2 | CONFIRMED | provisioning.py:97–109 _pool,516–569 _fetch and hub.py:55–81 _get allocate per call and lack streamed retry | Browse and interrupted transfer | Bound retries and own pool lifetime | Source, socket leak unproven |
| R81 | P2 | P2 | CONFIRMED | provisioning.py:538–581 _fetch trusts status then _check discards prefix | Misaligned partial response | Check range before append | Synthetic prefix deleted |
| R85 | P2 | P3 | CONFIRMED | local_engine.py:138–158 FileChecks.confirm hashes outside lock,189–207 _enter permits equal leases | Concurrent cold starts | Coalesce by fingerprint | Counting fake, no timing |

## Journeys, counterchecks and binary acceptance tests

**First launch and reuse.** desktop/lifecycle.py:478–499,660–665 configures the managed engine or developer path. device.py:197–225 samples hardware, memory and data volume with unknown values on failures. capacity.py:80–131 estimates fit. Its reservation ledger at 289–325 tracks resident weights and state by job rather than aggregating devices. runtime.py:340–493 probes and merges origin-qualified inventory. Locality, digest, version and capabilities matter. A projector adds vision in local_engine.py:65, a capability claim still needs task evidence. admission.py:88–162 prefers matching measured profiles and otherwise derives local candidates with decoder requirements. No copy of external weights is needed. Validate unknown RAM and GPU data, low memory, missing engine and competing external use on each native target. No real hardware fit or offline traffic was measured.

* **R63, medium complexity.** A loopback client and successful health probe say nothing about other bind addresses. The parent controls this setting. Potential unintended listener exposure raises priority even though actual network reachability, firewall behavior and Ollama version behavior were not tested. desktop/test_lifecycle.py:107–130 covers ownership and timeout. Capture spawn environment under conflicting parent settings and require exactly the intended loopback endpoint, parent unchanged. Leave an already running external service untouched. Check child ownership, port conflicts and actual listeners per OS before shipping.
* **R17, medium.** server.py:625–656 admits a candidate. At 1827–1838 alternatives can skip a poor fit, but a pin lacks that rescue. At 1909 selection needs positive headroom. A declared 1024 also becomes 2048. test_model_runtime.py:199 tests evidence classes. Add 1024, 2048, 3072 and absent declarations, require window ≤ known maximum and either a usable newest prompt with reserved overhead or an explicit refusal before selection. Preserve measured bounds and feed the same values to preview (R49). Avoid shrinking ordinary replies universally.
* **R58, medium.** Auto may take the labelled Chat route while a pin for the identical model fails native-scope membership. test_documents.py:1269–1317 supports a measured Chat model lacking a structured profile. Test that fixture through chooser, API, reasoning control and actual execution. Require a limited label and plain-text proof, with structured-only requests still refused. Adding full Documents to every Chat row could misrepresent eligibility. Recheck after R17 changes candidate derivation.
* **R39, medium.** After a process-record failure the in-memory reference still allows orderly stop, but a crash defeats disk-based reaping (engine.py:622–639). test_engine.py:255,273,434 covers startup cancellation and recorded survivors. Inject record write and replace failures and require confirmed child exit or blocked replacement with ownership retained. Keep foreign processes untouched.
* **R85, medium.** stream_chat at local_engine.py:285–346 checks profile identity, acquires a lease, confirms components, starts the engine and checks again before delegating. Engine startup serialization comes after hashing. test_engine.py:702 covers sequential reuse. Hold the first hasher while admitting a second caller and require one hash, independent waiter cancellation, invalidation on replacement and retry after owner failure. Do not lock unrelated status reads. Duplicate hash calls do not establish doubled physical I/O.
* **R46, high.** A new lease can enter after the unload check and before record-first deletion. A late file check helps only before streaming. Busy rejection in test_provisioning.py:373 covers earlier work. Pause removal just after unload and require stream, self-test and reinstallation to wait or refuse until deletion finishes. Have the losing stream re-read the registry. Keep the exclusion marker through failed cleanup, reconcile leftovers explicitly, and avoid holding a DB lock while waiting for leases.
* **R66, small.** Slicing after EOF cannot bound a live child's read, and a full pipe can inhibit startup. No direct timeout regression identified. Use a bounded drained log, terminate and reap on deadline and retain only its tail. Simulate a never-ready child with an open pipe and require bounded completion, also checking diagnostics on early exit.

**Provisioning and restart.** Explicit Browse → pinned repository, revision and components → confirmation → plan and disk check → serialized operation → rehash staged bytes → HTTPS → pinned size and digest → fsync and replace each component → SQLite install record → staged cleanup. An interrupted process can leave verified final components without a record. Provisioner._entry at 355–385 can rehydrate a known staged ID. User cancellation and network failure must stay distinct. A connection error can leave a resumable prefix while a normal short EOF reaches integrity failure and discards it.

* **R34/R35, medium together.** test_model_runtime.py:1582,1617,1792 covers plan restoration, collision avoidance and pinning separately. Status supplies operations but renderers visit inventory and category IDs only. Re-resolving a known pin suffixes its ID, changing its manifest and directories. A restart with only partial bytes may reuse the original ID because known_ids excludes disk-only staging. Persist and enumerate valid pending plans, match exact source, full revision, roles, names, lengths and hashes under one reservation, then allocate suffixes only for distinct selections. Test two resolves, retry, restart and changed projector. Require one stable ID and progress, failure, cancel and resume for each unmatched plan. Preserve origin separation, never collapse existing installations by name.
* **R47, small.** Launch facts outlive free-space changes. The final check in provisioning.py:188–239 prevents many unsafe starts but cannot restore a hidden button. test_provisioning.py:166,264 covers pending and low space. Refresh only the disk sample on explicit refresh and after removal, test both threshold crossings and unknown space while retaining final checks. Avoid repeated hardware discovery.
* **R45, small.** test-models-card.cjs:645–650 in frontend/app checks visible alerts. Open details, focus an action, poll twice, and require focus and expansion for the same origin key only. Reconcile removed entries and update evidence rather than freezing stale facts.
* **R71/R80/R81, medium together.** Existing tests at test_provisioning.py:196–264 check a good prefix, ignored ranges, corruption, HTTPS redirects and body cancellation. The fake 206 at 94–96 omits range metadata and needs a valid positive fixture. Require no follow-up after redirect cancellation, no append on missing or wrong start/end/total, preservation of valid prefix, safe full restart on 200 and exact final hash. Bound redirects, read interruption, retry duration and bytes. Close unfinished responses before pooling, release complete ones and clear only owned pools on shutdown. Inject one stream failure and require resumed bytes from the flushed offset, then exhaustion and cancellation without retries. Pool churn is established, permanent leaks and latency impact are unmeasured. Transparent retry is a proposed reliability improvement. Reusing unread responses or retrying after cancellation would regress behavior.
* **R73, small.** Export replaces download content and links without revising manual claims about Ollama, mandatory measurement and unavailable Auto. No live publication or dedicated assertion checked. Generate a synthetic current export, require accurate reuse, managed setup and automatic choice wording while retaining historical qualifications and device caveats.

## Independent findings

**NM01 — Cancelled operation has a committed install. P2, CONFIRMED, high confidence.** All standalone targets, managed downloads and imports. In provisioning.py:282–295 cancel accepts while running. _record at 468–482 commits and clears staging before _start.run at 405–416 derives the final state from the event. _download:484–499 and _import:604–617 share the gap. A rare late cancellation produces durable installation but UI:4622 reports cancellation. Validated bytes remain intact. A mid-body check in test_provisioning.py:244 cannot cover this transition. Reproduced below. Medium complexity, couple with R71 before recommending release. Serialize cancellation against a short transition into committing. Before that transition, accepted cancellation must prevent publication. Afterwards return too late and surface actual commit success or failure. Test barriers on both sides including DB failure and restart. Avoid holding the queue lock through I/O or deleting a prior install.

**NM02 — Enqueue during worker exit strands work. P2, CONFIRMED, high confidence.** All standalone targets, managed queue. provisioning.py:387–401 _begin uses thread.is_alive as ownership. _start.run:424–431 checks the queue under lock then releases it before thread exit. A new choice after the empty check but before exit queues behind a worker that will never inspect it. active:297–301 still reports work. wait:303–316 can repeatedly join the dead thread. Narrow timing, one workspace, recoverable by cancellation and retry. test_provisioning.py:141 holds the first transfer earlier. Reproduced below. Medium complexity, address with NM01 before release. Relinquish queue ownership atomically with the empty check or use one draining loop. Keep completion joining separate from accepting work. Pause after handoff and require the second transfer to finish exactly once without a third submission, including after failure and cancellation. Preserve FIFO and shutdown semantics.

## Verification ledger

Windows PowerShell, Python 3.13.2 from repository root, bytecode disabled. Tests used temporary synthetic SQLite, bytes and fake transports. No external service or actual model used.

`python -B -m unittest backend.coordinator.test_provisioning.TestQueue backend.coordinator.test_provisioning.TestDownload backend.coordinator.test_provisioning.TestRemove` — unittest reported OK, 19 passed, zero failures or skips. An unrelated subsequent PowerShell source display in the same shell returned a parameter conversion error. These passing tests establish ordinary fixture paths only.

Probe 1 observed accepted cancellation, terminal cancelled with install present, accepted redirect cancellation followed by two requests, integrity_mismatch with prefix absent, and input budget zero. Probe 2 observed queued second model active with dead thread and two verified results with two hasher calls. Both probes completed successfully as observations, zero regression assertions counted. The deliberate two-hasher barrier is a witness only. Replace it with a controlled release for a post-fix test.

```powershell
@'
from backend.coordinator.test_provisioning import Base, Pool, ENTRY, FILES, WEIGHTS, Response, db
from backend.coordinator import admission, context, models
b=Base()
b.setUp()
try:
    p=b.provisioner()
    record=p._record
    def at_commit(entry, source):
        record(entry, source)
        print("accepted",p.cancel(entry.id))
    p._record=at_commit
    print("terminal",b.finish(p,lambda:p.start_download(ENTRY.id))["state"],"installed",bool(db.get_model_install(b.conn,ENTRY.id)))
    p.remove(ENTRY.id)
    pool=Pool(redirects={FILES[0].url:FILES[1].url})
    p=b.provisioner(pool)
    get=pool.request
    def redirect(*args,**kw):
        r=get(*args,**kw)
        if r.status==302: print("redirect cancel",p.cancel(ENTRY.id))
        return r
    pool.request=redirect
    print("terminal",b.finish(p,lambda:p.start_download(ENTRY.id))["state"],"requests",len(pool.requests))
    p=b.provisioner()
    staged=p._staged(ENTRY,FILES[0])
    staged.write_bytes(WEIGHTS[:10])
    p._pool.request=lambda *a,**k: Response(206,WEIGHTS[:-10],{"Content-Range":f"bytes 0-{len(WEIGHTS)-11}/{len(WEIGHTS)}"})
    print("range",b.finish(p,lambda:p.start_download(ENTRY.id))["error_code"],"prefix exists",staged.exists())
    obs=dict(locality="local",digest="a"*64,model_id="small",origin="ollama",context_length=2048)
    c=admission.candidate(obs,models.CHAT)
    print("budget",context.input_budget(c.qualified_context_tokens,c.default_output_tokens))
finally:
    b.doCleanups()
'@ | python -B -

@'
from backend.coordinator.test_provisioning import TestQueue, ENTRY, SECOND, WEIGHTS, FILES, threading, patch
from backend.coordinator.local_engine import FileChecks, InstalledModel, ModelComponent
b=TestQueue()
b.setUp()
release=threading.Event()
try:
    p=b.provisioner()
    finished=threading.Event()
    run=threading.Thread.run
    def hold_exit(t):
        run(t)
        finished.set()
        release.wait(5)
    with patch.object(threading.Thread,"run",hold_exit):
        p.start_download(ENTRY.id)
        assert finished.wait(5)
        print("enqueue", p.start_download(SECOND.id)["state"])
        release.set()
        p._thread.join(5)
        print("active", p.active(), "alive", p._thread.is_alive())
        p.cancel(SECOND.id)
    path=b.installed("weights.gguf")
    record=InstalledModel("test","a"*64,path,components=(ModelComponent("weights",path,len(WEIGHTS),FILES[0].sha256),))
    barrier=threading.Barrier(2,timeout=5)
    calls=[]
    def count(path,cancel):
        calls.append(1)
        barrier.wait()
        return FILES[0].sha256
    checks=FileChecks(count)
    ts=[threading.Thread(target=lambda: print(checks.confirm(record)[0])) for _ in range(2)]
    for t in ts: t.start()
    for t in ts: t.join(6)
    print("hash calls",len(calls))
finally:
    release.set()
    b.doCleanups()
'@ | python -B -
```

Coverage was targeted to cited functions and adjacent tests. runtime.py, runtime_llamacpp.py, device.py, capacity.py, router.py, frontend and native lifecycle paths were partially inspected. Full stream parsing, model metadata variants, benchmark suite, actual memory estimates, runtime builds, non-default proxy behavior, native webviews, full suites and platform qualification remain open. No transport throughput, device acceptance or publication claim follows.

