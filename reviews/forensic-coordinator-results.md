# Coordinator offline results · 33 modules

This is the completed rerun of the [coordinator follow-up](forensic-coordinator-followup.md). Earlier partial runs are excluded. I used three independent PowerShell sessions with temporary directories under reviews to keep path lengths short. The parent socket guard was active. The engine suite uses its own fake subprocess. See the linked chapter for scope and the isolated hard-link repeat.

**1,507 methods with 1,453 passes, zero assertion failures, 24 method errors and 30 skips.** Three hard-link cases and one junction case use their successful isolated results. No diagnostic substitutions count toward those totals. The temporary link checks did not exercise packaged installs or resolve R48.

| Module under backend/coordinator | Ran | Passed | Errors | Skips |
|---|---:|---:|---:|---:|
| test_approval_note.py | 96 | 96 | 0 | 0 |
| test_approvals.py | 20 | 20 | 0 | 0 |
| test_c10.py | 19 | 19 | 0 | 0 |
| test_code_access.py | 99 | 92 | 0 | 7 |
| test_context.py | 15 | 15 | 0 | 0 |
| test_conversations.py | 28 | 28 | 0 | 0 |
| test_coordinator.py | 31 | 31 | 0 | 0 |
| test_desktop_surface.py | 40 | 40 | 0 | 0 |
| test_dispatch.py | 74 | 74 | 0 | 0 |
| test_document_generation.py | 55 | 54 | 0 | 1 |
| test_document_intent.py | 26 | 26 | 0 | 0 |
| test_documents.py | 127 | 124 | 0 | 3 |
| test_engine.py | 76 | 75 | 1 | 0 |
| test_execution4a.py | 55 | 48 | 0 | 7 |
| test_execution4b.py | 32 | 32 | 0 | 0 |
| test_execution4c.py | 55 | 53 | 0 | 2 |
| test_identity.py | 33 | 33 | 0 | 0 |
| test_model_runtime.py | 134 | 133 | 1 | 0 |
| test_models.py | 80 | 80 | 0 | 0 |
| test_observer.py | 13 | 13 | 0 | 0 |
| test_ocr.py | 77 | 73 | 0 | 4 |
| test_ownership_admission.py | 33 | 30 | 3 | 0 |
| test_paths.py | 52 | 51 | 0 | 1 |
| test_pdfrender.py | 52 | 51 | 0 | 1 |
| test_provisioning.py | 24 | 23 | 1 | 0 |
| test_readiness.py | 18 | 18 | 0 | 0 |
| test_reasoning.py | 23 | 23 | 0 | 0 |
| test_recovery.py | 17 | 17 | 0 | 0 |
| test_reliability.py | 10 | 10 | 0 | 0 |
| test_remote_code.py | 22 | 22 | 0 | 0 |
| test_repo_windows.py | 42 | 38 | 0 | 4 |
| test_sandbox_local.py | 24 | 6 | 18 | 0 |
| test_sandbox_probe.py | 5 | 5 | 0 | 0 |

- Five WinError 1314 errors were symbolic-link setup in engine, ownership and provisioning. Four WinError 5 cases in the unadjusted runs were the hard links and junction described above. The standalone junction retry returned OK and exercised temporary paths only.
- test_sandbox_local.py had 27 error records across 18 methods. Its Linux simulations need os.getuid/getgid, and the launcher imports resource. Substituting only UID and GID for TestRunner got past the missing API but still encountered POSIX mount-path assumptions. Do not equate that with actual Ubuntu enforcement. R07 and R08 remain open.
- The skips cover ACL, FIFO, dir_fd and symlink support, PDF generation and Quartz, POSIX file modes and four unqualified OCR cases. The top-level test_ocr_profile is a helper. Inherited cases account for the extra TestExecution4B selections relative to direct definitions. Runtime unittest counts take precedence over source counts.
- Additional NC05 exposure at server.py:2949–2952. A cancellation after creation calls db.delete_artifact. At db.py:2754–2758 the file is unlinked before the database transaction removes the rows. Exercise failed commit during cancellation under the same recovery contract. Source only. proof.py:269–314 aggregates by attempt and projects only one decision per attempt. Without evidence that a second same-attempt approval is reachable, keep this as a limitation.
- scripts/measure_performance.py:116–155 on this host measured a warm three-page C07 scan of 43,770 bytes at 419.5 ms render and 8.0 ms extraction with 39.7 MiB peak Python-traced allocation. The scan correctly refused text-only extraction without OCR. One local sample under load, no native memory bound, inference quality or performance threshold inferred.

