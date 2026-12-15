# Worker and shared contracts continuation

The [final accounting](forensic-continuation.md) supersedes the three timeout results below. All three passed separately under the same per-process limit, giving 351 passes, nine signal failures and 18 skips across 378 methods.

Baseline cc5de37, Windows Python 3.13.2. Read with [worker analysis](forensic-workers.md) for findings, symbols and fixes. Source accounting covers 59 tracked paths. Every Python file was parsed and inventoried, every YAML document loaded, both JSON files parsed. Functional review below builds on earlier traces. No claim of exhaustive statement coverage. Host and image behavior remains unqualified.

## File-level review

Each directory below is relative to the checkout. Package markers contain docstrings or are empty. No startup side effects in the five __init__.py files.

| Directory | Files | Responsibility and checked boundary |
|---|---|---|
| backend/contracts | README.md, __main__.py, examples.json, v1.py, test_contracts.py | 1.1 wire records, message discrimination, transition logic, event framing, ownership, proof, replay and export. Export produced parseable JSON with contract_version, redis, schemas, transport. Consumers still enforce factual evidence and ownership. |
| backend/contracts | profiles.py, qualification.py, test_qualification.py | Request, compatibility, observed target, tier and preset selection, candidate vs eligible evidence. A conforming record cannot establish present device or current package identity. |
| backend/worker | README.md, app.py, test_worker_app.py | Prerequisites, bearer and contract checks, relationship authority, bounded body, submit, poll, stream and cancellation. API tests use temporary pairing, fake Redis and patched observation. See R11, R25, R62. |
| backend/worker | pairing.py, pairing_cli.py | Fingerprint normalization, code issuance, redemption, store and revocation. TestPairingStore and route tests cover local changes. No concurrent CLI and server exercise, R24. |
| backend/worker | redis_client.py, dispatch.py, executor.py, test_executor.py | RESP decoding, receipt transactions, retained entries, lease refresh, recovery and sequence ownership. Fake state covers known vs uncertain commits and pending recovery. Preserve R09–10, NW01. |
| backend/worker | codegen.py, runtime.py, test_worker_runtime.py | Selection digest and proposal messages, no-redirect adapter, qualified profile selection, bounded options, mocked completion, context/output stop and error classification. No model called. |
| backend/worker | packages.py, test_packages.py | Path and collision normalization, digest, UUID scope and staging in PackageStore.store:288–331. Windows short temporary root matters. Retention and total storage remain separate questions. |
| backend/worker | jobspec.py, kube.py, validate.py, test_validation.py | Builder, result parsing, API and token path, plan, workspace preparation, child budgets and output cap. Windows did not run the POSIX resource limiter. Fake Kubernetes cannot settle R36. |
| backend/worker-image | README.md, Dockerfile, Dockerfile.dockerignore, requirements.lock, provenance.json | Compared 13 lock tuples and base digest to recorded metadata. COPY lines 21–23 and context exceptions still require an actual build for R40. Offline test layer and UID 10001 are declared. Provenance describes an earlier image. No registry contact or wheel verification. |
| deploy/k3s | 00-namespace.yaml, 10-redis.yaml, 20-worker.yaml, 30-runtime-egress.yaml, 40-executor.yaml, 50-validation.yaml, test_manifests.py | Parsed 26 objects across namespace, policy, Redis, API, executor, storage, permissions and admission. Followed aggregate selectors, runtime route and validator boundary. Distinguish local manifest checks from server defaults and CNI enforcement, R36–37. |
| deploy/k3s/checks | netpolicy-allowed.yaml, netpolicy-denied.yaml, pod-network-check.yaml | Three more probe Pods, disabled token automount. Positive Redis control must precede denial. Distinguish DNS, tooling, authentication, refusal and timeout. API connection is a distinct observation. No actual network probe. |
| deploy/k3s/checks | inference-in-pod.sh, pod_inference_check.py, test_inference_check.py | Bounded lookup and explicit container execution, stdin forwarding, SIGALRM around probe and stream, stop and metric checks. See qualification limitation below. |
| deploy/k3s/host | aegisforge-guard.sh, aegisforge-cluster-guard.service, k3s-requires-guard.conf, test_guard.py | Apply, remove and status, family-specific ordered rule handling and service prerequisites. State model is a test double. No actual host rule operations. |
| deploy/k3s/host | aegisforge-ollama-guard.service, aegisforge-ollama-proxy.service, aegisforge-ollama-proxy.socket | Wait for bridge, require guard before socket, explicit bridge placeholder and loopback destination. Requires installed address substitution and native ordering evidence. |
| deploy/k3s/host | aegisforge-worker-guard.service, aegisforge-worker-proxy.service, aegisforge-worker-proxy.socket | Explicit paired address requirement, service-to-socket dependencies, LAN address placeholder and forwarding to loopback. The proxy transports bytes, authentication belongs to worker protocol. |

## Windows runs

PowerShell at checkout root. Counts below retain the final result for each selected test in this continuation. Earlier checkpoint overlap is intentional. No CI, model, Redis, Docker, cluster, real pairing or installed service involved.

