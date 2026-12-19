# Batch 3 · Package identity and recovery

18 December 2026 · Windows · branch `sahil` · base `08acf9316ec897265dda54330506f0252292a958`

The [remediation plan](forensic-plan.md#3--qualify-package-identity-and-recovery) covers 23 findings. The standalone changes are local and uncommitted. Release acceptance requires the platform and signed-feed checks below.

## Changes and evidence

| Findings | Change | Verification boundary |
|---|---|---|
| R12, R13, R68, R76 | The public verifier checks expected identity, inventory, portable unique names, checksum grammar and card-specific labels before fetching packages. Beta and final require complete lanes. Preview can mark a lane unavailable but must offer an installer. HTTPS redirects stay within approved hosts. Each stream has a declared size and digest. A completed group publishes to a fresh output folder. | Synthetic releases, redirect and stream failures, moved labels, existing targets and checksum errors. The public check establishes site consistency. Installed updates still require TUF. |
| R27, NR03 | macOS qualification binds both package hashes and the embedded ZIP identity to the earlier source, lane, checks and host. It rechecks bytes after qualification. The entitlement XML parses and the Developer ID seal check compares the effective entitlement map. | Offline ZIP replacement, record, XML and mocked codesign checks. A real signed app and floor launch remain outstanding. |
| R28 | Withdrawal verifies the current targets and retrieves a signed earlier pointer matching the retained packages. It restores the earlier compatibility fields and refuses absent history. | Two new signed-feed regressions are source-present. TUF dependencies are unavailable here. |
| R29, R30, R87 | Public builds compare selected source bytes with Git blobs. Reuse checks the lane, package set, retained bytes, bundle number and source before new-number admission. Custom output and history roots participate. Windows signing accepts JSON arguments and legacy Windows quoting. | Offline input, reuse, mixed-set and argument tests. Signing and packaging remain unqualified. |
| NR04 | Local macOS setup uses the runtime and platform locks for download and offline installation, checks imports, then builds and verifies a candidate before swapping it with an existing local app. | Command and dependency checks only. A clean macOS build, launch and rollback remain outstanding. |
| R43, R44, NR02 | A check keeps its claim until it publishes the offer and status together. Import publishes the operation in the same critical section. Header and Settings compare version and target. Prepared work requires cancellation before replacement. Settings reports package presence and data availability separately. | Thread barrier, fake import success and failure, retained file presence, conflicting offers and click handling. File presence alone gives no integrity assurance. |
| R84, R86 | Recovery and provisioning retry sharing and lock violations within a fixed budget. Windows probes writes during preparation. Windows and Debian preparation budget copies by filesystem and publish flushed, digest-checked copies. | Fake lock, disk refusal, mid-copy exhaustion, cleanup and retained-byte regressions. Native ACL and space-pressure drills remain open. |
| R69 | A private helper copy must match the source file and link inventory. Files and the validation record are flushed before publication. Restart checks the saved inventory. | Interrupted copy, failed flush, partial legacy copy and early startup regressions. Native power-loss testing remains open. |
| R83, NR01, R90 | Windows reads distinguish a missing key from a failed or incomplete enumeration. Restore compares recorded values. Process handles close on timeout and callback failure. Failed signal setup unwinds descriptors and wakeup state. | Fake registry, job and signal cases. Native registry, process and POSIX shutdown drills remain open. |
| R22 | The desktop retries a blocked Debian package step only with a recorded resume state and matching recoverable data journal. Root rechecks the current attempt, caller, evidence and package state. Completed rollback keeps its direction. | Desktop simulation covered retry. Legacy blocked journals without sufficient evidence remain stopped. Linux trigger, owner and package recovery tests require the Debian fixture. |
| R14, R75 | Deferred under the plan because frozen builds disable mesh and the pairing endpoint checks that flag. | Native Keychain storage and legacy compatibility remain blockers before enabling pairing. No credential migration was attempted. |

## Clean LF verification

A fresh local clone used `core.autocrlf=false` and `core.eol=lf`. Initial status was clean. All 415 tracked files matched their index blobs. The final checkout had 372 LF files, zero mixed or CRLF files and no untracked files. The 27 changed source and test paths matched the working files after CRLF normalization. The Git binary diff over backend, desktop, frontend, scripts and workflows matched in both trees. Its SHA-256 was `474608706d0632403a25b68fea18c71580106e55ac06f4ff0767afcfdff06648`. Audit edits are outside this digest.

| Offline selection | Run | Passed | Skipped |
|---|---:|---:|---:|
| Coordinator, 33 modules | 1,562 | 1,523 | 39 |
| Desktop, updates, build, archive, release and credentials | 331 | 317 | 14 |
| Contracts, workers and deployment simulations | 378 | 358 | 20 |
| Six script modules | 86 | 84 | 2 |
| C07 | 33 | 33 | 0 |
| Site, launcher and APT simulations | 14 | 14 | 0 |
| Node | 261 | 261 | 0 |
| **Total** | **2,665** | **2,590** | **75** |

The 2,404 Python and 261 Node outcomes count each selection once. No failures or errors remained. The totals combine runs during development with full group reruns and affected selections after the last edits. Follow the [offline command ledger](forensic-batch-0.md#commands-and-diagnostic-boundaries), adding `backend.coordinator.test_updates.TestPublication` to the desktop selection. Use the [guard adapter](forensic-worker-followup.md#posix-shell-test-adaptation) and [site and launcher adapters](forensic-transcript.md). The coordinator used the loopback fixture guard. The tests used simulated services, package tools and network responses.

- The sandbox denied four Windows hard-link or junction cases and caused 11 worker staging errors on long temporary paths. The normal Windows reruns passed those cases. Git Bash initialization also failed in the sandbox. All 32 guard simulations and all four launcher and APT cases passed outside it. The checkout byte test and 33 C07 cases passed together.
- The initial setup matcher, old macOS ZIP fixture and interrupted helper fixture failed. Correcting the fixtures and rerunning the desktop and script selections resolved them. A separate helper run encountered a transient Windows journal access error. Its isolated retry and the combined desktop run passed. An initial focused harness alias failed to load. All eight focused tests passed after correcting the selection.
- Skips include platform-specific filesystem privileges, native Windows opt-ins, POSIX limits, macOS rendering and package checks, and unavailable local fixtures. The [previous exclusion inventory](forensic-continuation.md#reconciliation-to-source) grows from 108 to **111**. Two checkout constructors create commits. The other 109 comprise 32 Debian root, 25 update-install, 31 beta and 21 signed update methods. The host lacks TUF, securesystemslib and Debian facilities. Three new excluded regressions cover withdrawal and blocked Debian recovery.

## Remaining acceptance

Require a fresh signed-feed exercise, effective rights on a real signed Mac app, a clean local macOS setup and disposable upgrade and rollback drills on all supported platforms. Exercise registry access, setup containment, locked files, interruptions at every journal transition and root-managed recovery packages. Keep the last trusted application, data and package evidence until confirmation. The [architecture](forensic-architecture.md) identifies the transition gates. No installation, signing, migration, publication, live model or remote-device action was performed.
