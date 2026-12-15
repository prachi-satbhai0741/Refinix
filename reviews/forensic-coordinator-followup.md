# Coordinator follow-up at cc5de37

See the [completed rerun](forensic-coordinator-results.md) for the final results by module and the exact runner used after the initial partial sessions below.

This chapter covers backend/coordinator/ except the release, archive, update, install-method and credential modules and related tests including Windows durability, assigned to [release follow-up](forensic-release-followup.md). All paths below are relative to that directory. The AST inventory included every remaining Python file, including test modules. The functional checks below supplement the [core](forensic-core.md), [models](forensic-models.md), [worker](forensic-workers.md), [architecture](forensic-architecture.md) and [integration](forensic-integration.md) traces. Coverage means module-level responsibility and bounded path checks. No line or branch coverage percentage is inferred.

## Source reconciliation

| Modules | Path traced and qualification limit |
|---|---|
| __init__.py, __main__.py, README.md, paths.py, ownership.py | Package docstring only. Explicit --state wins in __main__:9–28. Otherwise paths.select_root:397–464 chooses portable override then occupied legacy or native, and dual occupancy halts startup. ownership.canonical_database:45 precedes WorkspaceLock:74. README.md:10–23 names a developer checkout, presents the legacy location as universal and assumes one installed model. This extends the R73 documentation correction to coordinator onboarding. Show repository-relative invocation, platform/legacy selection and conflict recovery. Keep headless runtime requirements separate from the desktop's managed choice. Low effort, P3, no standalone blocker. Verify with a clean platform root and two synthetic occupied roots. |
| build_info.py, device.py, identity.py | Frozen resource precedence and first dictionary in embedded_identity:35 feed describe:48. Missing identity falls back to development defaults. Treat status as display only. device.hardware:189 and qualified_target_profile:228 separate observation from eligibility. identity.inventory_line:89, system_message:119 and linked_models:144 connect observed runtime names to model descriptions. |
| server.py, db.py, recovery.py | Coordinator:269 opens canonical DB, resumes writes and constructs services before use. build_server:4771 and shutdown_server:4795 surround Handler:4130. db.admit:140 precedes connect:704 and serialized operations. recovery.at_startup:347 handles interrupted state. Check R77 against real transaction boundaries. |
| capacity.py, admission.py, router.py, readiness.py, models.py | pool:92, fit:121 and Ledger:285 govern reservations. admission.candidate:88 and profiles_for:149 separate candidates from measurements. router.classify:154 and choose:310 select task fit. readiness.assess:47 reports unavailable states including uncertain locality. models.entry_from_record:650 and SelfTest:435 cover recorded identity and observed results. No live fit claim. |
| runtime.py, runtime_llamacpp.py, engine.py, local_engine.py | runtime._request:283 and stream parsing:864–915, runtime_llamacpp.stream_chat:136, engine.select:200 and ManagedEngine:374, local_engine.FileChecks:95 and LocalEngine:160 separate transport, ownership and file confirmation. Test transport proves no quality or sustained memory target. |
| check_runtime_context.py, fake_llama_server.py, fake_ollama.py | check_runtime_context.main:16 calls a real runtime before constructing temporary state. Reviewed retained-fact and two overflow cases only. The fake process main:28 simulates health, ownership, build mismatch, failure and stall. fake_ollama.answer:27 supplies version, tags and capabilities for pre-send checks. Test responses cannot certify an installed runtime. |
| provisioning.py, hub.py | hub.search:91, repository:231 and resolve:247 supply upstream metadata to the Provisioner:136 lifecycle. tls_context:86 defines transport defaults. Fake transport, import and queue states only. No catalog lookup or download. |
| context.py, documents.py, retrieval.py, docflow.py | select:74, verified_bytes:690, extract:733, search:209, resolve:280 and prepare_sources:126 establish budget, identity and citation scope. See R18–20 for loss between them. |
| docgen.py, pdfgen.py, pdfrender.py, ocr.py, xlsx.py | DOCX write:170 and validate:233, PDF write:213 and validate:317, render_pages:558 and text_pages:610, OCR profile:185 and page parsing:408, workbook read:239 and as_text:379 have separate failure boundaries. Windows PDFium does not qualify native Mac generation. |
| policy.py, repo.py, winfs.py, codeflow.py, code_service.py | decide:142 and canonical_root:209 gate reads, listing and replacement. winfs.pinned:511 remains subject to R48. parse_proposal:147, action_digest:240 and build_package:304 precede CodeService:115 decisions, write recovery and Undo. |
| sandbox_probe.py, sandbox_local.py, sandbox_launcher.py | probe:76 deliberately reports storage unavailable. LocalSandbox.status:177–208 replaces that placeholder with an actual method and checks stale runs and tools. The placeholder does not remove R07/08 exposure. Launcher check_limits:200 and run_tests:238 require native Linux validation. |
| pairing.py, dispatch.py, proof.py, observer.py | Pin creation and verification at :89–108, credential abstraction :140–168, choose_route:121, build_envelope:204, consume:505, observer.Window:98 and proof.job_card:249 connect trust, attempt and display. No paired device, OS store or remote execution evidence. |

