# Desktop, packaging and update follow-up

At cc5de37 on Windows. This chapter extends [release](forensic-release.md) and [coverage](forensic-coverage.md). Scope includes every desktop module and its package inputs, coordinator update, archive, credential and release modules. Coverage means structural enumeration, inspection of the named behavior, cross-file comparison and selected offline execution. It does not assert exhaustive branch execution.

## Two additional findings

**NR04 · P2 CONFIRMED · Local macOS setup omits required runtime dependencies.** High confidence in the missing inputs. Native outcome untested. desktop/README.md:111–148 points to desktop/setup-macos.command:13–29. A clean local developer build creates an isolated environment, installs the build lock and downloads and installs requirements-macos.lock, whose only nested lock is requirements-build-macos.lock. Neither supplies psutil, tuf, securesystemslib or urllib3. desktop/setup_py2app.py:116–143 lists those imports explicitly. pip check concerns installed package dependencies and cannot establish that this application's explicit list can be imported. Expect a missing module during packaging or use, with no claim about which fails first. An existing environment might conceal the omission. desktop/packaging_plan.py:350–355 and .github/workflows/package.yml:57 already include backend/requirements-runtime.lock. Therefore block reliance on this local recipe, without inferring the same omission in packaged CI. test_packaging uses a stub setup and test_dependency_pins compares declarations. Neither builds that isolated environment. Small correction in batch 3 with R16. Derive the command's download and install inputs from the same platform plan or retire the outdated entry point explicitly. Preserve hash enforcement, offline installation from the prepared wheel folder and local Python compatibility. Compare both lock sets in a regression, then qualify a fresh macOS environment with explicit import checks and launch before updating the handoff. Do not replace an existing local build until its successor passes.

**NT05 · P2 CONFIRMED · Windows test process terminates in helper cleanup.** High confidence, Windows Python 3.13.2. desktop/test_update_apply.py TestProcesses.test_the_workspace_lock_is_not_inherited_by_a_started_helper launches a temporary sleeping Python child through desktop/update_apply.py System.spawn. Lines 724–727 kill the child by PID and pass that numeric PID to os.waitpid. Windows expects a process handle there. The ChildProcessError handler did not protect the runner. The isolated diagnostic below showed a subprocess ResourceWarning then Windows fatal exception 0xc0000008 at line 726, exit −1073741816. The remainder of the suite cannot be credited after that termination. This is a test cleanup problem, with no demonstrated failure of production lock ownership. Batch 0 with R16, small change. Retain the real Popen in a test-local wrapper, terminate and wait on that exact child with a timeout and bounded fallback. Avoid changing production inheritance or signalling a reused PID. Verify the lock can be taken again while the child lives, child exit and cleanup succeed, and a subsequent test executes under Windows and POSIX. Gate adoption of the full routine suite on this repair. Separate native installation qualification remains required.

## Functional coverage

Paths in this table are relative to desktop unless indicated otherwise.