```powershell
$env:PYTHONUTF8='1';$env:PYTHONDONTWRITEBYTECODE='1';$env:AEGIS_WORKER_TOKEN='x'*40; $env:AEGIS_NODE_ID='22222222-2222-4222-8222-222222222222'; $env:AEGIS_TARGET_PROFILE_ID='hp-victus-i5-13420h-rtx2050-4gb-ubuntu-24.04'
python -B -m unittest backend.contracts.test_contracts backend.contracts.test_qualification
python -B -m unittest backend.worker.test_worker_runtime backend.worker.test_packages backend.worker.test_executor backend.worker.test_validation backend.worker.test_worker_app
python -B -m unittest deploy.k3s.test_manifests deploy.k3s.host.test_guard.TestNodePortIsNotWidened deploy.k3s.host.test_guard.TestWorkerProxyUnits deploy.k3s.host.test_guard.TestRemovalDoesNotParseSaveOutput deploy.k3s.host.test_guard.TestUnits
python -B -m unittest deploy.k3s.checks.test_inference_check.TestInferenceCheck 2>&1 | Select-String '^(FAIL|ERROR|Ran|OK)|SIGALRM' | ForEach-Object {([string]$_).Substring(0,[Math]::Min(110,([string]$_).Length))}
python -B -m backend.contracts | python -B -c "import json,sys; print(sorted(json.load(sys.stdin)))"
$env:PYTHONUTF8='1';$env:PYTHONDONTWRITEBYTECODE='1';$env:AEGIS_WORKER_TOKEN='x'*40; $env:AEGIS_NODE_ID='22222222-2222-4222-8222-222222222222'; $env:AEGIS_TARGET_PROFILE_ID='hp-victus-i5-13420h-rtx2050-4gb-ubuntu-24.04'
$env:TEMP=$env:TMP=$env:TMPDIR="$PWD\reviews"
python -B -m unittest -v backend.worker.test_worker_runtime backend.worker.test_packages backend.worker.test_executor backend.worker.test_validation backend.worker.test_worker_app 2>&1 | Select-String '(^ERROR|^FAIL|^Ran |^OK|skipped |Error:)'
```

- Contracts 21/21. Worker initial 217 ran with 11 errors and 18 skips. WinError 3 while creating long temporary staging paths in test_packages. Retried the complete worker group under a shorter temporary path. 199 passed, 18 skipped, no error. Two mode-bit checks need POSIX and 16 validation runner cases require POSIX limits. This retry does not qualify long-path behavior.
- Manifest and static unit checks 99/99. TestInferenceCheck 0/9. All nine failed on Windows where signal.SIGALRM is unavailable. The deadline tests require POSIX. Do not interpret these as failures of a deployed Linux worker.
- Separate offline source consistency probe follows. No dependency or deployment changes.

```powershell
@'
import ast, pathlib, yaml, json, re, subprocess
from pathlib import Path as P
files=list(map(P,subprocess.check_output(['git','ls-files','backend/worker*','backend/contracts','deploy/k3s']).decode().splitlines()))
for p in files:
 t=p.read_text('utf8')
 if p.suffix=='.py':
  a=ast.parse(t)
  print(p.name,len(t.splitlines()),','.join(n.name for n in a.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))))
 elif p.suffix=='.yaml':
  print(p.name,[(v['kind'],v['metadata']['name']) for v in yaml.safe_load_all(t) if v])
 elif p.suffix=='.json':json.loads(t)
d=P('backend/worker-image')
m=json.loads((d/'provenance.json').read_text())
decl={(x['name'],x['version'],x['sha256']) for x in m['packages']}
lock=set(re.findall(r'(?m)^([\w.-]+)==([\w.-]+) --hash=sha256:([\da-f]{64})$',(d/'requirements.lock').read_text()))
print(len(files),len(lock),len(decl),decl^lock,m['base']['manifest_sha256'] in (d/'Dockerfile').read_text())
'@ | python -B -
```

## Qualification limitation

deploy/k3s/checks/pod_inference_check.py:97 asks for a single word. Lines 123–124 check inclusion. Against a mocked adapter a normal stop returning TRIPOD for POD produced PASS and exit 0. The test at checks/test_inference_check.py:89–96 rejects unrelated output, with substring wording. This check establishes the presence of characters only. Treat exact-answer correctness as unverified. If the intended gate is a single word, require trimmed case-normalized equality and a nonempty expected value. Keep a reachability-only check separately labelled if broader output is acceptable. This does not affect standalone. No change to the original dispositions.

```powershell
@'
from deploy.k3s.checks import pod_inference_check as check
from unittest.mock import patch
from backend.contracts import profiles
from backend.worker import runtime
p=next(x for x in profiles.PROFILES if x.workflow_mode==profiles.CHAT)
with patch.object(check,'_arm'),patch.object(check,'_disarm'),patch.object(runtime,'probe',return_value={'reachable':True}),patch.object(runtime,'qualified_profiles',return_value=[p]),patch.object(runtime,'stream_chat',return_value=[('delta','TRIPOD'),('done',dict(done_reason='stop',prompt_tokens=12,output_tokens=3,context_window=4096,runtime_ms=120))]):
 print('result',check.main())
'@ | python -B -
```

