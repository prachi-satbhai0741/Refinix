# Continuation results and residual qualification work

This is the pre-remediation baseline. See the [Batch 0 run](forensic-batch-0.md) and [Batch 1 results](forensic-batch-1.md) for subsequent outcomes.

14 December 2026 · yug · cc5de37dd76f8fb9bf68a6365982a3f200174ad0

**Hold release acceptance.** The continuation closes the outstanding module inventory and exercises the offline suites available under the current controls. It does not qualify a package. The [historical matrix](forensic-matrix.md) retains all 91 dispositions. The [register](forensic-findings.md) now includes eight additional confirmed findings for a total of 21. The [plan](forensic-plan.md) assigns each to a batch. No source corrections were applied.

## Test accounting

Counts refer to completed method outcomes, including skips. Parent methods are counted once when several subtests fail. This table uses the final comparable run of each case. Platform simulations are identified explicitly. It excludes exploratory probes, partial processes, duplicate runs and the earlier checkpoint totals. Tests that passed only with diagnostic changes to assertions, inputs or signal semantics retain their unmodified outcome.

| Scope | Ran | Passed | Failed | Errored | Skipped |
|---|---:|---:|---:|---:|---:|
| [Coordinator, 33 modules](forensic-coordinator-results.md) |1507|1453|0|24|30|
| [Desktop, release and update selections](forensic-release-followup.md) |297|276|1|8|12|
| [Archive TestInspect repeat](forensic-coordinator-results.md) |6|4|1|0|1|
| [Contracts, worker and deployment](forensic-worker-followup.md) with three guard retries |378|351|9|0|18|
| [Six script modules](forensic-crosscheck.md) |70|68|1|1|0|
| [C07 checkout](forensic-crosscheck.md) |32|30|2|0|0|
| [Adapted website, launcher and APT](forensic-crosscheck.md) |14|13|1|0|0|
| [Frontend Node](forensic-crosscheck.md) |248|248|0|0|0|
| **Total** |**2552**|**2443**|**15**|**33**|**61**|

**One additional attempted test terminated Python.** NT05 in desktop/test_update_apply.py:726 is separate from the 2,552 completed outcomes. The remaining selections ran in a fresh process. No native Windows update was performed.

- **Failures.** One checkout line-ending assertion, one NT01 archive case, nine POSIX signal cases, one workflow signing-material simulation, two C07 methods and one site layout assertion. The last includes Windows separators in asset paths. Four signing subcases failed again under Git Bash. No conclusion about actual signing on Linux. Seven worker checks passed separately with fake signals, without exercising deadlines.
- **Errors.** Five coordinator symbolic-link setups, eighteen Linux-specific validation methods and one NT04 proposal fixture. Eight more release archive methods and one toolkit workflow method could not create symbolic links. The errors include fixture and platform limitations. They do not establish 33 application defects.
- **Retries.** Real temporary Windows hard links and a junction passed independently outside the sandbox. Symbolic link creation still failed. The three earlier TestClusterGuard timeouts all passed in 84.723 seconds together at the same per-subprocess limit with simulated commands. This supersedes only the three timeout entries in the worker chapter. The worker count includes 32 adapted shell methods. The website, launcher and APT row adds 14 adapted methods. These 46 cases are not native POSIX evidence.
- **Runtime boundary.** One interrupted worker harness could have reached a read-only loopback health endpoint before fake import precedence was corrected. The test had no eligible target profile. No live inference is evidenced. The corrected harness asserted the fake module path. The coordinator guard restricted parent socket calls to local fixtures, including the separate fake engine process range. No external service qualification is claimed.

## Reconciliation to source

The [inventory](forensic-coverage.md) covers all 389 tracked paths. The [transcript](forensic-transcript.md) supplies structural scans and the [cross-checks](forensic-crosscheck.md) cover support tools, public design, workflow definitions, fixtures, package evidence and UI ordering. See [coordinator scope](forensic-coordinator-followup.md), [release scope](forensic-release-followup.md) and [worker scope](forensic-worker-followup.md) for the module traces. This is file-level review with focused control-flow analysis and execution. It cannot establish that every statement or interleaving was covered.

The scan found 2,413 Python definitions named test_* in 74 test paths. Subtract the test_ocr_profile helper and six deliberately failing pumpcheck sample methods run by the enclosing fixture harness. Add seven inherited executions in test_execution4b. This gives 2,413 Python selections. Of those, 2,304 returned outcomes, one crashed and 108 did not run. The eight Node files added 248 outcomes. No duplicate credit for the nested pumpcheck test runs.

| Python selections outside the run | Count | Reason and required next evidence |
|---|---:|---|
| desktop/test_build.py autocrlf fixture constructors |2|They initialize and commit in temporary repositories. No commits authorized. Verify on a separately approved disposable checkout. The read-only byte comparison below ran here. |
| desktop/test_deb_root.py |31|Shared signed-feed fixture and Debian facilities unavailable. Require locked tooling and Linux tests with simulated package manager before any real native drill. |
| backend/coordinator/test_update_install.py |25|Base requires repository.init and trust metadata. No TUF or securesystemslib present. |
| backend/coordinator/test_updates_beta.py |29|Signed beta publisher and prior-client cases need the missing tooling. Recheck freshness, rotation and compatibility against the lock. |
| backend/coordinator/test_updates.py |21|Base signed metadata fixture unavailable. The independent version test ran. |

**Byte evidence.** All 389 working files matched their Git index blob either directly (249) or after CRLF-to-LF comparison in memory (140). git ls-files --eol confirmed 140 index-LF checkout-CRLF paths despite .gitattributes. Seven C07 manifest digests failed in the worktree and all matched using committed bytes. The NT02 comparison failed in both. Do not regenerate the provenance manifest from this checkout. Retain exact-byte release checks and verify a fresh normalized candidate without changing user files.

**Remaining decisions.** Keep R01 on hold for the owner. Establish whether partial report output can ever be saved and how omissions are presented. Require native macOS signing and clean environment checks for NR03/04, Windows process and filesystem qualification for NT05 and R48, real Ubuntu control checks for R07/08 and a separate mesh gate including R36. Native device UI, live model quality, actual resource enforcement, external provenance, signed update recovery and release acceptance remain unverified. Offline simulation cannot replace them.

## Final repeat commands

The first command used the same isolated Git Bash interpreter and synthetic workflow material. The second used the worker chapter's exact PowerShell shim with only the suite selection replaced as shown. Both were approved retries after the sandbox prevented the required native operations. No host rules were applied.

```powershell
$env:PATH="C:\Program Files\Git\usr\bin;$env:PATH";python -B -m unittest scripts.test_workflows.TestPins.test_ubuntu_exposes_only_its_toolkit_bindings scripts.test_workflows.TestFeedWorkflows.test_temporary_signing_keys_are_private_and_removed_on_exit 2>&1 | Select-String 'FAIL:|ERROR:|Error:|Ran |^OK|^FAILED'
```

```python
 suite=unittest.TestSuite(host.TestClusterGuard(n) for n in ('test_apply_twice_does_not_stack_rules','test_removal_reports_what_it_removed','test_rules_are_tagged_for_surgical_removal'))
```
