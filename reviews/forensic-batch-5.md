# Batch 5 · Sandbox and worker remediation

The original patch was prepared on `sahil` over PR #103 at `f5f62528928382d25a66f4ae9d4af5c455460741`. The [plan](forensic-plan.md) separates the Ubuntu sandbox from optional mesh deployment. This checkpoint covers the two standalone findings and 23 further worker and cross-component findings. The [original worker chapter](forensic-workers.md) retains the baseline failure analysis.

## PR #104 follow-up

Merged at `e6903272198956dd8f8c2a5533b1bc88ce6f19ab`. The three-file cleanup removed a duplicate serialization decorator, initialized stream state and restored a bounded 4 KiB cancellation response read. Its pre-merge LF diff SHA-256 was `1f1514d30a1c06ab2042e0909dae700c252ac297fbff6ebc9978d86786f6df01`. All 82 dispatch and 23 remote Code tests passed. The 2,749 unique outcomes after retries included 2,673 passes, 75 skips and one failure. The four-second silent cancellation assertion also failed on the unchanged pre-merge baseline. That historical result stays separate from the [Batch 6 rerun](forensic-batch-6.md#clean-lf-verification).

## Standalone Ubuntu

- **R07** · `backend/coordinator/sandbox_local.py` serializes journal changes and claims cleanup ownership before teardown. Failed initialization releases active state. Unfinished cleanup retains its record. `test_sandbox_local.py` overlaps two validations, interleaves cleanup with a new note, fails the initial save and retries failed cleanup.
- **R08** · `sandbox_launcher.py`, `sandbox_local.py`, `code_service.py` and `scripts/qualify_sandbox.py` separate observed command exit from the minimum-test requirement. Profile version 2 invalidates prior qualification. A child summary or claimed verification flag cannot prove discovery. Counts remain unknown. The explicit local **Apply without sandbox validation** path still requires review. The sandbox and qualification tests cover forged counts and clean exits. Worker `validate.py` and `jobspec.py` enforce the same distinction.

**Qualification remains withheld.** Independently establish test execution and verify overlapping mounts, crash cleanup, network isolation, filesystem boundaries, resource limits and cancellation on Ubuntu before advertising validated status. Keep unresolved cleanup records across rollback.

## Optional mesh

Paths below are relative to `backend/worker/` unless otherwise indicated. Coordinator files are under `backend/coordinator/`.

| Findings | Changes | Offline regression evidence |
|---|---|---|
| R09, R11, R50, R78 | `dispatch.py` and `app.py` separate active capacity, accepted envelopes and expiring replay. Resolve scoped retries before new-work gates. Refuse uncertain depth. Read in 16-entry pages with a finite budget and report replay gaps. | `test_executor.py`, `test_worker_app.py` cover expiry, lost commit replies, full-capacity replay, unavailable models, missing depth and a stalled cursor. |
| R10, R55, NW01 | `executor.py` renews independently until the deadline. Redis checks the lease generation during publication and acknowledgement. A partial reclaim preserves sequence and ends interrupted. A new execution needs a fresh attempt. Terminal progress survives until owned acknowledgement. | `test_executor.py` exercises quiet startup, takeover, expired replay, interrupted partial output and stale-owner operations. |
| R24–26 | `pairing.py`, `pairing_cli.py` and `app.py` lock and reload durable state, retain pending revocations and retry broker fencing every five seconds. Coordinator `server.py`, `db.py` and `code_service.py` fence writes by pairing, job and attempt. Local revocation precedes remote contact. | Pairing and API tests exercise separate stores and failed fence acknowledgement. Coordinator `test_dispatch.py` revokes between deltas and checks output, events, assistant history and final state. |
| R51–53 | Coordinator `dispatch.py` bounds each SSE line before allocation and signals DELETE independently of incoming events. It distinguishes request acknowledgement from observed stop. Chat records cancel intent and avoids local fallback after cancellation. | `test_dispatch.py` and `test_remote_code.py` cover quiet Chat, Code generation and validation, lost acknowledgement, cancellation during connect, CRLF boundaries and excessive frames. |
| R54 | `redis_client.py` charges bytes and items across each nested reply. | `test_executor.py` exercises cumulative limits and fresh reply budgets. |
| R61–62 | `packages.py` enforces 128 packages and 256 MiB of staged payload under lock. Reclamation preserves active inputs. API readiness and coordinator routing separate validation from inference. | `test_packages.py`, `test_worker_app.py` and coordinator routing tests cover competing uploads, replay, failed publication, expiry, unknown capacity and validation-only readiness. |
| R67, R08 | Coordinator `code_service.py` strips self-reported passes, suppresses legacy unbound evidence and checks selected inputs and the proposed output binding before approval, claim and recovery. Recovery recognizes previously written target bytes. | `test_approvals.py`, `test_code_access.py` and `test_remote_code.py` cover changed or deleted unedited inputs, preserved approval, fabricated results, mixed writes and restart. Positive write-policy fixtures supply synthetic independent evidence. No current v1 worker result establishes a verified minimum. |
| NC06 | Coordinator `proof.py` explains missing worker Pod evidence without attributing inference to the coordinator. | `test_c10.py` checks the Proof Card location and source together. |
| R36–38 | `deploy/k3s/50-validation.yaml` constrains generated ownership metadata. `00-namespace.yaml` limits DNS permission to selected workloads including the labeled network probe. `kube.py` reads the projected token for every request. | `deploy/k3s/test_manifests.py` and `test_validation.py` exercise policy structure, effective selectors and synthetic token replacement. **R36 remains inconclusive** pending real admission evidence. |
| R40, NW02 | `backend/worker-image/Dockerfile` and its ignore file enumerate build inputs. `scripts/image-digests.py` resolves annotated Linux amd64 OCI images, checks descriptors and rejects ambiguous selection. | Six tests in `scripts/test_image_digests.py` check allowlist agreement, nested and direct images, attestations, tampering, ambiguity and Docker archive diagnostics. |

## Clean LF verification

The temporary local clone used `core.autocrlf=false` and `core.eol=lf`. Before overlay, the checkout was clean and all 419 files matched their Git blobs. After overlay, 376 tracked paths reported LF, none reported CRLF or mixed endings. The only untracked path in the verification clone was the new LF test module `scripts/test_image_digests.py`. All 37 changed source and test files matched the LF-normalized main tree. Both trees passed `git diff --check` with empty indexes relative to HEAD. Audit edits are excluded from these hashes.

| SHA-256 scope | Digest |
|---|---|
| Clean LF tracked patch from `git diff --binary HEAD -- backend deploy scripts desktop frontend .github` | `cbda80529c7fdc8d5c7d4f5237469d426786d91228c97f415501a8c570cd56df` |
| Same bytes followed by `git diff --no-index --binary -- /dev/null scripts/test_image_digests.py` | `f774dd362e5b7f5b7689a41135f1967decf053616e87b9ef2d1e77ef9f80a3da` |
| Sorted 37-path snapshot, each path followed by NUL and the raw SHA-256 of its LF bytes | `4d086ca0dc46a195ba7dd368311ccc352a3ca110886e1703f7e81051faa1b00a` |

| Offline selection | Run | Passed | Skipped | Remaining failures or errors |
|---|---:|---:|---:|---:|
| Coordinator, 35 modules | 1,610 | 1,571 | 39 | 0 |
| Desktop and selected update, release and credential tests | 335 | 321 | 14 | 0 |
| Worker | 234 | 216 | 18 | 0 |
| Contracts | 21 | 21 | 0 | 0 |
| Deployment checks and guard simulations | 142 | 140 | 2 | 0 |
| Seven script modules | 92 | 90 | 2 | 0 |
| C07 | 33 | 33 | 0 | 0 |
| Site, launcher and APT simulations | 15 | 15 | 0 | 0 |
| Node | 266 | 266 | 0 | 0 |
| **Total** | **2,748** | **2,673** | **75** | **0** |

The [existing selection](forensic-batch-3.md#clean-lf-verification) used a coordinator loopback fixture guard, Windows Git Bash simulations and the embedded site exporter. The 2,482 Python outcomes include the new image tests. Node syntax checks passed for app.js, fixture.js and markdown.js. Shell syntax checks passed for the pre-push hook and branch-protection script.

**Regression and retry evidence.** Before the coordinator fixes, six assertions failed on late writes, routing, quiet cancellation, lost acknowledgement, SSE bounds and worker provenance. Two more failed on changed selection and fabricated pass evidence. During integration, a worker double lacked the conditional reservation cleanup and an existing coordinator check expected the original Apply guidance. The double and guidance were corrected. A run overlapping edits saw Code jobs remain created in two cancellation subcases. Both generation and validation now record cancellation. The affected groups ran again, including all 234 worker tests, 81 dispatch tests, 34 approval tests and 23 remote Code tests.

The integrated group results retained one error in `TestClusterGuard.test_apply_twice_does_not_stack_rules`. The simulated shell command timed out at 30 seconds during the parallel run. The same case passed in 18.339 seconds in isolation under the unchanged limit. The table replaces that single outcome and counts no retries twice. The timing sensitivity remains.

The 75 skips reflect platform, privilege, native opt-in and fixture availability. **112 methods were excluded separately** under the previous selection. Two checkout constructors create commits. The other 110 comprise 32 Debian root, 25 update-install, 32 Beta and 21 signed update tests requiring unavailable facilities or signing dependencies.

## Deployment and rollback limits

Keep worker validation disabled by default. `AEGIS_VALIDATION_QUALIFIED=1` is an operator assertion requiring separate deployment evidence. It cannot prove a test count. Stop admission, drain existing owners, preserve unresolved attempts and check Redis state compatibility before upgrade or downgrade. No mixed-version rollout was exercised. No wire contract change or coordinator-store merge was made.

Outstanding checks include real Redis Lua behavior and failover, process and pairing drills, actual image build and archive inspection, Kubernetes server-side Job admission and denial, effective CNI isolation and live projected-token rotation. No deployment, model call, download, installer, migration, host configuration change or remote-device exercise was run. Device and release acceptance remain open.
