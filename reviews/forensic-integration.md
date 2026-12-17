# Integration and native evidence

Windows, PowerShell, repository root, Python 3.13.2 and Node 22.17.1. These results supersede earlier source-only status for the cases specified. No package or device acceptance. The synthetic files and requests below were local and disposable.

## Windows directory lifetime and approval regressions

```powershell
@'
from pathlib import Path
from tempfile import TemporaryDirectory
from backend.coordinator import winfs
with TemporaryDirectory() as temp:
    root=Path(temp)
    child=root/'empty'
    child.mkdir()
    with winfs.pinned(root,['empty']):
        try:
            child.rename(root/'renamed')
            print('rename completed during hold')
        except OSError as exc:
            print('blocked', exc.winerror)
    if child.exists():
        child.rename(root/'renamed')
        print('rename completed after release')
'@ | python -X utf8 -B -
python -B -m unittest backend.coordinator.test_approvals backend.coordinator.test_c10.TestProofCards
```

The OS allowed an ordinary empty directory rename during the hold. The process printed “rename completed during hold”. No links, private files, concurrent substitution or outside access were involved. This directly contradicts winfs.py:56–64 and :514–516 on the tested Windows workspace. It confirms R48's failed component guarantee. It does not demonstrate arbitrary data access or classify every Windows volume. Require both ordinary limited-permission operation and a stable directory identity across concurrent changes on each supported Windows lane.

The separate unittest invocation passed 34, failed 0, skipped 0. Temporary repositories, synthetic validation, approval races, replay, stale files, interrupted writes, startup recovery and per-attempt Proof Card checks were exercised. A successful test of stored approval claims cannot certify actual sandbox counts. See NC03 and NC06.

## Document integration and source ownership

```powershell
python -B -m unittest backend.coordinator.test_approval_note.HeroWorkflow backend.coordinator.test_documents.TestExportApproval backend.coordinator.test_documents.TestDocumentRetention.test_delete_chat_removes_extractions_artifacts_and_their_files backend.coordinator.test_documents.TestDocumentRetention.test_export_distinguishes_read_files_from_intake_only_files backend.coordinator.test_reliability.TestReliabilitySources
```

26 passed, 0 failed, 0 skipped. Exercises coordinator and SQLite with scripted inference, C07 source files, DOCX creation and readback, export approval records, successful deletion and same-chat reuse. Test fixture bypasses normal scheduling and explicitly rebinds some records. It does not prove native chooser behavior, inference correctness, export destination persistence or filesystem failure recovery.

```powershell
@'
from backend.coordinator.test_approval_note import HeroWorkflow,grounded_note,scripted_stream,REPORT,SOP
from backend.coordinator import runtime,docflow
from unittest.mock import patch
for case in ('R18','R19'):
    h=HeroWorkflow('test_the_workflow_completes_and_records_its_identity')
    h.setUp()
    try:
        if case=='R18':
            h.attach('report.txt',b'\x00\x00\x00\x00')
            main=h.attach('reference.txt',SOP.read_bytes())
        else:
            main=h.attach('report.txt',REPORT.read_bytes()+b' extra text'*2200+b' FINALMARK')
        job=h.send('draft the approval note',skill_id=docflow.WRITE_SKILL,doc_workflow=docflow.WORKFLOW_APPROVAL_NOTE)
        stream=scripted_stream(grounded_note(main['attachment_id']))
        with patch.object(runtime,'stream_chat',stream):
            h.c._run(job,h.chat,docflow.WRITE_SKILL)
        print(case,h.job_state(job),len(h.artifacts()),stream.calls)
        if stream.calls:
            prompt=stream.messages[0][-1]['content']
            print('reference, report, marker, cut in prompt',*[s in prompt for s in ['reference.txt','report.txt','FINALMARK','cut to fit']])
        if h.artifacts():
            text,row=h.artifact_text()
            print('reference, report, marker, cut in file',*[s in text for s in ['reference.txt','report.txt','FINALMARK','cut to fit']])
            print('answer shows failed intake, cut',*[s in h.last_answer() for s in ['Not read','cut to fit']])
    finally:
        h.tearDown()
        h.doCleanups()
'@ | python -X utf8 -B -
```

Exit 0. First R18 input of NULs failed before inference, zero files. It is valid UTF-8 and does not exercise the decoding failure. R19 completed, one artifact and one scripted call. Prompt contained the report name and cut marker, no final sentinel. Read-back DOCX contained the report name, neither sentinel nor cut marker. Companion message had no cut notice. Compare docflow.py:1505–13 where only extraction warnings are retained. The synthetic reply was deliberately fixed, showing what the software itself guarantees.

The second invocation isolated R18 with invalid UTF-8.

```powershell
@'
from backend.coordinator.test_approval_note import HeroWorkflow,grounded_note,scripted_stream,REPORT,SOP
from backend.coordinator import runtime,docflow
from unittest.mock import patch
for case in ('R18',):
    h=HeroWorkflow('test_the_workflow_completes_and_records_its_identity')
    h.setUp()
    try:
        if case=='R18':
            h.attach('report.txt',b'\xff\xff\xff\xff')
            main=h.attach('reference.txt',SOP.read_bytes())
        else:
            main=h.attach('report.txt',REPORT.read_bytes()+b' extra text'*2200+b' FINALMARK')
        job=h.send('draft the approval note',skill_id=docflow.WRITE_SKILL,doc_workflow=docflow.WORKFLOW_APPROVAL_NOTE)
        stream=scripted_stream(grounded_note(main['attachment_id']))
        with patch.object(runtime,'stream_chat',stream):
            h.c._run(job,h.chat,docflow.WRITE_SKILL)
        print(case,h.job_state(job),len(h.artifacts()),stream.calls)
        if stream.calls:
            prompt=stream.messages[0][-1]['content']
            print('reference, report, marker, cut in prompt',*[s in prompt for s in ['reference.txt','report.txt','FINALMARK','cut to fit']])
        if h.artifacts():
            text,row=h.artifact_text()
            print('reference, report, marker, cut in file',*[s in text for s in ['reference.txt','report.txt','FINALMARK','cut to fit']])
            print('answer shows failed intake, cut',*[s in h.last_answer() for s in ['Not read','cut to fit']])
    finally:
        h.tearDown()
        h.doCleanups()
'@ | python -X utf8 -B -
```

