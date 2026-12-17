# Batch 0 · Verification changes and offline rerun

14–15 December 2026 · yug · uncommitted changes over cc5de37dd76f8fb9bf68a6365982a3f200174ad0

**The targeted regressions pass locally. The release gate remains open.** Verification files, tests, the development-only renderer fixture and audit reports changed. No shipped code, protected documentation, provenance manifest, installed dependency, access policy or Git history changed. The [previous run](forensic-continuation.md) remains the baseline. The findings and matrix preserve their original dispositions at that commit.

## Clean LF verification

15 December 2026 · Windows · Python 3.13.2 · Git 2.49.0.windows.1 · Batch 0 commit `ff9408f76974a3b854189ee68a7ade45539ab06b`

**Both previously failing methods passed in a fresh local checkout.** The original workspace still reproduces both failures. The two results below were isolated from the uncommitted Batch 1 changes.

| Check | Original workspace | Clean LF checkout |
|---|---|---|
| Desktop checkout line endings | Failed. 140 of 370 index-LF paths had CRLF bytes. | Passed. All 370 had LF bytes. |
| C07 provenance | Failed. Seven of nine file digests differed. | Passed. All nine raw SHA-256 digests matched. |
| Entire C07 module | Previous run had one failing method. | 33 passed, including the provenance method. |

The clean run covered **34 distinct methods with zero failures, errors or skips**. The individual provenance rerun overlaps the module. Keep the original suite totals below separate. Hosted and native qualification remain open.

A temporary local clone used detached HEAD, no hard links and clone-local LF settings. Before and after testing, Git status was empty and all 412 tracked files matched their committed blob IDs byte for byte. The two named methods were also rerun in the original workspace. No checkout settings were changed there.

An independent comparison found that converting CRLF to LF in memory accounted for all seven differing fixture payloads. The manifest itself also had CRLF in the original workspace. A first diagnostic expected identical raw manifest bytes and failed after all tests had passed. A repeat confirmed identical parsed JSON and a line-ending-only difference in that file too. Every provenance test used the original raw input bytes of its own checkout. No fixture or manifest was regenerated.

### Independent repeat · 15 December 2026

A new disposable clone of the same revision reproduced all 34 passes without skips. All 370 index-LF paths had LF on disk, all 412 blob IDs matched before and after testing, and the checkout stayed clean. The original workspace again failed both methods. Of the 370 index-LF paths there, 230 had LF and 140 had CRLF.

The seven C07 payloads differing only in line endings were `code/expected.json`, `code/pumpcheck/pumpcheck/__init__.py`, `code/pumpcheck/pumpcheck/limits.py`, `code/pumpcheck/tests/test_limits.py`, `documents/expected.json`, `documents/inspection-report.txt` and `documents/sop-mech-014.txt`. The other two payloads matched byte for byte. The separate manifest comparison confirmed identical JSON. No repeat was added to the historical totals.

### Reproduction

Run from the repository root with a new temporary destination. Only the local repository is needed.

```powershell
$revision = 'ff9408f76974a3b854189ee68a7ade45539ab06b'
$destination = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
git clone --no-hardlinks --revision=$revision --config core.autocrlf=false --config core.eol=lf . $destination
if ($LASTEXITCODE) { throw 'Clone failed' }
Push-Location $destination
try {
    git rev-parse HEAD
    git status --porcelain --untracked-files=all
    git ls-files --eol
    python -B -m unittest -v desktop.test_build.TestCheckoutKeepsTheCommittedBytes.test_this_checkout_kept_the_stored_line_endings
    python -B -m unittest -v fixtures.c07.test_fixtures.TestProvenance.test_every_file_matches_its_recorded_hash
    python -B -m unittest -v fixtures.c07.test_fixtures
    git status --porcelain --untracked-files=all
} finally {
    Pop-Location
}
```

The verification harness additionally compared each raw file's Git blob hash with `git ls-tree -r -z HEAD`. It removed the disposable checkout afterward.

## What changed

