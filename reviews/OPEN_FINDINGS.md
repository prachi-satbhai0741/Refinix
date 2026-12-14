# Refinix Open Audit Findings (Triage Index)

Compact index of the **90 retained findings (6 P1, 84 P2)** from [`codebase-audit.md`](codebase-audit.md) (baseline commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`, updated Sessions 25–27 on `aditya`).
Read the full forensic evidence and exact line references in `codebase-audit.md` only for the specific IDs you are fixing.

> **Withdrawn:** `R01` (post-approval expiry lifetime) is withdrawn pending a product policy decision — do not implement as a bug.
> **Execution Protocol:** Reason through each finding against live code before editing, pair coupled fixes (`R14`+`R75`, `R12`+`R13`+`R76`, `R71`+`R80`+`R81`), add binary regression tests, and run an end-to-end workflow audit after each batch to catch cross-step workflow regressions.

## 1. P1 Blockers (6)

| ID | Scope | Summary | Audit Line |
| :--- | :--- | :--- | ---: |
| **R07** | Deferred worker | Concurrent sandbox validations can erase each other's recovery journal | L140 |
| **R09** | Deferred worker | Worker capacity fills permanently when completed-event logs expire | L157 |
| **R10** | Deferred worker | Recovered worker execution reuses event sequence numbers | L166 |
| **R12** | Standalone Beta | Public release verification can overwrite arbitrary local files | L185 |
| **R48** | Standalone Beta | Zero-access directory handles do not pin Windows path components against replacement | L985 |
| **R74** | Standalone Beta / Windows | Windows Credential Manager passes an unreferenced temporary buffer to `CredWriteW` | L2432 |

## 2. Standalone Beta P2 Findings (65)

| ID | Summary | Audit Line |
| :--- | :--- | ---: |
| R02 | Expired approval rows hide fresh pending approvals | L100 |
| R03 | Shared Excel formulas lose their cached-value warning | L108 |
| R04 | Workbooks beyond the sheet limit are silently incomplete | L116 |
| R05 | Retrieval's global limit defeats its per-source fairness | L124 |
| R06 | Quit and update installation do not cancel active Code work | L132 |
| R13 | Public verification can pass without downloading any release file | L194 |
| R14 | macOS credential storage exposes a reversible secret in process arguments | L202 |
| R15 | Attachment history labels files read even when extraction never succeeds | L212 |
| R16 | Main CI omits most desktop regression suites | L220 |
| R17 | Small-context models are marked compatible with no room for a prompt | L228 |
| R18 | A failed inspection report silently promotes a reference into the report role | L334 |
| R19 | Approval-note artifacts lose the warning that only part of the report was supplied | L342 |
| R20 | Successful PDF approval-note generation fails after the file is recorded | L350 |
| R21 | General document generation keeps the oldest history and drops the latest corrections | L358 |
| R22 | Debian recovery writes a state that neither recovery nor rollback accepts | L366 |
| R23 | Saving an answer strips indentation from code and configuration | L374 |
| R27 | Mac qualification merges checks without binding them to the same packages | L502 |
| R28 | Withdrawing a release keeps the withdrawn build's compatibility requirements | L513 |
| R29 | A public build can package untracked frontend files outside its designated commit | L556 |
| R30 | Normal retained-build reuse is rejected before the reuse check | L567 |
| R31 | A failed conversation switch leaves the old transcript under the new send target | L606 |
| R32 | A failed attachment-list read silently hides files that the next request will consume | L617 |
| R33 | Send acceptance clears attachments staged for a later request | L628 |
| R34 | Browse downloads have no visible progress, cancellation or failure row before installation | L639 |
| R35 | Resolving the same pinned Browse model again creates a duplicate download | L650 |
| R39 | Failure to record a newly launched engine bypasses process cleanup | L725 |
| R41 | A delayed post-write refresh can overwrite another project's same-named file view | L819 |
| R42 | Expanding an Explorer folder removes keyboard focus | L830 |
| R43 | An older verified download blocks the UI action for a newer signed offer | L871 |
| R44 | Settings reports no retained recovery copy after a successful Ubuntu update | L882 |
| R45 | Periodic status refresh closes open model Details panels | L893 |
| R46 | Model removal does not exclude new streams until deletion finishes | L934 |
| R47 | Freeing disk space does not restore setup model-download controls | L945 |
| R49 | The Chat context preview ignores the selected model's actual limits | L996 |
| R56 | Concurrent document jobs enter PDFium without its required global exclusion | L1165 |
| R57 | Code's HTTP path validator can open a different file from the selected filename | L1176 |
| R58 | Manual Documents selection refuses models supported by the limited Chat-backed route | L1186 |
| R59 | Conversation-list refreshes ignore the active search query and request generation | L1197 |
| R63 | A Refinix-started Ollama inherits a wildcard listening address | L1239 |
| R64 | Both file-selection paths silently omit selected files beyond ten | L1301 |
| R65 | The release-flow guard checks the source branch name but not its repository | L1312 |
| R66 | Benchmark startup timeout reads a live child's stderr to EOF before cleanup | L1323 |
| R67 | Remote sandbox Apply accepts a pass after an unedited selected input changes | L1394 |
| R68 | The public verifier passes a nonempty release page without its minimum-OS label | L1405 |
| R69 | An interrupted helper copy is reused until update recovery blocks | L1475 |
| R70 | Reference-conflict validation rejects explicitly cautious statements as settled judgments | L1486 |
| R71 | A model download follows an HTTPS redirect after Cancel was accepted | L1497 |
| R72 | Saved-conversation search misses non-ASCII case variants | L1565 |
| R73 | The exported model guide still describes the retired setup and selection policy | L1620 |
| R75 | macOS Keychain load unconditionally hex-decodes returned tokens (pair fix with R14) | L2441 |
| R76 | Public release verifier opens and truncates targets before checking HTTPS and misparses `SHA256SUMS` | L2450 |
| R77 | Six SQLite writers bypass `db.LOCK` on the shared coordinator connection | L2459 |
| R79 | Markdown renderer allows nested anchor elements and closes 4-backtick code fences early | L2477 |
| R80 | Model downloads and Hub API calls allocate an unclosed `urllib3.PoolManager` per request and do not auto-resume mid-stream drops | L2500 |
| R81 | Partial download resume trusts HTTP 206 without validating `Content-Range`, corrupting and discarding multi-GB staged files | L2509 |
| R82 | Case-sensitive exclusion checks bypass `.env`, `.git`, and credential deny lists on macOS and Windows | L2518 |
| R83 | Windows update helper leaks process handles on timeout, leaves dirty registry values on rollback, and leaks `CARRIED` env vars on relaunch | L2527 |
| R84 | Bare `os.replace` and `os.access(..., W_OK)` break Windows update recovery, model promotion, and install-location checks | L2536 |
| R85 | Concurrent cold-start streams double-hash multi-GB model weights simultaneously in `FileChecks.confirm` | L2545 |
| R86 | Windows and Debian update preparation skip free-disk-space preflight before copying full installers | L2554 |
| R87 | Windows release signing corrupts quoted `signtool` arguments and `bundle_build` scans hardcoded `desktop/out` | L2571 |
| R88 | `documents.capability_summary()` omits supported `.xlsx` and image formats | L2580 |
| R89 | Native file staging (`stageFromNative`) attaches files into the wrong chat after a conversation switch | L2589 |
| R90 | `_stop_on_sigterm` leaks both pipe file descriptors on every Windows desktop launch | L2598 |
| R91 | SSE `onerror` suppresses disconnect indication while a job is running and update-prepare polling aborts on a single fetch blip | L2607 |

## 3. Deferred Worker / K3s P2 Findings (19)

| ID | Summary | Audit Line |
| :--- | :--- | ---: |
| R08 | Untrusted test output can satisfy the minimum-test gate | L149 |
| R11 | Capacity is checked before an accepted worker receipt can replay | L176 |
| R24 | Separate pairing processes can restore spent codes and lose relationships | L469 |
| R25 | Worker revocation acknowledges success after losing its only executor fence | L480 |
| R26 | Locally revoked worker streams can keep writing canonical attempt output | L491 |
| R36 | Validation admission rejects the fields Kubernetes adds to every normal Job | L692 |
| R37 | Validation Pods inherit the namespace-wide DNS egress exception | L703 |
| R38 | A long-running executor keeps using its original projected token after expiry | L714 |
| R40 | Worker-image directory exceptions admit unlisted local files | L808 |
| R50 | Approximate stream trimming hides newer admitted records from fixed-size reads | L1035 |
| R51 | Remote Code cancellation never sends the worker cancellation request | L1045 |
| R52 | Quiet worker streams delay Chat cancellation and can report it as worker loss | L1056 |
| R53 | Worker SSE size validation happens after an unbounded line read | L1067 |
| R54 | Redis reply limits do not bound the complete parsed reply | L1078 |
| R55 | Silent model startup lets a healthy executor's own lease expire | L1089 |
| R60 | An oversized model popover has no viewport height or internal scrolling bound | L1207 |
| R61 | Fresh worker package uploads have no aggregate storage admission | L1218 |
| R62 | Model-free worker validation is advertised as unavailable when inference is unavailable | L1228 |
| R78 | Worker `/v1/health` and `/v1/capabilities` crash HTTP 500 when Redis is unreachable | L2468 |