Exit 0. Completed with a single scripted call and one DOCX. Reference name present, report name absent in prompt and DOCX. The answer did list a skipped input. This is a counterexample to the idea that no warning appears anywhere. That warning follows successful generation in the wrong role. No fake reply was treated as a factual validation.

## Frontend interleavings

The first run used this same command with the substring `refreshContext=()=>{};` removed. It printed the first four results below then exited 1 because test-conversations.cjs has no context meter dataset. The rerun stubs that unrelated repaint. Both harnesses access checked-in synthetic test helpers only. No production code was edited.

```powershell
@'
const fs=require('node:fs')
function harness(name, line, ex) {
  const src=fs.readFileSync('frontend/app/test-'+name+'.cjs','utf8').split('\n').slice(0,line).join('\n')
  return Function('require','__dirname',src+'\nreturn '+ex)(require,'frontend/app')
}
const {page,openWith,tick}=harness('rendering',149,'({page,openWith,tick})')
const composer=harness('conversations',38,'page')
;(async()=>{
  const a=page()
  await openWith(a)
  const change=a.run("openChat('B')")
  await tick()
  a.requests.shift().fail('read error')
  await change
  console.log('R31',a.run('chatId'),a.threadText().includes('first answer'))
  const p=composer()
  p.run("renderStaged=()=>{}; chatId='A'")
  const old=p.run('loadStaged()')
  const fresh=p.run("chatId='B';loadStaged()")
  p.requests.pop().reply({attachments:[{attachment_id:'b'}]})
  await fresh
  const before=p.run('staged.length')
  p.requests.shift().reply({error:'read error'},false)
  await old
  console.log('R32',before,p.run('staged.length'))
  const picker=p.run("window.pywebview={api:{choose_files:()=>new Promise(done=>window.finish=done)}};stageFromNative()")
  p.run("chatId='C';window.finish({accepted:[{chat_id:'B'}]})")
  await picker
  console.log('R89',p.run('chatId'),p.run('staged[0].chat_id'))
  p.run("refreshContext=()=>{};staged=[];draftReady=true;openChat=async()=>{}")
  p.node('input').value='sent'
  const sending=p.run("send('sent',{draftText:'sent'})")
  await tick()
  p.requests.shift().reply()
  await tick()
  p.run("staged.push({attachment_id:'later'})")
  p.requests.shift().reply({job_id:'j'})
  await sending
  console.log('R33',p.run('staged.length'))
  const x=p.run("runSearch('old')"),y=p.run("runSearch('new')")
  p.requests.pop().reply({results:[]})
  await y
  p.requests.shift().reply({results:[]})
  await x
  console.log('R59',p.node('search-state').textContent)
  p.run("openFile={repo_id:'A',path:'same'};paintFile=()=>{}")
  const refresh=p.run('refreshOpenFile()')
  p.run("openFile={repo_id:'B',path:'same'}")
  p.requests.pop().reply({path:'same',lines:['A']})
  await refresh
  console.log('R41',p.run('openFile.repo_id'))
})().catch(e=>{console.error(e);process.exitCode=1})
'@ | node -
```

Exit 0. R31 returned B with the previous answer visible. R32 went from one staged item to zero after the stale rejection. R89 showed current C holding a B result. R33 left zero items despite the later insertion. R59 ended with old query feedback. R41 restored A after B opened. These are deterministic UI state outcomes using deferred promises. There was no native picker, actual file transmission or customer content. The R33 probe isolates the acceptance side after an assumed late upload. The backend binding order is inspected separately.

## Other executed tests

```powershell
python -B -m unittest backend.coordinator.test_recovery backend.coordinator.test_c10.TestConcurrentWorkflows backend.coordinator.test_update_quiesce
```

25 passed, 0 failed, 0 skipped. Real temporary SQLite and workspace lock, interrupted copy/restore, synthetic simultaneous attempts, real ephemeral loopback listener and SSE drain. The install gate refused a new chat with HTTP 409, allowed cancellation and accepted a chat after reopening with HTTP 201. No OS installer or update executed. The concurrent-workflow test writes independent attempt rows, without a live worker.

```powershell
python -B -m unittest desktop.test_dependency_pins backend.contracts.test_qualification backend.coordinator.test_code_access.TestPathValidation backend.coordinator.test_code_access.TestPolicyMatrix backend.coordinator.test_code_access.TestProposalValidation
```

29 passed, 0 failed, 0 skipped. Declared dependency versions and hashes, synthetic qualification records, path and policy checks and structured proposal restrictions. Input changes must alter the digest. Passing these does not establish installed dependency parity, real package provenance, native containment or release identity.

```powershell
python -B -c "import importlib.metadata as m;print([(x,m.version(x)) for x in ('pydantic','urllib3')])"
```

Environment inspection returned Pydantic 2.13.4 and urllib3 2.4.0. backend/requirements.txt:2 and backend/requirements-runtime.lock:24 specify 2.13.5 and 2.8.0. No software was installed. Rerun contract, transport and release tests in exact locked environments before qualifying.