## Non-deadline behavior in isolation

Seven of the nine failing Windows cases also ran under a separate signal shim. All seven passed. These overlap the original cases and do not remove the Windows failures. No timers were tested this way. An initial attempt with Python -c and unchanged sys.path failed two assertions and was interrupted during the third. The checkout could precede the fake package and allow the default loopback read-only runtime health probe. No endpoint or target override was configured. Without a target, profiles.py:377 returns no eligible profile, so inference cannot proceed. The corrected command below explicitly checks the fake runtime path before starting the check.

```powershell
@'
import unittest, subprocess, sys, os
print("overrides", [k for k in ("AEGIS_RUNTIME_HOST","AEGIS_TARGET_PROFILE_ID") if k in os.environ])
from deploy.k3s.checks import test_inference_check as t
run=subprocess.run
def invoke(cmd,**kw):
 assert cmd==[sys.executable,str(t.SCRIPT)]
 return run([sys.executable,'-B','-c','import signal,runpy,sys,os,pathlib;sys.path.pop(0);from backend.worker import runtime;assert pathlib.Path(runtime.__file__).resolve()==pathlib.Path(os.environ["PYTHONPATH"].split(os.pathsep)[0],"backend/worker/runtime.py").resolve(); signal.SIGALRM=14;signal.ITIMER_REAL=0;signal.signal=lambda *a:None;signal.setitimer=lambda *a:None;runpy.run_path(sys.argv[1],run_name="__main__")',str(t.SCRIPT)],**kw)
subprocess.run=invoke
names=['test_valid_completion_passes','test_empty_output_fails','test_wrong_output_fails','test_truncated_completion_fails','test_missing_metrics_fails','test_zero_token_counts_fail','test_unreachable_runtime_fails_distinctly']
unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(t.TestInferenceCheck(name) for name in names))
'@ | python -B -
```

## POSIX shell test adaptation

Used Git Bash on Windows, translating paths and line endings in temporary copies and using the suites' fake commands only. The initial sandboxed attempt collected 32 cases, 29 failure records including subtests. MSYS failed initialization with 0xC0000022. Discard this attempt as platform evidence. Retried with the same command after execution approval. No real kubectl, firewall tools or cluster.

```powershell
@'
import tempfile,sys,pathlib,subprocess,os,unittest
from deploy.k3s.checks import test_inference_check as checks
from deploy.k3s.host import test_guard as host
P=pathlib.Path
git=P('C:/Program Files/Git/usr/bin')
assert all(not (git/n).exists() for n in ('ip.exe','iptables.exe','ip6tables.exe','kubectl.exe'))
run=subprocess.run
def msys(p):
 return '/' + p.drive[0].lower() + p.as_posix()[2:]
with tempfile.TemporaryDirectory(dir=P('reviews').resolve()) as root:
 root=P(root)
 for src in (checks.WRAPPER,checks.SCRIPT,host.GUARD):
  (root/src.name).write_bytes(src.read_bytes().replace(b'\r\n',b'\n'))
 def shim(args,**kw):
  assert args[0]=='sh'
  env=kw['env']
  env['PATH']=str(git)
  cmd=[str(git/'sh.exe'),msys(root/P(args[1]).name),*args[2:]]
  if 'IPT_STATE' in env:
   d=P(env['IPT_STATE']).parent/'bin'
   for n in ('ip','iptables','ip6tables'):
    p=d/n
    assert p.is_file()
    p.write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
   (d/'python3').write_bytes(('#!/bin/sh\nexec "'+msys(P(sys.executable))+'" "$@"\n').encode())
   env.update(AEGIS_IPTABLES=msys(d/'iptables'),AEGIS_IP6TABLES=msys(d/'ip6tables'))
   cmd=[cmd[0],'-c','export PATH="'+msys(d)+':/usr/bin"; exec /usr/bin/sh "$@"','shim',*cmd[1:]]
  else:
   p=P(env['KUBECTL'])
   assert p.name=='kubectl' and p.is_file()
   p.write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
   env['KUBECTL']=msys(p)
  return run(cmd,**kw)
 subprocess.run=shim
 suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in (checks.TestWrapper,host.TestClusterGuard,host.TestWorkerGuard,host.TestOllamaGuard))
 unittest.TextTestRunner(verbosity=2).run(suite)
'@ | python -B -
```

The retry ran 32 methods in 455.992 seconds. Five wrapper tests and 24 guard tests passed. Three TestClusterGuard subprocesses hit the existing 30-second limit at test_guard.py:121 while checking repeated application, removal reporting and rule tagging. No timeout was relaxed. Repeat on native Linux to distinguish process overhead from implementation latency. This harness prints unittest results irrespective of shell exit code.

**Continuation accounting** across 378 distinct methods gives 348 passes, nine signal-related failures, three timeout errors and 18 skips. This includes 32 adapted shell cases. The seven additional signal-shim passes overlap the failures and are counted separately. Earlier long-path and MSYS startup attempts are preserved above and excluded from these totals.