## NT04 · P3 CONFIRMED · Proposal fixture hashes a different newline sequence

New, high confidence. Windows Python 3.13.2. backend/coordinator/test_model_runtime.py:770–802 TestFallbackBeforeTheAttempt writes a.py through text mode using native newline translation and later constructs the model reply from an LF-only byte digest. The real version check refuses that reply. The test errors before it can confirm model fallback. The identical test passed with only the a.py fixture write forced to preserve LF. Independent of existing checkout endings, NT02 and the ZIP fixture. No application defect inferred. Small batch 0 repair with R16. Write explicit bytes and derive the expected hash from those same bytes. Add both LF and CRLF cases on Windows and POSIX and require a real stale digest to remain rejected. Preserve production byte comparisons. Blocks portable regression evidence, no separate runtime release block.

## Commands

Substitute LOW and HIGH with quoted strings for the three half-open intervals ('', 'test_engine'), ('test_engine', 'test_models') and ('test_models', 'z'). This runner prints records even when tests fail. The following blocks also include the separate diagnostic commands. The archive repeat belongs to the release accounting.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
@'
import re,pathlib,unittest,io,sys,socket,collections,tempfile,os
with tempfile.TemporaryDirectory(dir=str(pathlib.Path('reviews').absolute()),ignore_cleanup_errors=True) as folder:
 os.environ['REFINIX_HOME']=folder
 tempfile.tempdir=folder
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
  if not LOW<=p.stem<HIGH:continue
  suite=unittest.defaultTestLoader.loadTestsFromName('backend.coordinator.'+p.stem)
  out=io.StringIO()
  r=unittest.TextTestRunner(stream=out).run(suite)
  bad=r.failures+r.errors
  print('RUN',p.stem,r.testsRun,len(r.failures),len(r.errors),len(r.skipped),dict(collections.Counter(msg[:90] for t,msg in r.skipped)),flush=True)
  for t,err in bad:print('ERR',t.id().split('.')[-1][:50],err.splitlines()[-1][:125],flush=True)
'@ | python -B -u -
```

```powershell
python -B -m unittest -v backend.coordinator.test_repo_windows.TestLiveWindowsDevice.test_real_junctions_are_refused_as_roots_and_components
@'
import unittest,io
from backend.coordinator import test_sandbox_local as t
r=unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromModule(t))
print(r.testsRun,len(r.errors),len({getattr(x,'test_case',x).id() for x,m in r.errors}),len(r.failures),len(r.skipped))
'@ | python -B -
@'
import unittest,os
from unittest.mock import patch
from backend.coordinator import test_sandbox_local as t
with patch.object(os,'getuid',create=True,return_value=1000),patch.object(os,'getgid',create=True,return_value=1000):
 unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(t.TestRunner))
'@ | python -B -
python -B -m unittest backend.coordinator.test_app_archive.TestInspect
@'
from pathlib import Path
import unittest,inspect
from backend.coordinator import test_model_runtime as tests
from unittest.mock import patch
name='test_a_proposal_the_first_budget_cannot_hold_goes_to_the_next_model'
cls=next(c for c in vars(tests).values() if inspect.isclass(c) and hasattr(c,name))
write=Path.write_text
def exact(self,data,*args,**kwargs):
 if self.name=='a.py' and data=='x = 1\n':kwargs['newline']=''
 return write(self,data,*args,**kwargs)
with patch.object(Path,'write_text',exact):
 unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([cls(name)]))
'@ | python -B -
$env:PYTHONUTF8='1';python -B -c "from scripts.measure_performance import measure_documents; print(measure_documents())"
```
