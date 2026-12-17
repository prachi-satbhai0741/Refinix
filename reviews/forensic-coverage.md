# Coverage and qualification checkpoint

14 December 2026 · yug · cc5de37dd76f8fb9bf68a6365982a3f200174ad0

The [91 dispositions](forensic-matrix.md) and [21 independent findings](forensic-findings.md) cover investigated mechanisms. See the [Batch 0 rerun](forensic-batch-0.md) for current results and the [continuation](forensic-continuation.md) for pre-remediation evidence. The verification runner scripts/desktop_checks.py and temporary symlink helper fixtures/test_support.py are additional to the tracked baseline below. All [17 journeys](forensic-architecture.md) have source traces. No installed end-to-end journey was completed.

## Verification matrix

| Evidence | Achieved here | Next evidence needed |
|---|---|---|
| Source inspection | See symbols in [core](forensic-core.md), [release](forensic-release.md), [models](forensic-models.md), [worker](forensic-workers.md) and per-ID verification column. | Preserve a failing example per affected path. Recheck timing assumptions against real callers. |
| Reproduced | [Faults](forensic-verification.md), [persistence](forensic-persistence.md), [integration](forensic-integration.md), subsystem probes and NT01 below. Synthetic transactions, failures and controlled interleavings. | Convert transcripts to automated regressions. Require the corrected state after replay and restart. |
| Regression tested | Existing offline suites below. Passing assertions establish their tested cases only. | Run remaining safe suites after screening side effects. Repeat against pinned environment. No correction has been tested. |
| Integration tested | Coordinator, temporary SQLite, fake inference, C07 inputs and DOCX readback. PDFium scan and fake broker cases below. | Join actual UI, coordinator and storage with delayed responses and abrupt restart. Separately qualify native inference and generated output. |
| Platform mocked | DOM and VM, fake requests, platform selectors, fake package bytes, synthetic worker state. | Exercise native picker, webview, filesystem, installer and restart on each supported platform. |
| Real device | Narrow Windows host observations of Unicode file operations, directory rename while held, ZIP normalization and PDFium. | Repeat R48 on supported filesystems and builds. Exercise concurrent renderer isolation R56, platform credentials R74 and packaged path behavior. No team device acceptance inferred. |
| Release qualified | None | Require the exact signed artifact, install and recovery evidence, repeated offline journeys, scoped network observations and human acceptance per docs/releases.md. |
| Unverified | Live models, actual OCR inference, remote peers, Redis, cluster admission R36, network controls, real sandbox limits, native replacements and publication. | Separate approved disposable environments for the [plan](forensic-plan.md) gates. Keep deferred execution closed pending that evidence. |

## Initial checkpoint test accounting

PowerShell from checkout root, Windows, Python 3.13.2, Node v22.17.1. Counts are test executions, without assuming uniqueness or weighting coverage. No probes, shell errors or harness retries counted as passing tests.

| Ledger | Pass | Fail | Skip |
|---|---:|---:|---:|
| [Node and coordinator](forensic-verification.md) · 248 + 43 + 38 |329|0|0|
| [New cases chapter](forensic-findings.md) |25|0|0|
| [Platform and persistence](forensic-persistence.md) |15|0|0|
| [Integration](forensic-integration.md) · 34 + 26 + 25 + 29 |114|0|0|
| [Release](forensic-release.md), [models](forensic-models.md), [contracts](forensic-workers.md) · 12 + 19 + 14 |45|0|0|
| Readiness, identity, release labels, sandbox probe and qualification controls |58|0|0|
| PDF rendering and five archive tests |55|1|1|
| Fake worker replay, release assembly, hardware tiers and presets |43|0|0|
| Total across 686 executions |684|1|1|

The linked ledgers contain earlier commands, observed limitations and unsuccessful probes. The remaining commands in order follow. Installed Pydantic 2.13.4 and urllib3 2.4.0 differ from declared 2.13.5 and 2.8.0. Module discovery found pypdfium2, with tuf and securesystemslib absent. No installation. TUF-dependent verification remains open.

```powershell
python -B -c "from importlib.util import find_spec;print({x:bool(find_spec(x)) for x in ('tuf','securesystemslib','pypdfium2')})"
python -B -m unittest backend.coordinator.test_readiness backend.coordinator.test_identity.IdentityBlock backend.coordinator.test_identity.LinkedModels backend.coordinator.test_release.TestLabels backend.coordinator.test_release.TestWhoIsOffered backend.coordinator.test_release.TestBetaIdentityAndNames backend.coordinator.test_sandbox_probe desktop.test_qualify_control
```