| ID | Implementation and local evidence | Remaining gate |
|---|---|---|
| R16 | scripts/desktop_checks.py compares the 12 desktop test modules against a reviewed inventory and dispatches explicit suites. .github/workflows/ci.yml keeps the pre-install pin check and runs ten portable suites plus simulated Debian admission in Ubuntu CI. .github/workflows/qualify.yml runs the portable group on each existing native lane. Debian feed checks stay after package creation and native Windows registration stays opt-in. Verbose results expose skip reasons, suite counts, Python executable and installed package versions. | Run the actual hosted jobs. The local tests exercised selection, missing and unassigned files, zero collection, all-skipped suites, skipped native cases and failure propagation. The actual runner executed all 16 review-fix tests. No hosted job was triggered. |
| R65 | .github/workflows/pr-flow-guard.yml evaluates the base and head repository IDs and requires dev into main. No checkout, new trigger or permission increase. scripts/test_workflows.py executes the workflow body on synthetic same-repository, fork, missing-ID and wrong-ref events. All five regression-gate tests passed. | Verify the hosted event payload and required-check configuration with the repository owner. No branch settings changed. |
| NT01 | backend/coordinator/test_app_archive.py TestInspect separates direct raw-name rejection from ZIP decoding. Equal-length replacement supplies the same bytes in both ZIP headers. The test asserts the original name and checks the actual reader's behavior. Windows may normalize the separator. | Six synthetic inspection cases passed. The external review package is absent. Run the POSIX refusal path on Linux and macOS. No production validator changed. |
| NT02 | fixtures/c07/rehash.py and test_fixtures.py use slash-separated identifiers, including nested package markers. scripts/test_build_site.py checks the same convention. No regeneration. | All ten embedded exporter cases passed. All 33 C07 cases passed against committed fixture bytes with the changed helpers. The local raw-byte failure remains below. |
| NT03 | frontend/app/fixture.html ends at the external module. desktop/test_packaging.py TestDevelopmentFixture verifies the empty host, a single module and absence of stray image/script markup. Existing package exclusion still holds. | Page structure and packaging suite passed. No native webview observation. |
| NT04 | backend/coordinator/test_model_runtime.py TestFallbackBeforeTheAttempt writes exact bytes and computes each proposal digest from that input. Separate LF and CRLF cases passed. | Preserve the production stale-byte refusal. No newline normalization in production. |
| NT05 | desktop/test_update_apply.py TestProcesses retains the actual Popen, confirms the child is alive during lock reacquisition, terminates it and waits with bounded fallback. | All 33 methods returned results, 32 passed and the macOS swap was skipped. The earlier 0xc0000008 crash did not recur. Repeat on POSIX and the pinned Windows interpreter. |
| R74 | backend/coordinator/test_credentials.py uses a weak reference and forces collection immediately before the simulated native write. The allocation survived, and the UTF-8 bytes matched. All 43 credential tests passed. The native matrix now repeats CredentialManagerBackend. | Negative control retained. The test uses fake credential calls. No OS store or packaged interpreter was exercised. |

## Windows portability follow-up · 15 December

The first Batch 0 pass had 2,457 passes, 12 failures, 32 method errors and 61 skips. The following changes resolve test setup issues and explicitly separate host requirements. The current table replaces only affected selections with their rerun outcomes. Two extra sandbox methods split change, deletion and link replacement into independently reported cases. A third new method checks that only a missing local Windows link privilege can skip.

- backend/coordinator/test_sandbox_local.py now uses a test-owned directory on the current Windows drive, slash-rooted simulated mount output and temporary mock UID/GID functions for the Linux command fixture. Fake mounts are reclaimed with the run. The actual Linux launcher stays Linux-only. No real mount, service or sandbox enforcement was exercised.
- deploy/k3s/checks/test_inference_check.py runs the real response checks against a verified temporary runtime stub on hosts without interval timers. Only timer setup and teardown are mocked for seven cases. The two actual interruption tests require POSIX timers. Linux CI still runs the real deadline checks against the fake runtime.
- backend/coordinator/test_app_archive.py now exercises extraction and bundle identity on Windows with a synthetic app without optional framework links. The original link-chain inspection still runs. Mode and link extraction require POSIX. The macOS native job explicitly runs the archive suite.
- fixtures/test_support.py restricts the symlink skip to WinError 1314 during local fixture creation. Other errors and missing privilege in the native Windows lane propagate. The Windows job requires real aliases, junctions, model and import links. scripts/test_workflows.py verifies that distinction, probes toolkit link support and requires POSIX permission semantics for the synthetic signing-files check. These host-dependent cases remain required in the relevant lanes.

