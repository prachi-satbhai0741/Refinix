# Batch 1 · Action identity and persistence

## PR 99 review · 17 December 2026

Combined clean LF verification covered 2,371 Python and 259 Node tests. After isolated retries, 2,555 passed, 75 skipped and zero failures or errors remained.

The combined review starts at `c53f4ac` on `yug`. The [verification ledger](forensic-verification.md#pr-99-review) records the run separately from the original batch below.

- `backend/coordinator/code_service.py:300,506,760,1320,1371` takes the database lock before the repository lock during disconnect. Job registration, cancellation by ID and removal use the database lock alone. Repository cancellation sets the event under the repository lock. Other service lock sections release it before database work. A valid reply arriving after stop now explicitly closes the local job and attempt before raising 409. The previous CodeError handler also handled this case. A cancelled validation returns a cancellation receipt and writes an audit event without replacing the latest validation with a failure.
- `backend/coordinator/db.py:723,727,1023,1097,2337,2981` serializes bulk calls, restricts cleanup tables to attachments and artifacts, discards malformed receipts without unlinking and retries transient failures individually. Empty or missing folded terms yield a zero-width span. Missing writes and missing or terminal launches are harmless. Launch events use the actual prior state. `backend/coordinator/server.py:1552` publishes only an existing event. No Python caller uses a direct `.cursor()` writer. Multi-statement writes still require the transaction lock.
- Regression locations under `backend/coordinator/` are `test_execution4c.py:326`, `test_sandbox_local.py:584`, `test_approvals.py:119,129,134,157` and `test_repo_windows.py:240`.

### R48 qualification

`backend/coordinator/winfs.py:56–60,479` retains FILE_LIST_DIRECTORY and excludes FILE_SHARE_DELETE on the connected root and each directory opened beneath it. Ancestors above that root are traversed by Windows during path resolution. SeChangeNotifyPrivilege does not grant list access to a directory explicitly opened for listing. A denied intermediate open stops the walk, releases the pinned root and never retries with metadata-only access.

The intermediate denial fixture simulates the API response. Native qualification still needs a standard non-admin Windows account with bypass-traverse enabled and a preconfigured NTFS tree. Verify direct child access succeeds through a traverse-only intermediate directory, then verify Refinix refuses that path. With list access granted, confirm the read succeeds and a second process cannot rename or delete each pinned directory until release. No ACLs or privileges were changed.

## Original batch record

15 December 2026 · Windows · yug · working tree based on ff9408f

**Implemented and tested locally. Release acceptance remains on hold.** This follows section 1 of the [forensic plan](forensic-plan.md), which groups findings differently from the earlier session log. R01 remains a product decision. Full access, approval lifetime and one-shot consumption rules are unchanged. No migration or dependency change.

## Changes and evidence

| Finding | Change | Local result |
|---|---|---|
| R77 | Serialize conversation binding and shared SQLite statement entry. Lock multi-row readers. Compound writes use transaction primitives under one owner. | A competing binding waited through rollback, then committed independently. The submit/delete race still refuses deletion. This does not prove isolation of arbitrary cursor iteration. |
| NC01 | Commit job, user turn, attachment bindings, matching draft removal and creation event together. Return job, chat, message and attachment IDs. Register the writer before launch. A failed start records a failed job and state event, returns the receipt with HTTP 503 and never relaunches automatically. | Injected failures at four persistence boundaries rolled back. A launch failure retained one turn, released the writer and allowed immediate retry without binding the files again. The HTTP success test now runs admission with a fake runner. UI reconciliation of failed sends stays in Batch 2. |
| NC05 | Chat, attachment and artifact removal commit cleanup intents in existing meta rows. Unlink only after commit. Retry at startup. Status and delete responses expose a pending count, and the UI warns on deferred removal. | Aborted chat and artifact deletes kept bytes. Second-file refusal, artifact refusal and interrupted acknowledgement recovered on retry or reopen. Cleanup uses coordinator roots and basenames. Keep pending records across rollback. |
| R02 | Filter expiration before ordering by request time and ID and taking 20 live approvals. | Twenty expired rows no longer obscure the fresh card. History remains stored. |
| R06 | Map job IDs to the actual Code cancellation events. Stop, Quit and install use coordinator job cancellation. Owned Quit refuses to close while writes remain, and admission is checked inside the counted interval. | Fake generation and validation observed cancellation. A busy writer blocked Quit. Interruptions during backup and after replacement recovered with Undo. Claimed writes drain or recover under their original authority. No live worker or actual install. |
| NC03 | Record mode selection separately. Its audit ID identifies the eventual write operation. Finish the operation and record its mode result together, preserving per-file evidence. Label old unbound applied-mode entries as legacy selections in the UI. | Pending, denial and backup failure produced no applied mode result. Completed and recovered operations produced one. Existing partial, stale, one-shot and Undo tests passed. |
| R41, R57, R82 | Bind delayed reads to viewer token, generation, conversation, repository and path. Preserve HTTP filename whitespace. Fold exclusion keys on every filesystem without changing the requested spelling. | A delayed project A response left B intact. Both leading-space and plain names returned their own bytes through the handler. Mixed-case reserved names were refused. |
| R48 | Require list access on every pinned Windows directory, with no delete sharing. A denied open fails closed. | On this Windows host the empty directory could be renamed during the old hold. With the fix it returned sharing violation 32 until release. Long Unicode paths, a locked target, real read/list/replace and junction refusal passed. Access denial was simulated. |

Before editing production code, seven Python regression methods exposed the queue, name, rollback, launch, cancellation, audit and directory-hold failures. The JavaScript delayed-refresh test painted the wrong project. All eight now pass. Further regressions cover the recovery and drain cases above.

## Clean LF verification of the uncommitted fixes

15 December 2026 · Windows · Git 2.49.0.windows.1 · Python 3.13.2 · Node 22.17.1

**Scope.** A fresh, detached local clone of `ff9408f76974a3b854189ee68a7ade45539ab06b` used the [Batch 0 LF procedure](forensic-batch-0.md#reproduction). All 412 tracked files matched their Git blobs before applying changes. The run copied only the 15 changed files under backend, desktop and frontend, including the tests, converting CRLF to LF in the copy. No review files from the working tree were overlaid. The clone retained the committed C07 manifest and payloads.

The SHA-256 of `git diff --binary HEAD -- backend desktop frontend` was `0dd4b9b4dd50973dc2ea93bb71fd59891cfcbb69f4516e71f32e9bf76b09498b` in both directories. The verification harness also compared each overlaid file with its LF-normalized source. All 370 index-LF files were LF in the test tree. The patch and the original workspace's 267 tracked files under backend, desktop, frontend and fixtures were checked again after testing.

| Scope | Ran | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Coordinator, 33 modules | 1529 | 1490 | 0 | 0 | 39 |
| Desktop, updates, archive, release, credentials | 308 | 294 | 0 | 0 | 14 |
| Worker, contracts and deployment simulations | 378 | 358 | 0 | 0 | 20 |
| Six script modules | 75 | 73 | 0 | 0 | 2 |
| C07 checkout | 33 | 33 | 0 | 0 | 0 |
| Site, launcher and APT simulations | 14 | 14 | 0 | 0 | 0 |
| Node | 249 | 249 | 0 | 0 | 0 |
| **Total** | **2586** | **2511** | **0** | **0** | **75** |

**How to interpret the totals.** The [Batch 0 selections](forensic-batch-0.md#commands-and-diagnostic-boundaries) were rerun from the overlaid checkout, including the three guarded coordinator ranges. Each method counts once. The independent 34-method byte run passed all 33 C07 methods and the desktop checkout method. The latter replaces a skip in the grouped desktop process. The only changes from the original workspace totals are the two byte checks passing.

- The sandbox denied temporary hard-link and junction creation. The four affected methods passed in the same LF copy on an authorized retry outside the sandbox. Tests requiring unavailable symlink privileges remain skipped.
- Three grouped runs of 346 methods produced one, three and three worker package staging rename errors respectively (WinError 5). A shorter path outside the sandbox did not eliminate them. The package module alone passed 38 with one skip. Splitting the groups exposed 11 path creation errors (WinError 3) under the long redirected sandbox temp path. The final 217-method worker run outside the sandbox using the normal Windows temporary directory passed 199 with 18 skips. Separate contract and deployment selections passed 21 and 106 respectively, with two deployment skips. The intermittent rename cause remains unresolved. The totals use the separate runs and count no duplicate retries.
- The 32 worker and guard simulations and 14 exporter, launcher and APT simulations used the previously documented Windows adapters. The shell checks ran outside the sandbox with fake commands. These results do not qualify real host operations. Desktop inventory, three workflow permission checks, contract export and source diff whitespace checks also passed.
- The [108 previously excluded methods](forensic-continuation.md#reconciliation-to-source) remain separate from skips. Two create Git commits. The other 106 depend on missing TUF tooling or Debian facilities. Neither tuf nor securesystemslib was available to the test interpreter. No installs, live model calls, deployments or remote-device checks were performed.

## Original workspace offline run

Python 3.13.2 and Node 22.17.1. Same method-count convention and [suite selection](forensic-batch-0.md#commands-and-diagnostic-boundaries) as Batch 0. Repeated selections replace earlier outcomes. Each method counts once.

| Scope | Ran | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Coordinator, 33 modules | 1529 | 1490 | 0 | 0 | 39 |
| Desktop, updates, archive, release, credentials | 308 | 293 | 1 | 0 | 14 |
| Worker, contracts and deployment simulations | 378 | 358 | 0 | 0 | 20 |
| Six script modules | 75 | 73 | 0 | 0 | 2 |
| C07 checkout | 33 | 32 | 1 | 0 | 0 |
| Site, launcher and APT simulations | 14 | 14 | 0 | 0 | 0 |
| Node | 249 | 249 | 0 | 0 | 0 |
| **Total** | **2586** | **2509** | **2** | **0** | **75** |

- Ran the guarded coordinator ranges and desktop selections from Batch 0. After final cleanup and recovery changes, repeated test_approvals, test_conversations, test_coordinator, test_documents and test_execution4c. The 276 methods had five skips. All 249 Node tests passed with the final viewer and cleanup changes.
- Windows blocked temporary hard links and a junction in the sandbox. All four affected methods passed on isolated authorized rerun. Git Bash initially failed to initialize. The [32 fake guard and wrapper checks](forensic-worker-followup.md) and [launcher and package-manager simulations](forensic-transcript.md) passed outside the sandbox. No real host commands were applied. Two temporary worker staging renames intermittently returned access denied in different runs. The final worker package module passed 38 with one skip. A transient loopback disconnect in the install refusal test did not recur in the focused and final runs.
- **Two pre-existing failures reproduced in this workspace.** Both passed separately in the [clean Batch 0 checkout](forensic-batch-0.md#clean-lf-verification) without the Batch 1 edits. The standalone desktop checkout check found 140 index-LF paths with CRLF working bytes. Its result supersedes the combined-run skip. C07 TestProvenance reported seven digest mismatches in one method. All 33 C07 methods passed separately on a temporary copy populated from HEAD. No hashes or checkout bytes were normalized to pass these checks.
- The [108 prior exclusions](forensic-batch-0.md#reconciled-outcomes) remain outside the run, including tests that create commits and missing TUF or Debian prerequisites. Skips are separate. No installations, migrations, live model requests, deployments, hosted workflows or remote-device checks.

## Remaining acceptance work

Verify Linux descriptor traversal, both macOS volume case modes and native Windows restricted ACLs on supported builds. Repeat quit and installation races with the packaged shell and inspect approval and cleanup notices in native webviews. Before rollback, stop admission and drain pending writers. Preserve the database, pending cleanup intents, approval records and backups. Older builds cannot be assumed to drain the new metadata. R01 still needs an explicit product decision.