Readiness and qualification tests exercise labels, simulated observations and controlled requests. They cannot qualify a release or attest to sandbox enforcement.

## Archive test

```powershell
python -B -m unittest -v backend.coordinator.test_pdfrender backend.coordinator.test_app_archive.TestInspect.test_a_plain_app_with_internal_link_chains_is_accepted backend.coordinator.test_app_archive.TestInspect.test_links_that_escape_loop_dangle_or_chain_too_far_are_refused backend.coordinator.test_app_archive.TestInspect.test_writing_through_a_link_is_refused backend.coordinator.test_app_archive.TestInspect.test_unsafe_names_duplicates_and_special_files_are_refused backend.coordinator.test_app_archive.TestInspect.test_an_expansion_bomb_is_refused
```

57 ran. RealScan.test_both_backends_agree_about_the_same_scan skipped for unavailable Quartz. Single-threaded Windows PDFium checks including C07 passed. No real concurrent stress or OCR model. TestInspect.test_unsafe_names_duplicates_and_special_files_are_refused failed at index 1, code unsafe_name, expected ArchiveError absent. See [NT01](forensic-findings.md).

```powershell
@'
from backend.coordinator import app_archive
from zipfile import ZipInfo,ZipFile
from io import BytesIO
raw='Refinix.app/Contents'+chr(92)+'bad'
z=ZipInfo(raw)
print('in memory',repr(z.orig_filename),repr(z.filename))
buf=BytesIO()
with ZipFile(buf,'w') as archive: archive.writestr(z,b'')
with ZipFile(buf) as archive: print('reopened',repr(archive.namelist()[0]))
try: app_archive._clean_name(raw)
except app_archive.ArchiveError as e: print('direct',e.code)
'@ | python -X utf8 -B -
python -B -m unittest backend.worker.test_executor.TestEventReplay backend.worker.test_executor.TestCancellationAndFencing backend.worker.test_executor.TestRestartRecovery backend.worker.test_executor.TestLeaseOwnership backend.worker.test_executor.TestDurableReceipt scripts.test_release_assemble backend.coordinator.test_engine.TestHardwareTiers backend.coordinator.test_engine.TestRegisteredPresets
```

The in-memory original name retained the backslash. Both filename and the reopened name had a slash. Direct validation returned unsafe_name. The final 43 tests exercised synthetic ownership, replay, packaging and model selection. No broker, deployment, real package or device benchmark.

## Additional source checks and limits

- backend/coordinator/readiness.py:119–169 distinguishes integrity mismatch, missing, disabled and uncertain locality. identity.py:78–144 builds inventory. runtime.py:192–317 controls proxy, redirect and cancellation behavior. runtime_llamacpp.py:164–206 watches cancellation. Check actual process termination, cold load and resource behavior separately.
- backend/coordinator/codeflow.py:267–301 and backend/worker/packages.py:49–51,217–229 share digest and limits of 32 files, 256 KiB each and 2 MiB total. backend/worker/codegen.py:97–114 checks source hash. Cross-version agreement and final apply remain distinct obligations. backend/contracts/qualification.py:94–141 distinguishes candidates, profiles and matrix evidence from acceptance. scripts/qualify_execution.py:378–435 checks pins.
- backend/coordinator/app_archive.py:101,190,226,260,339 and tuf_offline.py:41–48,97–122 cover archive inspection, sequential root rotation, signatures and linked role metadata. release.py:112–153 gates maturity. desktop/qualify_control.py:41–80 restricts qualification. desktop/python_runtime.py:67–110 checks runtime material. desktop/packaging_plan.py:170–247, windows/refinix.iss:47–83 under desktop, AppRun and macOS entitlements were sampled for package boundaries. No independent binary provenance verification.
- scripts/qualify_windows.py:61–114,128 can use installed identity itself absent an external manifest. scripts/qualify_package_launch.py:161–201 scratch state alone cannot demonstrate usable UI. scripts/qualify_deb.py:279–381,432–518 and qualify_sandbox.py:104–149 describe drills and output checks. Require independent hashes and observable outcomes.
- .github/workflows/ci.yml:45,67–72,81 selects dependency pins, Python discovery groups and Node. qualify.yml:115–119,185 adds desktop suites and platform conditions. release.yml:199–205,237 is narrower. Reconcile lifecycle, install_flow, packaging and update_apply suites with R16. No hosted CI. Local apt and Python actions, distribution checkouts and concurrency, K3s selectors, token mounting and guard outline received bounded review.
- frontend/app HTML announces status and exposes a Code tree. CSS focus and reduced motion rules need keyboard, zoom, accessibility and layout checks on actual webviews. Public exports involve frontend/design/docs.html, site.html and scripts/build-site.sh:153–170. R73 does not cover every design page.