## Reconciled outcomes

| Scope | Ran | Passed | Failed | Errored | Skipped |
|---|---:|---:|---:|---:|---:|
| Coordinator, 33 modules |1510|1471|0|0|39|
| Desktop, update, archive, release and credential selections |307|292|1|0|14|
| Worker, contracts and deployment |378|358|0|0|20|
| Six script modules |75|73|0|0|2|
| C07 working files |33|32|1|0|0|
| Adapted site, launcher and CI package simulations |14|14|0|0|0|
| Node |248|248|0|0|0|
| **Total** |**2565**|**2488**|**2**|**0**|**75**|

Method counts include 46 externally adapted cases plus the seven timer-independent response checks described above. The 32 adapted shell wrapper and host-guard cases passed on this run without timeout. Three hard-link checks and a junction passed after isolated authorized retries. The standalone checkout test failed and supersedes its combined-run skip. The desktop helper crash is now a passing outcome. Subtests, failed launch attempts, diagnostic controls and repeated runs are counted once at most. Windows Python 3.13.2 and Node 22.17.1. These local versions differ from the full CI matrix.

- **Two failures in the original workspace** occurred in desktop.test_build.TestCheckoutKeepsTheCommittedBytes and fixtures.c07.test_fixtures.TestProvenance. The first flags 140 index-LF paths with CRLF worktree bytes. The second reports seven changed digests in one method. All 33 fixture tests passed with the revised test apparatus and committed fixture content. No provenance changes, production edits or relaxed byte comparisons.
- **Zero method errors.** The 32 originally errored cases were either exercised with suitable fixtures or reported as needing an unavailable host facility. A skip is not credited as a pass.
- **75 skips.** The prior 61 plus six symlink cases across engine, ownership, provisioning and sandbox, three Linux launcher cases, one POSIX archive mode case, two timer cases and two workflow cases. See [coordinator](forensic-coordinator-results.md), [release](forensic-release-followup.md) and [worker](forensic-worker-followup.md) for the original environment constraints.
- **108 unexecuted selections.** The [prior exclusions](forensic-continuation.md#reconciliation-to-source) still apply. Two desktop tests create Git commits in throwaway repositories. The remaining 106 require missing TUF tooling or Debian facilities. No dependency installation, host changes, live models, signing, real updates, remote devices or deployment were used.

## Acceptance and review

The CI maintainer should review the main job inventory, skip logs and dev-to-main policy. Platform maintainers should review the existing macos-arm64, linux-x64 and windows-x64 qualification jobs, including native child lifetime, filesystem privileges, timers and signed-feed scenarios. These are suggested responsibilities. Named owners and hosted results have not been verified. Batch 0 cannot certify an immutable release. Preserve the old failure evidence if reverting any workflow edit and keep the corresponding check mandatory for manual review.

## Commands and diagnostic boundaries

PowerShell at repository root. The [previous transcript](forensic-transcript.md) supplies the unchanged JS, website, launcher and APT adapters. The [worker follow-up](forensic-worker-followup.md) supplies the exact 32-case Git Bash adapter and seven-case signal simulation. Only temporary fake commands were used in these shell checks. The first combined script pass had 73 methods before adding the skip-reporting regression. The 74-method pass and the final 75-method rerun overlap. Only the latter counts. All three workflow YAML files parsed with read-only permissions. Four lane simulations deliberately injected a failed review suite and verified a nonzero return without invoking real native operations.

### Latest affected selections

The 77-method affected run reported 67 passes and ten skips. The Windows file-system retry reported four passes and five privilege skips. The final six-module script selection reported 73 passes and two skips. After the last native matrix assertion, the five workflow regressions passed again. The earlier combined run had a sandbox denial on a temporary hard link. The isolated authorized retry exercised it successfully. Each outcome appears once in the table.

```powershell
$env:PYTHONUTF8='1';python -B -m unittest -v backend.coordinator.test_sandbox_local backend.coordinator.test_app_archive scripts.test_workflows deploy.k3s.checks.test_inference_check.TestInferenceCheck
python -B -m unittest -v backend.coordinator.test_ownership_admission.TestAliases backend.coordinator.test_repo_windows.TestLiveWindowsDevice backend.coordinator.test_engine.TestModelBytes.test_a_link_in_place_of_the_file_is_refused backend.coordinator.test_provisioning.TestImport.test_a_link_is_refused
$env:PYTHONUTF8='1';python -B -m unittest scripts.test_od03_parser scripts.test_qualify_execution scripts.test_qualify_sandbox scripts.test_release_assemble scripts.test_verify_public scripts.test_workflows
$env:PYTHONUTF8='1';python -B -m unittest -v scripts.test_workflows.TestRegressionGates
@'
from pathlib import Path
import yaml,subprocess
for n in ('ci','qualify','pr-flow-guard'):
 d=yaml.safe_load(Path('.github/workflows/'+n+'.yml').read_bytes())
 assert d['permissions']=={'contents':'read'}
 print(n,list(d['jobs']))
 if n=='qualify':
  s=next(s for s in d['jobs']['lane']['steps'] if s.get('name')=='Native unit suites')
  assert "matrix.lane == 'windows-x64'" in s['env']['REFINIX_NATIVE_WINDOWS']
  for lane in ['macos-arm64','windows-x64','linux-x64']:
   source=s['run'].replace('${{ matrix.lane }}',lane)
   print(lane,source.count('|| status=1'))
print('metadata OK')
'@ | python -B -
```

### Coordinator

The three independent invocations replace LOW and HIGH with quoted string pairs ('', 'test_engine'), ('test_engine', 'test_models'), ('test_models', 'z'). See the [coordinator chapter](forensic-coordinator-followup.md) for fake ports and parent guard limits.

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
  print('RUN',p.stem,r.testsRun,len(r.failures),len({getattr(x,'test_case',x).id() for x,m in r.errors}),len(r.skipped),dict(collections.Counter(msg[:90] for t,msg in r.skipped)),flush=True)
  for t,err in bad:print('ERR',t.id().split('.')[-1][:50],err.splitlines()[-1][:125],flush=True)
'@ | python -B -u -
python -B -m unittest -v backend.coordinator.test_code_access.TestReadContainment.test_a_hard_linked_file_is_refused backend.coordinator.test_repo_windows.TestReading.test_a_hard_linked_file_is_refused_on_this_backend_too backend.coordinator.test_ownership_admission.TestAliases backend.coordinator.test_provisioning.TestImport.test_a_link_is_refused backend.coordinator.test_engine.TestModelBytes.test_a_link_in_place_of_the_file_is_refused backend.coordinator.test_repo_windows.TestLiveWindowsDevice.test_real_junctions_are_refused_as_roots_and_components
```

### Release and focused repeats

```powershell
$env:PYTHONDONTWRITEBYTECODE="1";$env:PYTHONUTF8="1";$env:REFINIX_NATIVE_WINDOWS="0";$env:OLLAMA_BASE_URL='http://127.0.0.1:1'
@'
import sys,unittest,io
for name in sys.argv[1:]:
 print('start',name,flush=True)
 suite=unittest.defaultTestLoader.loadTestsFromName(name)
 r=unittest.TextTestRunner(stream=io.StringIO()).run(suite)
 print('RUN',name,r.testsRun,len({getattr(x,'test_case',x).id() for x,m in r.failures}),len({getattr(x,'test_case',x).id() for x,m in r.errors}),len(r.skipped),flush=True)
 for t,m in r.errors+r.failures:print(t.id()[:95],m.splitlines()[-1][:75],flush=True)
'@ | python -B -X faulthandler - desktop.test_dependency_pins desktop.test_engine_fetch desktop.test_qualify_control desktop.test_lifecycle desktop.test_review_fixes desktop.test_update_apply desktop.test_update_methods desktop.test_update_windows_native desktop.test_install_flow backend.coordinator.test_credentials backend.coordinator.test_release backend.coordinator.test_update_quiesce backend.coordinator.test_windows_durability desktop.test_build.TestLane desktop.test_build.TestInputs desktop.test_build.TestReuse desktop.test_build.TestEngineTrim desktop.test_build.TestIdentity desktop.test_build.TestMacFloor desktop.test_build.TestWebView2InTheWindowsSetup desktop.test_build.TestChannelsAndLabels desktop.test_build.TestCheckoutKeepsTheCommittedBytes.test_this_checkout_kept_the_stored_line_endings desktop.test_packaging backend.coordinator.test_app_archive.TestExtract backend.coordinator.test_app_archive.TestVerifyBundle backend.coordinator.test_updates.TestVersions backend.coordinator.test_app_archive.TestInspect
python -B -m unittest -v desktop.test_build.TestCheckoutKeepsTheCommittedBytes.test_this_checkout_kept_the_stored_line_endings 2>&1 | Select-String '^test_|^Ran|^FAILED|^OK|^FAIL:'; python -B -m unittest -v desktop.test_update_apply.TestProcesses backend.coordinator.test_credentials.CredentialManagerBackend.test_record_keeps_the_blob_alive_until_the_native_write backend.coordinator.test_app_archive.TestInspect.test_backslash_name_before_and_after_zipfile_decoding backend.coordinator.test_model_runtime.TestFallbackBeforeTheAttempt.test_proposal_fallback_preserves_crlf_input_identity backend.coordinator.test_model_runtime.TestFallbackBeforeTheAttempt.test_a_proposal_the_first_budget_cannot_hold_goes_to_the_next_model
```

### Worker and scripts

Separate sessions for worker and deploy commands. Each script invocation also starts at the repository root.

```powershell
$env:PYTHONUTF8='1';$env:PYTHONDONTWRITEBYTECODE='1';$env:AEGIS_WORKER_TOKEN='x'*40; $env:AEGIS_NODE_ID='22222222-2222-4222-8222-222222222222'; $env:AEGIS_TARGET_PROFILE_ID='hp-victus-i5-13420h-rtx2050-4gb-ubuntu-24.04'
$env:TEMP=$env:TMP=$env:TMPDIR="$PWD\reviews"
python -B -m unittest backend.contracts.test_contracts backend.contracts.test_qualification
python -B -m unittest backend.worker.test_worker_runtime backend.worker.test_packages backend.worker.test_executor backend.worker.test_validation backend.worker.test_worker_app
```

```powershell
$env:PYTHONUTF8='1';$env:PYTHONDONTWRITEBYTECODE='1';$env:AEGIS_WORKER_TOKEN='x'*40; $env:AEGIS_NODE_ID='22222222-2222-4222-8222-222222222222'; $env:AEGIS_TARGET_PROFILE_ID='hp-victus-i5-13420h-rtx2050-4gb-ubuntu-24.04'
python -B -m unittest deploy.k3s.test_manifests deploy.k3s.host.test_guard.TestNodePortIsNotWidened deploy.k3s.host.test_guard.TestWorkerProxyUnits deploy.k3s.host.test_guard.TestRemovalDoesNotParseSaveOutput deploy.k3s.host.test_guard.TestUnits
python -B -m unittest deploy.k3s.checks.test_inference_check.TestInferenceCheck 2>&1 | Select-String '^(FAIL|ERROR|Ran|OK)|SIGALRM' | ForEach-Object {([string]$_).Substring(0,[Math]::Min(110,([string]$_).Length))}
python -B -m backend.contracts | python -B -c "import json,sys; print(sorted(json.load(sys.stdin)))"
```

```powershell
$env:PYTHONDONTWRITEBYTECODE='1';$env:PYTHONUTF8='1';$env:PATH="C:\Program Files\Git\usr\bin;$env:PATH";python -B -m unittest scripts.test_od03_parser scripts.test_qualify_execution scripts.test_qualify_sandbox scripts.test_release_assemble scripts.test_verify_public scripts.test_workflows 2>&1 | ForEach-Object { "$_" } | Select-String 'FAIL|ERROR|Ran |^OK|Error:|Exception:|skipped';node --test "frontend/app/*.cjs" | Select-Object -Last 10
@'
import sys,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
from scripts import test_build_site
for f in Path('frontend/app').glob('*.js'):
 print(f,subprocess.run(['node','--input-type=module','--check','-'],input=f.read_bytes()).returncode)
run=subprocess.run
def export(args,**kw):
 assert args[0]=='sh'
 source=Path(args[1]).read_text('utf8').split("<<'PY'\n")[1].rsplit('\nPY',1)[0]
 return run([sys.executable,'-B','-',str(Path(args[1]).parent.parent),args[2],args[3] if len(args)>3 else ''],input=source,**kw)
with patch('subprocess.run',export):
 unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(test_build_site))