## Offline run

Exact PowerShell from repository root follows. The first pass used the same runner without the engine port exception and without the module lower bound. Its first twelve modules completed. I interrupted it when the fixture guard would have rejected the fake engine in a separate process. The command below restarts at test_engine with the port range from test_engine.py:86,240,267. Only completed module summaries count. The Python audit hook limits ordinary Python socket calls in the parent. It is not a host network policy or a guarantee about subprocesses. The fake engine uses synthetic bytes and Python, with no model inference. The real-model check_runtime_context entry point was never invoked.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
@'
import re,pathlib,unittest,io,sys,socket,collections,tempfile,os
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
 os.environ['REFINIX_HOME']=folder
 bound=set()
 def guard(event,args):
  if event=='socket.bind':
   if args[1][0] not in ('127.0.0.1','::1','localhost'): raise PermissionError('nonloopback bind')
   bound.add(args[0])
  elif event=='socket.connect':
   if p.stem=='test_engine' and args[1][0]=='127.0.0.1' and 39440<=args[1][1]<39500:return
   for sock in tuple(bound):
    try:
     if sock.getsockname()[:2]==args[1][:2]:return
    except OSError:bound.discard(sock)
   raise PermissionError('outside test fixture')
  elif event=='socket.getaddrinfo' and args[0] not in ('127.0.0.1','::1','localhost',None): raise PermissionError('external name')
 sys.addaudithook(guard)
 for p in sorted(pathlib.Path('backend/coordinator').glob('test_*.py')):
  if re.match('test_(app_archive|release|credentials|update|windows_durability)',p.name):continue
  if p.stem<'test_engine':continue
  suite=unittest.defaultTestLoader.loadTestsFromName('backend.coordinator.'+p.stem)
  out=io.StringIO()
  r=unittest.TextTestRunner(stream=out).run(suite)
  bad=r.failures+r.errors
  print('RUN',p.stem,r.testsRun,len(r.failures),len(r.errors),len(r.skipped),dict(collections.Counter(msg[:45] for t,msg in r.skipped)),flush=True)
  for t,err in bad:print('ERR',t.id().split('.')[-1][:50],err.splitlines()[-1][:100],flush=True)
'@ | python -B -u -
```

## Link-fixture repeat

The sandbox denied Windows hard-link creation. I repeated these isolated tests with execution approval outside the sandbox using temporary test files. No OS setting changed.

```powershell
python -B -m unittest -v backend.coordinator.test_code_access.TestReadContainment.test_a_hard_linked_file_is_refused backend.coordinator.test_repo_windows.TestReading.test_a_hard_linked_file_is_refused_on_this_backend_too backend.coordinator.test_ownership_admission.TestAliases backend.coordinator.test_provisioning.TestImport.test_a_link_is_refused backend.coordinator.test_engine.TestModelBytes.test_a_link_in_place_of_the_file_is_refused
```

Nine tests ran, four passed and five errored in fixture setup. The three hard-link checks and historical lock check passed. The three symbolic-link alias checks in test_ownership_admission.py:333–365 plus test_engine.py:781–789 and test_provisioning.py:348–355 failed to create fixtures with WinError 1314. The presence of os.symlink does not establish the caller has Windows privilege. No application refusal or acceptance of these links can be inferred. These repeats are separate from the main totals.

**Additional R16 evidence.** Require a platform lane capable of constructing real links. For ordinary Windows runs use an isolated capability probe with an explicit reason when unavailable, following test_code_access.py. Keep the privileged lane mandatory before making containment claims. Test ordinary hard links, symbolic links, junctions and Unicode path handling separately. Do not grant the application new privileges or discard failing cases. Low implementation effort, paired with R48 native requalification.
