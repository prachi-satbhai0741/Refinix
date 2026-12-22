# Offline verification ledger

## Batch 6 · Release decision

The [clean LF ledger](forensic-batch-6.md#clean-lf-verification) covers 2,504 Python and 266 Node outcomes over PR #104. **2,770 run, 2,695 passed, 75 skipped and zero failures or errors.** Another 112 methods were excluded. Script checks were repeated after a diagnostics-only test change and counted once. The first run passed the previously timing-sensitive sandbox cancellation test and all 32 guard and wrapper simulations. The [patch identity](forensic-batch-6.md#patch-identity) includes both new test files. Windows, macOS and Ubuntu release decisions remain on hold.

## Batch 5 · PR #104

The [cleanup run](forensic-batch-5.md#pr-104-follow-up) had 2,749 outcomes after retries, including 2,673 passes, 75 skips and one sandbox timing failure. The same failure reproduced on the pre-merge baseline.

## Batch 5 · Sandbox and optional worker

The [LF ledger, hashes and retry evidence](forensic-batch-5.md#clean-lf-verification) cover 2,482 Python and 266 Node outcomes. The integrated suite results include 2,672 passes, 75 skips and one 30-second guard timeout. That case passed in 18.339 seconds on its own. **2,748 run, 2,673 passed, 75 skipped, zero remaining failures or errors.** The 112 exclusions, deployment gates and native sandbox checks remain separate.

## Batch 4 · PR #103

The [defensive patch and LF evidence](forensic-batch-4.md#pr-103-clean-lf-verification) cover 2,442 Python and 266 Node outcomes. The parallel run recorded 2,632 passes, 75 skips and one guard timeout. The isolated retry passed in 17.426 seconds under the unchanged 30-second limit. Counting each test once gives **2,708 run, 2,633 passed, 75 skipped and zero remaining failures or errors**. The 112 excluded methods remain separate.

The seven-file diff from `04e1387` to `bbe5721` has SHA-256 `98e9112f5355f4643a4000e805364c28a8ea3827ef6d4e065e1270488bb26183`. The merge at `f5f6252` preserved the tested tree.

## Original Batch 4 · 19 December 2026

[Clean LF verification](forensic-batch-4.md#clean-lf-verification) covered 2,438 Python and 265 Node outcomes. After reruns, 2,628 passed and 75 skipped with no remaining failures or errors. The report records the source digest, 112 excluded methods and native acceptance checks.

## Batch 3 · 18 December 2026

[Clean LF verification](forensic-batch-3.md#clean-lf-verification) covers 2,404 Python and 261 Node outcomes on Windows. Reconciled totals were 2,590 passes, 75 skips and zero remaining failures or errors. The report includes patch identity, retries, 111 excluded methods and outstanding native evidence.

## PR 99 review

17 December 2026 · Windows · Python 3.13.2 · Node 22.17.1 · local branch `yug`

Combined clean LF verification covered 2,371 Python and 259 Node tests. After isolated retries, 2,555 passed, 75 skipped and zero failures or errors remained. The [Batch 1](forensic-batch-1.md) and [Batch 2](forensic-batch-2.md) reviews list the changed lines and 13 added regression methods.

A fresh detached local clone at `c53f4ac47f397cbb342e06324f8b82a284166134` used core.autocrlf=false and core.eol=lf. Initial status was clean. All 414 tracked files matched their Git blobs and all 372 LF files had LF working bytes. Applied the unstaged binary diff for backend and scripts with git apply. The 17-file patch matched the original before and after testing. SHA-256 was `3390b7f2f76a344fcee7951786aeceb44a4d8d300770cd20bf0e9c385338abcc`. Audit text is outside the tested patch.

| Offline selection | Run | Pass | Skip |
|---|---:|---:|---:|
| Coordinator, 33 modules | 1,562 | 1,523 | 39 |
| Desktop, updates, archive, release and credentials | 309 | 295 | 14 |
| Worker, contracts and deployment simulations | 378 | 358 | 20 |
| Six script modules | 75 | 73 | 2 |
| C07 fixtures | 33 | 33 | 0 |
| Site, launcher and APT simulations | 14 | 14 | 0 |
| Node | 259 | 259 | 0 |
| **Total** | **2,630** | **2,555** | **75** |

Used the [offline selections](forensic-batch-0.md#commands-and-diagnostic-boundaries), [Git Bash simulations](forensic-worker-followup.md#posix-shell-test-adaptation) and [site and launcher adapters](forensic-transcript.md). The coordinator harness initially included an extra PowerShell terminator. Correcting the range allowed all three groups to run. The first full run had failures and errors. Each rerun replaces the same method once.

- Four Windows hard-link and junction errors passed outside the sandbox. The ten-method selection had five passes and five privilege skips. The 34-method byte run passed the skipped desktop Git check and all 33 C07 cases.
- Silent cancellation took 4.093 seconds against a four-second assertion. Both subcases passed together in isolation in 3.794 seconds. Timing variability remains.
- Eleven worker package errors involved long sandbox temporary paths. Repeating all 217 worker tests with normal Windows temporary storage yielded 199 passes and 18 skips.
- Four of 32 fake-command guard simulations timed out at 30 seconds. The four cluster cases passed in isolation in 42.007 seconds total with unchanged limits. No live infrastructure was used.
- Contract export, three read-only workflow permission checks and diff whitespace checks passed. Additional probes confirmed database-first lock acquisition during disconnect and ordered two-document PDFium rendering. These probes are outside the method totals.
- [108 methods remain excluded](forensic-continuation.md#reconciliation-to-source). Two create commits and 106 need absent TUF tooling or Debian facilities. No installations, migrations, live model calls, remote checks or host changes. Native non-admin Windows ACLs, webview input and zoom, macOS PDF generation and export, POSIX timers and device qualification remain open. No release acceptance.

[Batch 2 LF verification](forensic-batch-2.md#clean-lf-verification) covers 2,358 Python and 259 Node outcomes. The reconciled total is 2,542 passes and 75 skips. See the report for Windows link restrictions, timing failures, unchanged-limit retries and the separate 108 exclusions.

[Batch 1 LF rerun](forensic-batch-1.md#clean-lf-verification-of-the-uncommitted-fixes) verified identical source and test patches in the workspace and disposable clone before and after execution. The reconciled 2,337 Python and 249 Node outcomes include 2,511 passes and 75 skips. The report separates restricted Windows fixture retries, worker staging errors and the 108 prior exclusions. The checkout and C07 checks passed with the fixes present.

[Batch 0 clean LF verification](forensic-batch-0.md#clean-lf-verification) at ff9408f covered 34 distinct methods. All passed again in a separate disposable clone. The repeat checked all nine raw fixture digests and both pre-run and post-run Git status. Both original failures reproduced in the existing workspace. SHA-256 snapshots of the 267 tracked backend, desktop, frontend and fixture files there matched before and after the repeat verification.

The [original Batch 1 verification report](forensic-batch-1.md#original-workspace-offline-run) gives the mixed-line-ending workspace totals, retries and exclusions. The ledger below is historical.

Windows workspace on yug at cc5de37dd76f8fb9bf68a6365982a3f200174ad0. PowerShell, Python 3.13.2, Node v22.17.1. Commands run from checkout root. No device acceptance or package qualification. See [integration](forensic-integration.md), [persistence](forensic-persistence.md), [additional experiments](forensic-findings.md) and subsystem reports for separate runs.

| Command | Passed | Failed | Skipped | Scope |
|---|---:|---:|---:|---|
| `node --test "frontend/app/*.cjs" \| Select-Object -Last 12` |248|0|0|Eight Node suites with VM/DOM stand-ins. No native picker, live SSE, browser layout or coordinator. |
| `python -B -m unittest backend.coordinator.test_conversations backend.coordinator.test_context` |43|0|0|Temporary SQLite, draft isolation, search, export, history budgeting. No HTTP or model. |
| `python -B -m unittest backend.coordinator.test_approval_note.CitationGrounding backend.coordinator.test_documents.TestPromptSafety backend.coordinator.test_documents.TestCitationResolution backend.coordinator.test_documents.TestApprovalNoteParsing backend.coordinator.test_documents.TestReadAnswerParsing` |38|0|0|Synthetic citation, prompt and parsing boundaries. No model, native renderer, factual verification or full generation. |

## Fault injection and negative controls

These are observations, not additional passing regressions. Commands below include stdin verbatim. No live inference or existing database. The first experiment placed a barrier inside the serialized region. It failed at the barrier and temp cleanup hit WinError 32 on the still-open synthetic SQLite file. A temporary fixture may remain in sandbox temp. No second concurrent admission demonstrated. server.py:1504 and db.py:41–45 serialize submit. Read the second experiment for corrected coverage.

```powershell
@'
from backend.coordinator import db, docflow, server
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
with TemporaryDirectory() as t:
    c=db.connect(Path(t)/'test.sqlite')
    w=db.new_id()
    chat=db.create_chat(c,w,'École')
    print('R72',len(db.search(c,'école')))
    for i in range(21):
        a=db.request_approval(c,workspace_id=w,repo_id='repo',proposal_id=None,action='read',target='a',action_sha256=str(i),payload={},ttl_seconds=-10 if i<20 else 600)
    print('R02',a['decision'],len(db.pending_approvals(c,w)))
    gate=Barrier(2)
    class Subject(server.Coordinator):
        def __init__(self):
            self.conn,self.workspace_id=c,w
        def _precheck(self,*args):
            gate.wait(5)
        def request_task(self,*args,**kwargs): return None
        def _emit(self,*args): pass
        def _run_held(self,*args): pass
    s=Subject()
    with ThreadPoolExecutor(2) as pool:
        print('NC01',len(set(pool.map(lambda x:s.submit(chat,x),['one','two']))),len(s.jobs(chat)))
    c.close()
print('R23',repr(docflow.conversion_blocks('    indented')[0].text))
print('R70',docflow.reference_applicability_judgement('No compliance conclusion can be drawn.'))
print('R21','latest' in docflow.general_document_messages('write',[],[dict(role='user',text=x) for x in ['x'*500,'latest']],budget=150)[-1]['content'])
try:
    docflow.artifact_answer(dict(title='T',summary=dict(text='X',citations=[]),findings=[],recommendations=[],unresolved=[]),dict(filename='a.pdf',byte_size=1,validation=dict(pages=1)),SimpleNamespace(skipped=[]),[])
except KeyError as e: print('R20',e)
'@ | python -X utf8 -B -
```

Exit 1 after R72 0 and R02 pending 0. The following rerun replaces the concurrency hypothesis with launch failure.

```powershell
@'
from backend.coordinator import db, docflow, server
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
with TemporaryDirectory() as t:
    c=db.connect(Path(t)/'test.sqlite')
    w=db.new_id()
    chat=db.create_chat(c,w,'École')
    print('R72',len(db.search(c,'école')))
    for i in range(21):
        a=db.request_approval(c,workspace_id=w,repo_id='repo',proposal_id=None,action='read',target='a',action_sha256=str(i),payload={},ttl_seconds=-10 if i<20 else 600)
    print('R02',a['decision'],len(db.pending_approvals(c,w)))
    gate=Barrier(2)
    class Subject(server.Coordinator):
        def __init__(self):
            self.conn,self.workspace_id=c,w
        def _precheck(self,*args):
            pass
        def request_task(self,*args,**kwargs): return None
        def _emit(self,*args): pass
        def _run_held(self,*args): pass
    s=Subject()
    try:
        with patch('threading.Thread.start',side_effect=RuntimeError('no thread')):
            s.submit(chat,'one')
    except RuntimeError:
        print('NC01',s.jobs(chat)[0]['state'])
    try: s.submit(chat,'two')
    except server.RequestError as e: print('retry',e)
    print('repair',len(db.reconcile_on_start(c,db.new_id())),s.jobs(chat)[0]['state'])
    c.close()
print('R23',repr(docflow.conversion_blocks('    indented')[0].text))
print('R70',docflow.reference_applicability_judgement('No compliance conclusion can be drawn.'))
print('R21','latest' in docflow.general_document_messages('write',[],[dict(role='user',text=x) for x in ['x'*500,'latest']],budget=150)[-1]['content'])
try:
    docflow.artifact_answer(dict(title='T',summary=dict(text='X',citations=[]),findings=[],recommendation=dict(citations=[]),unresolved=[]),dict(filename='a.pdf',byte_size=1,validation=dict(pages=1)),SimpleNamespace(skipped=[]),[])
except KeyError as e: print('R20',e)
source=dict(source_id='s',filename='omitted.txt',pages=[dict(number=1,text='uniqueXYZ')])
print('NC02','uniqueXYZ' in docflow.general_document_messages('write',[source],budget=1)[-1]['content'],docflow.written_answer('test',dict(filename='test.pdf',byte_size=1,validation=dict(pages=1)),[source]))
'@ | python -X utf8 -B -
```

Exit 0. R72 returned 0 matches. R02 returned pending with 0 visible. NC01 left created, retry refused, one startup repair to failed. R23 returned 'indented' without spaces. R70 returned True. R21 latest was absent. R20 raised KeyError 'paragraphs' with a synthetic pages-only record. NC02 marker absent but answer said “Written using: omitted.txt.” The source builder and presenter were called separately. No rendered file or actual disk fault was needed.

```powershell
@'
from backend.coordinator import code_service as cs,db
from unittest.mock import patch,Mock
s=Mock(workspace_id='w')
s._check_proposal_conversation.return_value='c'
s._local_apply_mode.return_value='unsandboxed'
s._gate.side_effect=cs.ApprovalNeeded({})
proposal=dict(repo_id='r',state='proposed',execution_target='this_device',edits=[dict(path='sample')],digest='d',summary='change')
with patch.object(db,'get_proposal',return_value=proposal), patch.object(db,'proposal_edit_contents',return_value=[]), patch.object(db,'latest_validation',return_value=None), patch.object(db,'record_audit') as log:
    try: cs.CodeService._apply(s,'r','p')
    except cs.ApprovalNeeded: print(log.call_args.kwargs['action'],log.call_args.kwargs['outcome'],s._run_operation.called)
'@ | python -X utf8 -B -
```

Exit 0. NC03 recorded code.apply_mode applied with operation not called. This isolates ordering with a simulated approval gate. No repository writes or end-to-end policy test.

## Promotion requirements

Source only means branch inspection. Reproduction means an observed unwanted outcome under the conditions given. Passing unrelated regressions does not promote a finding to fixed. Turn each row's proposed oracle into a failing regression, rerun against a reviewed change, then exercise the same transition through the integrated app. For native behavior record OS, architecture, runtime, package and hash, fixture, action sequence, terminal state, on-disk state and recovery after restart. Bind qualification and acceptance separately to those bytes. All tests outside these commands and subsystem logs remain unexecuted in this audit. No CI, remote host, model, installer or release execution is inferred.
