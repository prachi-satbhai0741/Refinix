# Batch 6 · Release decision

**Hold Windows x64, macOS arm64 and Ubuntu x64.** The [plan](forensic-plan.md#6--release-decision) calls for evidence from each immutable candidate. The current source is `yug` at PR #104 merge `e6903272198956dd8f8c2a5533b1bc88ce6f19ab` plus the uncommitted changes below. No designated package set or matching native observations were supplied. No lane has device acceptance or publication approval.

## Evidence and remaining decisions

| Lane | Offline evidence | Still required on the exact candidate |
|---|---|---|
| Windows x64 | Windows fixture and child-process checks, simulated setup identity and replacement, registry and update recovery tests | Per-user setup and uninstall, SmartScreen behavior, WebView2, restricted ACL and second-process R48 checks, long paths, shutdown and interrupted update recovery |
| macOS arm64 | Entitlement parsing, mocked effective rights, setup import and lock comparison, first-stage and floor evidence checks | Clean setup, actual seal and effective rights appropriate to signing, matched ZIP and DMG, minimum OS launch, case-sensitive and insensitive volumes, swap and rollback |
| Ubuntu x64 | Simulated sandbox lifecycle and update policy, package record validation | Disposable installation and removal with real dpkg and polkit, interrupted unpack, rollback, sandbox cleanup and independently counted tests. Keep validated status withheld for R07–08. |

Each lane also needs ordinary offline workflows with the actual runtime and effective profile, first launch and relaunch, shutdown, denied permissions, missing model, disk pressure, and two labelled builds for update, interruption, rollback and manual replacement. Preserve the workspace, credentials, model references and artifacts across recovery. Record the package names, sizes, hashes, source commit, OS, runtime, actual model profile, skips, network observation boundary and failures together. No live inference or traffic capture was performed here. A launch probe sees the configured profile and loopback status only.

R01 still needs a product decision on exact-action authority. Human review of remaining P2 exposure, withheld capabilities and unverified native guarantees is outstanding. The [matrix](forensic-matrix.md) and [earlier batches](forensic-plan.md) retain the original finding IDs. Pairing credentials R14 and R75, real Redis ownership and managed Kubernetes admission including R36 remain deferred. They do not create a standalone cluster dependency. Keep earlier builds and failed evidence intact. If a candidate fails, retain the last trusted package and recovery data, correct the cause and qualify separately approved new bytes. No waiver or protected contract edit was made.

## Changes and regression coverage

- **Native records.** `scripts/qualification_record.py` rejects ambiguous keys, duplicate or malformed evidence, mismatched commits, inconsistent check inventories and missing OS context. A skipped check cannot qualify a package. A public verification run can inspect an earlier build under a distinct record kind. Release assembly and feed staging reject that kind. See `scripts/test_release_assemble.py`.
- **Native producers.** `scripts/qualify_windows.py` and `scripts/qualify_deb.py` compare package evidence across qualification. Ubuntu checks the installed identity against the manifest. `scripts/qualify_macos.py` reads the original report with duplicate-key detection. `scripts/qualify_package_launch.py` records selected startup runtime fields and distinguishes the reported profile from unobserved inference. `scripts/test_verify_public.py` covers changed setup bytes, version mismatch, Mac floor inheritance and startup observation scope. Debian root operations were not run.
- **Assembly.** `scripts/release_assemble.py` checks staged package copies, retains the exact report and manifest bytes, and promotes the candidate directory only after validation. Beta and final require every lane. Preview retains the existing unavailable-lane policy. The private publication preview links each lane to its report hash and package names. Reports stay outside the publication list and device testing remains pending. `scripts/test_release_evidence.py` covers conflicting reports, extra packages, changed copies, manifest identity, missing lanes and competing output writes.
- **Update exercises.** `scripts/qualify_update_journey.py` records the starting installer and new signed bundle by name, size and SHA-256, checks the selected and prepared versions, verifies synthetic chats exist, and records completed journeys. `.github/workflows/qualify.yml` rechecks both files and requires final saved-work observations for update, rollback and interruption. A selected subset can pass its own checks without satisfying the full workflow. `scripts/test_update_journey.py` and `scripts/test_workflows.py` use synthetic files and test doubles. No workflow trigger, permission or signing configuration changed.

## Continuation gates

| Finding | Rechecked locally | Boundary |
|---|---|---|
| NT01–05 | C07 canonical keys and raw hashes, archive and manifest paths, fixture-only renderer markup, proposal bytes and exact helper cleanup | Repeat the process and filesystem checks on POSIX and pinned packaged interpreters |
| NC08 | `frontend/app/test-control-centre.cjs` delays an older Settings jobs response | Browser test harness only |
| NR03–04 | `desktop/test_build.py`, `desktop/test_dependency_pins.py`, `desktop/test_packaging.py` and `scripts/test_verify_public.py` | Source, XML and simulated signing checks only |
| NW02 | `scripts/test_image_digests.py` distinguishes annotated platform images, attestations and ambiguous selection | Synthetic archives only |

## Clean LF verification

Windows 11 build 26300, Python 3.13.2 and Node 22.17.1. A fresh local clone used `core.autocrlf=false` and `core.eol=lf`. All 421 baseline files matched their Git blobs before applying the patch. The 13 changed workflow, source and test paths were compared byte for byte after LF normalization. Final script edits were synchronized before the script suite ran. No coordinator, desktop or frontend source changed.

The [Batch 5 selection](forensic-batch-5.md#clean-lf-verification) ran serially with the two additional script modules. The coordinator used loopback fixtures. The Git Bash guard adapter reused a Python firewall double for each command sequence. No system firewall or cluster tool was invoked. The site adapter used the embedded exporter. Launcher and APT operations were simulated. Three frontend JS syntax checks and the hook and branch-protection shell syntax checks passed.

| Selection | Run | Passed | Skipped | Failed or errored |
|---|---:|---:|---:|---:|
| Coordinator, 35 modules | 1,611 | 1,572 | 39 | 0 |
| Desktop and selected update, release and credential checks | 335 | 321 | 14 | 0 |
| Worker and contracts | 255 | 237 | 18 | 0 |
| Deployment and guard simulations | 142 | 140 | 2 | 0 |
| Nine script modules | 113 | 111 | 2 | 0 |
| Site, launcher and APT simulations | 15 | 15 | 0 | 0 |
| C07 | 33 | 33 | 0 | 0 |
| Node | 266 | 266 | 0 | 0 |
| **Total** | **2,770** | **2,695** | **75** | **0** |

Python accounted for 2,504 outcomes with 2,429 passes. Skips reflect platform-specific services, native opt-ins, unavailable privileges or fixtures. The first complete run required no failure retries. The 113 script cases were repeated after capturing simulated rejection diagnostics in the journey fixture. The table counts each test once.

The first five journey regressions reproduced wrong target selection, empty preservation evidence, changed inputs and missing coverage metadata. Integration also exposed incomplete version, host and source fixtures, which now include the fields observed by the producers. The focused integration rerun had 65 passes and two skips before the final evidence checks. Focused and baseline runs are excluded from the totals. The sandbox cancellation case that exceeded four seconds in PR #104 passed in the serial coordinator run. Keep the previous timing failure for comparison.

The 112 excluded methods remain separate. Two checkout constructors make commits. The other 110 require Debian root facilities or unavailable release dependencies, comprising 32 Debian root, 25 update-install, 32 Beta and 21 signed-update tests. Neither TUF nor securesystemslib was available. No dependencies were installed. No actual installer, signing, live model, migration, network change, device, publication or cluster operation was run.

### Patch identity

The clone had 378 tracked LF files, zero tracked CRLF or mixed endings and only two untracked files, both intentional LF tests. Both trees passed `git diff --check`. The following SHA-256 digests exclude audit prose to avoid self-reference.

- Tracked source and workflow patch from `git diff --binary HEAD -- scripts .github backend desktop deploy frontend` in the LF clone — `c996a2e21a1e4d5557d6e2237d988583ae64322698f438fcefce5ce6d5b898c0`.
- Complete patch including new tests — `bad172480a56501ef37029945fba8612c8945487e78cb14cb875f7470e263bc1`. Append the bytes of `git diff --no-index --binary -- /dev/null <path>` for `scripts/test_release_evidence.py` followed by `scripts/test_update_journey.py` to the tracked patch.