## Inventory after the continuation

Every tracked path at this baseline appears below. Earlier Pending, Sample and Referenced labels have been replaced by scope and evidence links. These are module-level classifications. No statement or branch coverage percentage is inferred. [Continuation results](forensic-continuation.md) reconcile the tests and the differences between source inspection, mock execution and platform evidence. [Command transcript](forensic-transcript.md) includes the file readers, syntax checks and cross-component probes.

The reader inventoried 355 text paths including 20 frozen historical documents. All 186 Python files and the build spec parsed and compiled in memory. All 16 JSON and 21 YAML inputs parsed. The entitlements plist failed separately under NR03. Each of the ten lock files had exact versions and at least one SHA-256 value for every counted direct requirement. That is a format check only. It does not establish the origin of a binary or validate upstream licenses. See the [release follow-up](forensic-release-followup.md) for lock composition.

History remains frozen context. Binary files are excluded from line review because their meaningful checks are structural or consumer-specific. Image verification, the C07 scan, icon tests and public asset byte checks are credited separately. No video playback was observed. Ignored dependencies, private user data and caches are outside the baseline. The new reports themselves are outside the original 389 tracked paths.

| Directory | Review scope | Files |
|---|---|---|
| `./` | [Supporting files](forensic-crosscheck.md) | `AGENTS.md`, `CONTRIBUTING.md`, `tasks.md` |
| `./` | [Supporting files](forensic-crosscheck.md) | `.gitattributes`, `.gitignore`, `LICENSE`, `README.md` |
| `.githooks/` | [Supporting files](forensic-crosscheck.md) | `pre-push` |
| `.github/actions/refinix-apt/` | [Supporting files](forensic-crosscheck.md) | `action.yml`, `install.sh` |
| `.github/actions/refinix-python/` | [Supporting files](forensic-crosscheck.md) | `action.yml` |
| `.github/` | [Supporting files](forensic-crosscheck.md) | `dependabot.yml`, `pull_request_template.md` |
| `.github/workflows/` | [Supporting files](forensic-crosscheck.md) | `ci.yml`, `pr-flow-guard.yml`, `qualify.yml`, `release.yml`, `verify-public.yml` |
| `.github/workflows/` | [Supporting files](forensic-crosscheck.md) | `package.yml` |
| `agent-memory/` | History | `README.md`, `agentchangelog.md`, `userprompts.md` |
| `agent-memory/handoffs/` | History | `2026-10-07-refinix-in-app-update-and-consolidation.md` |
| `backend/` | [Supporting files](forensic-crosscheck.md) | `requirements-runtime.lock`, `requirements.txt` |
| `backend/` | [Supporting files](forensic-crosscheck.md) | `README.md`, `requirements-render.lock` |
| `backend/contracts/` | [Worker](forensic-worker-followup.md) | `profiles.py`, `test_contracts.py`, `test_qualification.py`, `v1.py` |
| `backend/contracts/` | [Worker](forensic-worker-followup.md) | `qualification.py` |
| `backend/contracts/` | [Worker](forensic-worker-followup.md) | `README.md`, `__init__.py`, `__main__.py`, `examples.json` |
| `backend/coordinator/` | [Coordinator](forensic-coordinator-followup.md) and [release](forensic-release-followup.md) | `admission.py`, `app_archive.py`, `capacity.py`, `code_service.py`, `codeflow.py`, `context.py`, `credentials.py`, `db.py`, `device.py`, `dispatch.py`, `docflow.py`, `docgen.py`, `documents.py`, `engine.py`, `hub.py`, `install_methods.py`, `local_engine.py`, `models.py`, `observer.py`, `ocr.py`, `ownership.py`, `pairing.py`, `paths.py`, `pdfgen.py`, `pdfrender.py`, `policy.py`, `proof.py`, `provisioning.py`, `recovery.py`, `repo.py`, `retrieval.py`, `router.py`, `runtime.py`, `runtime_llamacpp.py`, `sandbox_launcher.py`, `sandbox_local.py`, `server.py`, `test_app_archive.py`, `test_approval_note.py`, `test_approvals.py`, `test_c10.py`, `test_code_access.py`, `test_context.py`, `test_conversations.py`, `test_coordinator.py`, `test_credentials.py`, `test_dispatch.py`, `test_document_generation.py`, `test_documents.py`, `test_engine.py`, `test_execution4a.py`, `test_identity.py`, `test_model_runtime.py`, `test_observer.py`, `test_ocr.py`, `test_paths.py`, `test_pdfrender.py`, `test_provisioning.py`, `test_readiness.py`, `test_recovery.py`, `test_release.py`, `test_reliability.py`, `test_remote_code.py`, `test_repo_windows.py`, `test_sandbox_local.py`, `test_sandbox_probe.py`, `test_update_quiesce.py`, `test_updates.py`, `test_updates_beta.py`, `updates.py`, `winfs.py`, `xlsx.py` |
| `backend/coordinator/` | [Coordinator](forensic-coordinator-followup.md) and [release](forensic-release-followup.md) | `tuf_offline.py` |
| `backend/coordinator/` | [Coordinator](forensic-coordinator-followup.md) and [release](forensic-release-followup.md) | `README.md`, `__init__.py`, `__main__.py`, `build_info.py`, `check_runtime_context.py`, `fake_llama_server.py`, `fake_ollama.py`, `identity.py`, `readiness.py`, `release.py`, `sandbox_probe.py`, `test_desktop_surface.py`, `test_document_intent.py`, `test_execution4b.py`, `test_execution4c.py`, `test_models.py`, `test_ownership_admission.py`, `test_reasoning.py`, `test_update_install.py`, `test_windows_durability.py` |
| `backend/worker-image/` | [Worker](forensic-worker-followup.md) | `Dockerfile`, `Dockerfile.dockerignore` |
| `backend/worker-image/` | [Worker](forensic-worker-followup.md) | `README.md`, `provenance.json`, `requirements.lock` |
| `backend/worker/` | [Worker](forensic-worker-followup.md) | `app.py`, `dispatch.py`, `executor.py`, `jobspec.py`, `kube.py`, `packages.py`, `pairing.py`, `pairing_cli.py`, `redis_client.py`, `runtime.py`, `test_executor.py`, `test_packages.py`, `test_validation.py`, `test_worker_app.py`, `validate.py` |
| `backend/worker/` | [Worker](forensic-worker-followup.md) | `codegen.py` |
| `backend/worker/` | [Worker](forensic-worker-followup.md) | `README.md`, `__init__.py`, `test_worker_runtime.py` |
| `deploy/` | [Supporting files](forensic-crosscheck.md) | `__init__.py` |
| `deploy/distribution/` | [Supporting files](forensic-crosscheck.md) | `README.md` |
| `deploy/distribution/workflows/` | [Supporting files](forensic-crosscheck.md) | `advance-feed.yml`, `deploy-site.yml`, `refresh-feed.yml` |
| `deploy/k3s/` | [Worker](forensic-worker-followup.md) | `00-namespace.yaml`, `50-validation.yaml`, `test_manifests.py` |
| `deploy/k3s/` | [Worker](forensic-worker-followup.md) | `10-redis.yaml`, `20-worker.yaml`, `30-runtime-egress.yaml`, `40-executor.yaml` |
| `deploy/k3s/` | [Worker](forensic-worker-followup.md) | `__init__.py` |
| `deploy/k3s/checks/` | [Worker](forensic-worker-followup.md) | `__init__.py`, `inference-in-pod.sh`, `netpolicy-allowed.yaml`, `netpolicy-denied.yaml`, `pod-network-check.yaml`, `pod_inference_check.py`, `test_inference_check.py` |
| `deploy/k3s/host/` | [Worker](forensic-worker-followup.md) | `aegisforge-guard.sh` |
| `deploy/k3s/host/` | [Worker](forensic-worker-followup.md) | `__init__.py`, `aegisforge-cluster-guard.service`, `aegisforge-ollama-guard.service`, `aegisforge-ollama-proxy.service`, `aegisforge-ollama-proxy.socket`, `aegisforge-worker-guard.service`, `aegisforge-worker-proxy.service`, `aegisforge-worker-proxy.socket`, `k3s-requires-guard.conf`, `test_guard.py` |
| `desktop/` | [Desktop](forensic-release-followup.md) | `README.md`, `build.py`, `deb_root.py`, `install_check.py`, `lifecycle.py`, `packaging_plan.py`, `refinix.py`, `shell.py`, `test_build.py`, `test_deb_root.py`, `test_dependency_pins.py`, `test_lifecycle.py`, `test_qualify_control.py`, `test_review_fixes.py`, `test_update_methods.py`, `update_apply.py`, `update_windows.py` |
| `desktop/` | [Desktop](forensic-release-followup.md) | `python_runtime.py` |
| `desktop/` | [Desktop](forensic-release-followup.md) | `TESTING.md.in`, `__init__.py`, `__main__.py`, `packaging-tools.json`, `python-version-windows.txt`, `qualify_control.py`, `refinix.spec`, `requirements-build-linux.lock`, `requirements-build-macos.lock`, `requirements-build-windows.lock`, `requirements-desktop.txt`, `requirements-linux.lock`, `requirements-macos.lock`, `requirements-windows.lock`, `setup-macos.command`, `setup_py2app.py`, `test_engine_fetch.py`, `test_install_flow.py`, `test_packaging.py`, `test_update_apply.py`, `test_update_windows_native.py` |
| `desktop/engine/` | [Desktop](forensic-release-followup.md) | `fetch.py` |
| `desktop/engine/` | [Desktop](forensic-release-followup.md) | `engine-pins.json` |
| `desktop/icons/` | Binary | `Refinix.icns`, `Refinix.ico`, `refinix-128.png`, `refinix-16.png`, `refinix-256.png`, `refinix-32.png`, `refinix-48.png`, `refinix-512.png`, `refinix-64.png` |
| `desktop/linux/` | [Desktop](forensic-release-followup.md) | `AppRun` |
| `desktop/linux/` | [Desktop](forensic-release-followup.md) | `com.refinix.desktop.policy`, `control.in`, `refinix.desktop` |
| `desktop/macos/` | [Desktop](forensic-release-followup.md) | `entitlements.plist` |
| `desktop/updates/` | [Desktop](forensic-release-followup.md) | `beta-feed.json`, `beta-root.json`, `internal-feed.json`, `internal-root.json` |
| `desktop/windows/` | [Desktop](forensic-release-followup.md) | `refinix.iss` |
| `docs/` | [Baseline](forensic-architecture.md) | `CODEBASE_MAP.md`, `PROJECT.md`, `README.md`, `devicespecifications.md`, `evaluation.md`, `model-catalog.md`, `releases.md`, `security.md`, `worker-operations.md` |
| `docs/` | [Baseline](forensic-architecture.md) | `workflow-diagram.html` |
| `docs/archive/` | History | `TechStack.md`, `architecture.md`, `beta-execution-handoff.md`, `beta-user-direction-2026-10-05.md`, `c03-repair-handoff.md`, `c04-ubuntu-build-handoff.md`, `c05-ubuntu-deployment-handoff.md`, `c06-distributed-execution-handoff.md`, `c07-c10-runtime-handoff.md`, `c08-dependency-plan.md`, `distributed-architecture-initial-plan.md`, `evaluation-prototype-history.md`, `handover-pack.md`, `prd.md`, `prototype-task-record.md`, `workflows.md` |
| `docs/images/` | Binary | `refinix-chat.png`, `refinix-code.png`, `refinix-documents.png`, `refinix-settings.png` |
| `docs/plans/` | [Supporting files](forensic-crosscheck.md) | `lan-peer-compute-spec.md` |
| `fixtures/` | [Supporting files](forensic-crosscheck.md) | `__init__.py` |
| `fixtures/c07/` | [Supporting files](forensic-crosscheck.md) | `__init__.py`, `make_scan.py`, `provenance.json`, `rehash.py`, `test_fixtures.py` |
| `fixtures/c07/code/` | [Supporting files](forensic-crosscheck.md) | `expected.json` |
| `fixtures/c07/code/pumpcheck/pumpcheck/` | [Supporting files](forensic-crosscheck.md) | `__init__.py`, `limits.py` |
| `fixtures/c07/code/pumpcheck/tests/` | [Supporting files](forensic-crosscheck.md) | `__init__.py`, `test_limits.py` |
| `fixtures/c07/documents/` | [Supporting files](forensic-crosscheck.md) | `expected.json`, `inspection-report.txt`, `sop-mech-014.txt` |
| `fixtures/c07/documents/` | Binary | `inspection-report-scan.pdf` |
| `frontend/` | [Supporting files](forensic-crosscheck.md) | `README.md` |
| `frontend/app/` | [Supporting files](forensic-crosscheck.md) | `app.js`, `markdown.js`, `refinix.css` |
| `frontend/app/` | [Supporting files](forensic-crosscheck.md) | `app.css`, `code.html`, `control.html`, `index.html`, `overrides.css`, `test-code-surface.cjs`, `test-composer.cjs`, `test-control-centre.cjs`, `test-conversations.cjs`, `test-models-card.cjs`, `test-proof-card.cjs`, `test-rendering.cjs`, `test-update-control.cjs` |
| `frontend/app/` | [Supporting files](forensic-crosscheck.md) | `fixture.html`, `fixture.js` |
| `frontend/app/assets/` | Binary | `refinix-mark.png`, `refinix-wordmark.png` |
| `frontend/design/` | [Supporting files](forensic-crosscheck.md) | `docs.html`, `site.html` |
| `frontend/design/` | [Supporting files](forensic-crosscheck.md) | `README.md`, `app.css`, `chat.css`, `chat.html`, `code.css`, `code.html`, `control.css`, `control.html`, `docs.css`, `documents.css`, `documents.html`, `onboarding-install.html`, `onboarding.css`, `onboarding.html`, `pairing.css`, `pairing.html`, `shell.js`, `site.css`, `tokens.css` |
| `frontend/design/assets/` | [Supporting files](forensic-crosscheck.md) | `README.md` |
| `frontend/design/assets/` | Binary | `About US.png`, `deity.png`, `evidence-loop.mp4`, `evidence-loop.webm`, `hero-loop.mp4`, `hero-loop.webm`, `hero-poster.jpg`, `intro video.mp4`, `intro-video-poster.jpg`, `intro.webm`, `logo-silver-src.jpg`, `pillar.png`, `refinix-mark.png`, `refinix-wordmark.png`, `rokunin-sync-logo.png`, `sun.png` |
| `frontend/design/assets/Brand/` | Binary | `refinix-logo-horizontal.jpeg`, `refinix-logo-stacked.jpeg` |
| `qualification-artifacts/macos/mac17-3-m5-16gb/` | [Supporting files](forensic-crosscheck.md) | `ollama-0.33.3-qwen3.5-4b-q4-k-m.json`, `ollama-0.34.2-qwen3.5-4b-q4-k-m-chat.json`, `ollama-0.34.2-qwen3.5-4b-q4-k-m-code-proposal.json` |
| `qualification-artifacts/macos/macos-applesilicon-metal-16g/` | [Supporting files](forensic-crosscheck.md) | `parity-llamacpp-b11390-metal-vs-ollama-2026-10-04.json`, `qualification-managed-b11390-metal-2026-10-05.json` |
| `reviews/` | [Baseline](forensic-architecture.md) | `OPEN_FINDINGS.md`, `codebase-audit.md` |
| `scripts/` | [Supporting files](forensic-crosscheck.md) | `build-site.sh`, `measure_performance.py`, `qualification_record.py`, `qualify_macos.py`, `qualify_update_journey.py`, `refinix`, `release_assemble.py`, `test_release_assemble.py`, `test_verify_public.py`, `update_repository.py`, `verify_public.py` |
| `scripts/` | [Supporting files](forensic-crosscheck.md) | `qualify_deb.py`, `qualify_execution.py`, `qualify_package_launch.py`, `qualify_sandbox.py`, `qualify_windows.py` |
| `scripts/` | [Supporting files](forensic-crosscheck.md) | `build-brand-assets.py`, `engine_parity.py`, `image-digests.py`, `install-hooks.sh`, `od03_runtime_comparison.py`, `qualify-ocr-worker.ps1`, `requirements-release.lock`, `setup-branch-protection.sh`, `test_build_site.py`, `test_ci_apt.py`, `test_od03_parser.py`, `test_qualify_execution.py`, `test_qualify_sandbox.py`, `test_refinix_launcher.py`, `test_workflows.py` |

### Remaining gates

Repeat the platform-specific and dependency-blocked cases in [the continuation ledger](forensic-continuation.md). Resolve R01, incomplete document policy and individual P2 release decisions with owners. Require evidence against a specific immutable build before acceptance. Keep native host, model, signing, installation, remote and deployment exercises under separate authorization.
