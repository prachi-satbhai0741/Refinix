# Refinix forensic audit and continuation

**[Batch 6 · release decision](forensic-batch-6.md) — hold Windows, macOS and Ubuntu.** Release evidence now ties the package, source and hosted checks together. Of 2,770 offline tests, 2,695 passed and 75 skipped. There were no failures. A further 112 methods were excluded. No designated immutable candidate has native acceptance. Earlier results below are historical.

**[Batch 5](forensic-batch-5.md) · original run before [PR #104 cleanup](forensic-batch-5.md#pr-104-follow-up).** Sandbox and optional worker changes cover 25 findings. After one isolated guard retry, 2,673 of 2,748 offline tests passed and 75 skipped. Another 112 methods remain excluded. Verified test counts are unavailable, so qualification remains withheld. R36 needs real cluster evidence.

**[Batch 4 and PR #103](forensic-batch-4.md#pr-103-defensive-fixes) · merged 20 December 2026.** The 18 model lifecycle findings include follow-up fixes for thread startup, response cleanup, admission bounds and menu behavior. After one isolated guard retry, 2,633 of 2,708 tests passed and 75 skipped. Another 112 methods were excluded. Native runtime, transfer and WebView qualification remains open.

**[Batch 3](forensic-batch-3.md) · 18 December 2026.** Package verification, build identity and recovery changes passed local LF verification after retries. Of 2,665 outcomes, 2,590 passed and 75 skipped. Another 111 methods remain excluded. R14 and R75 are deferred until pairing work resumes. Signed-feed and native release gates remain open.

**[PR #99 verification](forensic-verification.md#pr-99-review) · 17 December 2026.** Combined clean LF verification covered 2,371 Python and 259 Node tests. After isolated retries, 2,555 passed, 75 skipped and zero failures or errors remained. The [Batch 1 review](forensic-batch-1.md#pr-99-review--17-december-2026) covers cancellation, locking, cleanup and R48. The [Batch 2 review](forensic-batch-2.md#pr-99-review--17-december-2026) covers prompt fidelity, worksheet errors and PDF lifetime. Native qualification, timing variability and 108 excluded methods remain open. Earlier counts below are historical.

**[Batch 2 results](forensic-batch-2.md) · 17 December 2026.** Request binding, document coverage and UI fixes passed local LF verification after retries. Of 2,617 outcomes, 2,542 passed and 75 skipped. Native platform and release gates remain open.

**[Batch 1 clean LF results](forensic-batch-1.md#clean-lf-verification-of-the-uncommitted-fixes) · 15 December 2026.** The uncommitted 15-file patch passed both byte checks. Across 2,586 offline outcomes, 2,511 passed and 75 skipped, with no remaining failures or errors after retries. Windows worker staging renames were intermittent. The 108 excluded methods and platform qualification remain open.

**[Batch 0 clean LF follow-up](forensic-batch-0.md#clean-lf-verification) · 15 December 2026.** Both previously failing checks passed in repeated clean LF checkouts of ff9408f. The desktop checkout test and all 33 C07 methods passed without skips. All 412 tracked files matched Git. Both failures reproduced in the original workspace, where 140 paths retain CRLF. The full-suite totals below describe that workspace.

**[Batch 1 working-tree results](forensic-batch-1.md) · 15 December 2026.** Of 2,586 offline outcomes, 2,509 passed, two failed, none errored and 75 skipped. Both failures were specific to the original checkout in the follow-up comparison. R01 is undecided and platform acceptance remains outstanding.

**[Batch 0 verification update](forensic-batch-0.md) · 15 December 2026.** Across 2,565 completed outcomes, **2,488 passed, two failed, none errored and 75 skipped**. The two remaining failures detect checkout line endings and fixture byte drift. The Windows helper test completed without a crash. Fourteen additional host-dependent checks now report explicit skips. Native and hosted evidence remains outstanding. Production files were left untouched.

14 December 2026 · yug · cc5de37dd76f8fb9bf68a6365982a3f200174ad0

**Hold standalone release acceptance.** The strongest reason is loss of correspondence between what a user selected, what the coordinator actually processed and what the saved result says happened. The risks affect ordinary offline workflows. Packaging and recovery also need independent evidence before promotion. Keep distributed execution separately deferred. No implementation, policy change or release action is part of this assessment.

## Decisions for review

| Priority | Evidence and consequence | Required outcome |
|---|---|---|
| Bind the user's action to the right data | R31–33 and R89 span chat switches, pending attachment refresh, send and native selection. The visible conversation can disagree with the destination or inputs. | Keep the original conversation and selected inputs fixed through admission. Reject a stale operation visibly. Preserve a recoverable draft. |
| Preserve source identity through export | R18–20 and NC02/04. A scripted flow continued with a reference when the inspection report was unreadable. Omission warnings can disappear from saved output. | Require the primary report. Record what actually reached the prompt. Carry omissions into every result or refuse incomplete work. |
| Protect local state | R77's temporary transaction survived rollback after another thread committed. NC05 restored two attachment records with only one file left after simulated deletion failure. NC03 can announce an applied action prematurely. | Isolate transactions, make deletion recoverable and record success only after durable changes. |
| Requalify filesystem and execution guarantees | R48 allowed an empty directory rename during a Windows handle hold. This establishes a broken assumption. Outside access was neither attempted nor established. R82 concerns case matching. R07/08 reach standalone Ubuntu validation. R56 needs concurrent PDF testing. | Require native evidence for path identity, policy parity, bounded validation and renderer isolation before enabling affected features. |
| Tie distribution to immutable evidence | R12, R22, R27, R29, R69 and NR01/02 cover public verification, build identity and recovery. R63 affects runtime launch settings. | Independently bind every result to the shipped bytes. Prove rollback and local runtime boundaries on each target. |
| Keep remote ownership explicit | R09/10, R24–26, R37, R67 and NW01 concern active work, revocation, result publication and final approval. R36 remains provisional. | Require one current owner at each transition. Demonstrate safe recovery and isolation on authorized disposable infrastructure before enabling mesh. |

## Engineering assessment

The coordinator's canonical store, explicit approvals, typed attempts, bounded packages and distinct qualification records are useful foundations. Preserve them. Across UI, database, worker and update paths the same failure recurs when a later step relies on an earlier observation after the underlying object or owner can change. A second pattern is loss of evidence when a detailed result becomes a short status, saved note or proof card. Targeted corrections at those transitions have clearer acceptance tests than a redesign.

The [historical matrix](forensic-matrix.md) accounts for **91 IDs** including withdrawn R01. There are 87 confirmed, one partially fixed (R77), one false positive on the tested interpreter (R74), one policy decision (R01) and one inconclusive (R36). Reassessment gives 25 confirmed P1, one provisional P1, 53 P2, ten P3 and two unscored. No P0 assigned. The [independent register](forensic-findings.md) adds 21 distinct findings, one P1 in deferred execution, fourteen P2 and six P3. A source-confirmed mechanism can still have unknown incidence or unverified native impact.

The **pre-remediation** [continuation ledger](forensic-continuation.md) records **2,443 passes, 15 failures, 33 method errors and 61 skips** across 2,552 completed outcomes. One additional Windows test terminated Python in helper cleanup. The total includes 46 adapted cases. The Batch 0 results above supersede that run. The eight additional findings include out-of-order Settings rendering, invalid macOS entitlement XML, missing dependencies in local macOS setup and the Windows test crash. An early SQLite probe may have left a temporary fixture. An interrupted worker harness may have reached the read-only local runtime health endpoint. No live inference or installed-release acceptance is claimed.

## Reading order and action

1. [Architecture, trust boundaries, 17 workflows and shared causes](forensic-architecture.md). Read the matrix alongside [core](forensic-core.md), [models](forensic-models.md), [release](forensic-release.md) and [worker](forensic-workers.md) evidence.
2. [Coverage, qualification matrix and continuation](forensic-coverage.md) links the command ledgers and inventories 389 tracked paths. For the strongest local observations see [integration](forensic-integration.md), [persistence](forensic-persistence.md) and [fault injection](forensic-verification.md).
3. [Remediation batches and release criteria](forensic-plan.md). Establish reliable test discovery first. Correct action identity, storage and document fidelity. Start independent package verification work in parallel. Qualify runtime operations and Ubuntu validation before shipping those features. Keep the worker gate independent of desktop adoption. Decide R01 explicitly before changing approval semantics.

All 389 tracked paths have a coverage classification. First-party module review and the permitted offline pass are complete at the stated depth. A further 108 Python selections need missing dependencies, a different platform or permission to create disposable Git commits. Real-device, live model, package, update and infrastructure qualification remain open. The working tree has 140 pre-existing CRLF differences from stored bytes. No line endings, production sources, existing review history or protected contracts were changed.