'@ | python -X utf8 -B -
python -B -m unittest desktop.test_packaging.TestDevelopmentFixture scripts.test_workflows.TestRegressionGates -v
python -B -m unittest discover -s fixtures/c07 -p test_fixtures.py 2>&1 | Select-String '^Ran|^FAIL|^ERROR|^OK'
```

```powershell
$env:PYTHONUTF8='1'
@'
from pathlib import Path
import yaml
from scripts import desktop_checks as d
from unittest.mock import patch
import sys
for name in ['ci','qualify','pr-flow-guard']:
 x=yaml.safe_load(Path('.github/workflows/'+name+'.yml').read_bytes())
 assert x['permissions']=={'contents':'read'}
 print(name,list(x['jobs']))
d.inventory()
print(d.selection('offline'))
# Exercise manifest scheduling without invoking privileged or missing-dependency suites.
for lane in d.PLATFORMS:
 with patch.object(sys,'argv',['desktop_checks',lane]),patch.object(sys,'platform',d.PLATFORMS[lane]),patch.dict(d.os.environ,REFINIX_NATIVE_WINDOWS='1'),patch.object(d.metadata,'distributions',return_value=[]),patch.object(d,'run_suite',side_effect=lambda n:n!='test_review_fixes') as run:
  assert d.main()==1
  assert [call.args[0] for call in run.call_args_list]==list(d.selection(lane))