| Paths | Evidence and boundary |
|---|---|
| README.md, TESTING.md.in, __init__.py, __main__.py:34,59, refinix.py:32–69 | Package marker, development options versus packaged arguments, canonical state lock, second launch, pre-open recovery, headless termination, source digest and package hash in handoff. Previous device observations do not qualify this checkout. |
| lifecycle.py:172–304,341–503,538–800, shell.py:43–210,311–455,964–995, qualify_control.py:41–60 | Workspace identity before reuse, engine ownership, model readiness, toolkit choice, bridge and shutdown. Disposable qualification switch and simulated requests. R63 and R89 remain open. |
| build.py:96–269,362–540,581–747,771–1094,1128–1383, packaging_plan.py:170–309,350–430 | Digest inputs, retention and reuse, engine trimming, minimum OS, signing, checkout and finalization. Tests exercise synthetic packages and platform decisions. R29 remains open. |
| refinix.spec, setup_py2app.py, setup-macos.command, engine/fetch.py:62–174, engine/engine-pins.json | Staged imports, frontend, update configuration and PDFium resources, macOS setup divergence NR04. b11390 five archives covering Mac arm64 and CPU/Vulkan alternatives on Linux and Windows, size and digest check before promotion, path and link checks. No fetch. |
| packaging-tools.json, python_runtime.py:63–165, python-version-windows.txt, requirements-desktop.txt, requirements-{linux,macos,windows}.lock and requirements-build-{linux,macos,windows}.lock | Release Python pins 3.13.16 for Mac and Windows, legacy text says 3.12.10. Runtime digest and publisher checks, separate Inno tool minimum and WebView2 artifact pin. Platform locks have 8/20/12 direct pins and 8/26/14 SHA-256 entries respectively. Build locks have 5/1/7 direct pins and equal hash counts. Common pywebview 6.2.1. Counts exclude nested lock references. No artifact, provenance or redistribution clearance inferred. |
| icons/*, linux/AppRun, linux/refinix.desktop, linux/control.in, linux/com.refinix.desktop.policy, macos/entitlements.plist, windows/refinix.iss | Asset tests cover icon dimensions and families. Launcher delegation, GTK dependencies, four privileged modes, macOS signing input (NR03), per-user Windows setup and runtime prerequisite. No GUI, privilege elevation or tool execution. |
| updates/{beta,internal}-{feed,root}.json, backend/coordinator/updates.py:167–367,550–1551, tuf_offline.py:41–122, release.py:100–202 | HTTPS beta metadata and package hosts versus local internal folder. Parsed distinct version 1 roots with one-of-one thresholds in each of four roles. Declared expiration 2027-10-10 beta and 2027-10-07 internal. No signature validation implied. Checked evidence retention, release maturity and role linking. NR02 remains open. |
| backend/coordinator/app_archive.py:88–260,339, install_methods.py:313–337, credentials.py:211–304 | Member, link, tree, bundle and installation prerequisite checks. Platform credential adapters exercised through fake calls, including real ctypes marshalling. NT01 and R74 retain their narrower scopes. |
| install_check.py:29–52, update_apply.py:121–228,444–677,715–1267, update_windows.py:141–319, deb_root.py:156–425,462–749,799–1045 | Listing and installed identity, journal ownership, quiescence, handoff, supervised commit, resumption, per-platform rollback, job and registration handling, root package admission and repair. Simulated failures exercise coordinator state. R22, R69 and NR01 still need native gates. |

## Execution record

Commands from repository root. The following environment prefix was used per invocation. Select-String filtered build output for errors and totals. Runner counts are tests, failures, errors and skips in that order. A runner process exit alone is insufficient evidence.

```powershell
$env:PYTHONDONTWRITEBYTECODE="1";$env:PYTHONUTF8="1";$env:REFINIX_NATIVE_WINDOWS="0";$env:OLLAMA_BASE_URL='http://127.0.0.1:1';
python -B -m unittest desktop.test_build.TestLane desktop.test_build.TestInputs desktop.test_build.TestReuse desktop.test_build.TestEngineTrim desktop.test_build.TestIdentity desktop.test_build.TestMacFloor desktop.test_build.TestWebView2InTheWindowsSetup desktop.test_build.TestChannelsAndLabels desktop.test_build.TestCheckoutKeepsTheCommittedBytes.test_this_checkout_kept_the_stored_line_endings desktop.test_packaging backend.coordinator.test_app_archive.TestExtract backend.coordinator.test_app_archive.TestVerifyBundle backend.coordinator.test_updates.TestVersions 2>&1 | Select-String -Pattern 'ERROR:|FAIL:|[A-Za-z]+Error:|Ran [0-9]|^OK|^FAILED|skipped ' | ForEach-Object {$_.Line.Substring(0,[Math]::Min(200,$_.Line.Length))}
```

100 ran. 89 passed, three skipped and eight methods errored. Nine error records because one method errored in two subtests. All nine showed WinError 1314 attempting temporary symlink creation in TestExtract or TestVerifyBundle, before downstream Mac assertions. The existing-destination refusal passed. Two Mach-O tests are platform gated. The third skip is consistent with the checkout gate, the only remaining skip branch in these selections. Its standalone repeat below failed. Use the repeat for that method.

The following wrapper ran with each of the argument lists below, each invocation in a separate process with the same prefix.

```powershell
@'
import unittest,sys,io
for mod in sys.argv[1:]:
 print('start',mod,flush=True)
 suite=unittest.defaultTestLoader.loadTestsFromName(mod)
 result=unittest.TextTestRunner(stream=io.StringIO()).run(suite)
 print('counts',result.testsRun,len(result.failures),len(result.errors),len(result.skipped),flush=True)
 for case,msg in result.failures+result.errors:print(case.id(),msg.splitlines()[-1][:160],flush=True)
 for case,msg in result.skipped: print(case.id(),msg[:65],flush=True)
'@ | python -B - $modules
```

Assign $modules from each line using PowerShell's -split ' '.

```text
desktop.test_dependency_pins desktop.test_engine_fetch desktop.test_qualify_control desktop.test_lifecycle desktop.test_review_fixes desktop.test_update_apply desktop.test_update_methods
desktop.test_update_windows_native desktop.test_install_flow backend.coordinator.test_credentials backend.coordinator.test_release backend.coordinator.test_update_quiesce backend.coordinator.test_windows_durability
desktop.test_update_methods
desktop.test_build.TestCheckoutKeepsTheCommittedBytes.test_this_checkout_kept_the_stored_line_endings desktop.test_update_apply.TestInstall desktop.test_update_apply.TestLaunchGate desktop.test_update_apply.TestProcesses.test_a_reused_pid_or_other_start_time_is_never_signalled desktop.test_update_apply.TestProcesses.test_the_swap_exchanges_two_apps_in_one_step desktop.test_update_apply.TestResume desktop.test_update_apply.TestRollback
```

- First invocation completed five modules with 4, 3, 3, 49 and 16 passes respectively, totaling 75. update_apply interrupted the process, so update_methods ran separately.
- Second invocation yielded 5 native Windows skips, 10 simulated install flow passes, 42 fake credential passes, 13 release passes and one dpkg skip, 3 quiescence passes and 3 Windows durability simulation skips on Windows. 68 passes and 9 skips.
- Third invocation yielded 13 simulated Windows and Debian method passes.
- Fourth invocation repeated the checkout check. It failed with a long diff. Separate git ls-files --eol showed 140 index LF/worktree CRLF entries. No normalization performed. The remaining 32 update_apply selections gave 8 + 6 + 1 + 10 + 6 passes and one macOS-only swap skip.

**Reconciled totals** across 297 selected methods with completed outcomes, taking the later checkout result once, are 276 passed, 1 assertion failure, 8 methods with environment errors and 12 skipped. NT05 terminated its interpreter separately, yielding 298 attempted methods when included. This chapter counts independently of the earlier checkpoint.

Earlier uncounted combined attempt and isolated diagnostic follow. No double credit for completed methods in retries.

```powershell
python -B -m unittest -v desktop.test_dependency_pins desktop.test_engine_fetch desktop.test_qualify_control desktop.test_lifecycle desktop.test_review_fixes desktop.test_update_apply desktop.test_update_methods desktop.test_update_windows_native desktop.test_install_flow backend.coordinator.test_credentials backend.coordinator.test_release backend.coordinator.test_update_quiesce backend.coordinator.test_windows_durability 2>&1 | Select-String -Pattern 'ERROR:|FAIL:|[A-Za-z]+Error:|Ran [0-9]|^OK|^FAILED|skipped ' | ForEach-Object {$_.Line.Substring(0,[Math]::Min(200,$_.Line.Length))}
$env:PYTHONDONTWRITEBYTECODE="1";$env:PYTHONUTF8="1";$env:REFINIX_NATIVE_WINDOWS="0";$env:OLLAMA_BASE_URL='http://127.0.0.1:1';python -B -X faulthandler -m unittest -v desktop.test_update_apply 2>&1 | Select-Object -Last 24; $LASTEXITCODE
```

## Exclusions

Two test_build checkout constructors create and commit throwaway Git repositories, outside the no-commit instruction. test_deb_root (31 methods), test_update_install (25), test_updates_beta (29) and remaining test_updates (21) depend on unavailable signed-feed tooling, platform-specific facilities or both. test_updates.TestVersions ran separately in the build group. The prior [archive inspection](forensic-coverage.md#archive-test) covers five TestInspect methods. The remaining real review package case needs external package bytes. No installs, real credential stores, signing keys, live updates, model calls or native registration changes.