'@ | python -B -
python -B -m unittest scripts.test_workflows.TestRegressionGates -v
python -B -c "from scripts.desktop_checks import run_suite; assert run_suite('test_review_fixes')"
$env:PYTHONDONTWRITEBYTECODE='1';$env:PYTHONUTF8='1';$env:PATH="C:\Program Files\Git\usr\bin;$env:PATH";python -B -m unittest scripts.test_od03_parser scripts.test_qualify_execution scripts.test_qualify_sandbox scripts.test_release_assemble scripts.test_verify_public scripts.test_workflows 2>&1 | ForEach-Object { "$_" } | Select-String 'FAIL|ERROR|Ran |^OK|Error:|Exception:|skipped'
$env:PATH="C:\Program Files\Git\usr\bin;$env:PATH";python -B -m unittest scripts.test_workflows.TestPins.test_ubuntu_exposes_only_its_toolkit_bindings scripts.test_workflows.TestFeedWorkflows.test_temporary_signing_keys_are_private_and_removed_on_exit 2>&1 | Select-String 'FAIL:|ERROR:|Error:|Ran |^OK|^FAILED'
```

### Exact fixture comparison

```powershell
@'
import subprocess, pathlib as p, tempfile,sys,json,hashlib
files=subprocess.check_output(['git','ls-files','fixtures/c07']).decode().splitlines()
with tempfile.TemporaryDirectory() as tmp:
 for f in files:
  out=p.Path(tmp)/f
  out.parent.mkdir(parents=True,exist_ok=True)
  out.write_bytes(p.Path(f).read_bytes() if out.name in ('rehash.py','test_fixtures.py') else subprocess.check_output(['git','show','HEAD:'+f]))
 base=p.Path(tmp)/'fixtures/c07'
 for k,v in json.loads((base/'provenance.json').read_bytes())['files'].items():
  x=(p.Path('fixtures/c07')/k).read_bytes()
  print(k,x==(base/k).read_bytes(),hashlib.sha256(x.replace(b'\r\n',b'\n') if k.endswith(('.py','.txt','.json')) else x).hexdigest()==v['sha256'])
 subprocess.run([sys.executable,'-B','-m','unittest','test_fixtures'],cwd=base)
'@ | python -B -
```
