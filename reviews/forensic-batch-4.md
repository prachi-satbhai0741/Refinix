# Batch 4 · Model operations

Windows · `sahil` · PR #103 merged 20 December 2026 at `f5f6252`

The [forensic plan](forensic-plan.md#4--give-model-operations-a-single-owner) groups 16 retained findings and two new findings. The [model chapter](forensic-models.md) preserves the original evidence. R60 comes from the [worker chapter](forensic-workers.md) and affects standalone use.

## PR 103 defensive fixes

The original Batch 4 changes landed in `04e1387`. The follow-up at `bbe5721` added four Python tests and one Node test across seven changed source and test files. The merge has the same tree as `bbe5721`.

| Finding | Defensive change | Regression evidence |
|---|---|---|
| NM02 | [provisioning.py](../backend/coordinator/provisioning.py#L533) publishes the thread under lock only after startup succeeds. A failed launch records a terminal failure and allows the next queued operation to start. | [Two queue tests](../backend/coordinator/test_provisioning_transfer.py#L177) inject a first-start `RuntimeError` and a queued `OSError`. They check that waiting is safe, the same model can retry and a later successor completes. |
| R81 | [provisioning.py](../backend/coordinator/provisioning.py#L656) closes and releases retryable HTTP responses before waiting, then clears the reference to prevent duplicate cleanup. | [Backoff ordering](../backend/coordinator/test_provisioning_transfer.py#L14) checks close, release and wait in order for 502, 503 and 504. |
| R17, R58 | [admission.py](../backend/coordinator/admission.py#L79) accepts only positive, non-boolean integer declarations. Invalid declarations use estimated bounds. [Candidate creation](../backend/coordinator/admission.py#L113) rejects a zero-token output allowance. | [Context tests](../backend/coordinator/test_model_runtime.py#L199) cover negative, zero, boolean, float, string and one-token declarations in Chat, Code, Documents and OCR, with and without a larger requested window. |
| R45 | [app.js](../frontend/app/app.js#L3648) finds expanded details by class before falling back to the second child for the synthetic DOM. | The existing [model-card suite](../frontend/app/test-models-card.cjs) passed. |
| R60 | [app.js](../frontend/app/app.js#L818) clamps both horizontal margins and rounds down at fractional widths. [refinix.css](../frontend/app/refinix.css#L715) caps the menu width at the viewport minus 16 pixels. | [Composer checks](../frontend/app/test-composer.cjs#L612) cover the CSS rule and a 240 → 180 → 150 pixel resize with fractional measurements. The PR prompt labelled this R73. The audit retains R60 for the menu and R73 for setup guidance. |

## PR 103 clean LF verification

The fresh clone used `core.autocrlf=false` and `core.eol=lf` at `04e1387ede3c0959ba6ab9c225b1b6645b157633`. All 419 tracked files matched Git before applying the patch. After testing, Git reported 376 LF files, eight without line endings and 35 binary files. No files had CRLF or mixed endings, and none were untracked. The seven changed paths matched the normalized working files. Both trees passed `git diff --check`.

**Clean-LF Git diff SHA-256** — `98e9112f5355f4643a4000e805364c28a8ea3827ef6d4e065e1270488bb26183`. The raw bytes of `git diff 04e1387 bbe5721` reproduce this digest. It covers the defensive patch alone.

| Offline selection | Run | Passed | Skipped | Remaining failures or errors |
|---|---:|---:|---:|---:|
| Python | 2,442 | 2,367 | 75 | 0 |
| Node | 266 | 266 | 0 | 0 |
| **Total after retry** | **2,708** | **2,633** | **75** | **0** |

The parallel run recorded 2,632 passes, 75 skips and one error. Of 32 guard simulations, 31 passed and `TestClusterGuard.test_apply_twice_does_not_stack_rules` timed out on its second simulated apply. The isolated retry passed in **17.426 seconds** with the same 30-second timeout and fake firewall commands. The table counts that test once. The focused runs passed all 157 Python and 123 Node tests and are outside the totals.

The [original selection](#clean-lf-verification) and 112 additional exclusions remained unchanged. Native acceptance is still pending.

## Original Batch 4 run

19 December 2026 · base `1180be445276f2693b6d017d9171a7f1c4a7699a` · results below predate the defensive patch.

### Changes and regression evidence

| Findings | Implementation | Offline evidence |
|---|---|---|
| R63, R39, R66 | Set loopback in the child Ollama environment. Protect the managed child from spawn through ownership recording and readiness. Keep ownership when termination fails. Drain benchmark stderr into a bounded tail and reap before reporting failure. | Fake processes exercised inherited wildcard binding, record write and replacement errors, a surviving child, blocked replacement and startup timeout. Existing lifecycle tests cover reuse. |
| R46, R85 | Reserve removal against inference and setup through cleanup. Recheck the registry after acquiring a lease. Stop the matching resident model under the engine lock. Share checks by path and file fingerprint. | Controlled threads covered competing leases, cleanup failure and retry, shared hashes, waiter cancellation, replacement and owner failure. Cleanup retry state is process-local. |
| NM01, NM02 | Enter installation commit under the cancellation lock. Reject late cancellation and preserve the actual database result. Give up queue ownership under the same lock as the empty check. Read the thread under lock before joining. | Barriers reproduced cancellation after publication and an enqueue during thread exit. Tests cover both sides of commit, database failure, FIFO handoff after failure and exactly one successor. |
| R71, R80, R81 | Check cancellation before requests and after redirects. Bound stream retries, flush partial bytes, validate the returned range against the offset and pin, and verify final length and SHA-256. Release responses and clear owned pools. | Fake transports exercised redirect cancellation, wrong ranges, ignored ranges, interruption and resume, retry exhaustion, disk-full failure, corrupt bytes and cleanup. The download uses a five-second read inactivity timeout. This does not establish a wall-clock cancellation guarantee. |
| R34, R35, R47 | Reconcile Browse plans by repository, revision and ordered file pins before allocating an ID. Show pending entries and retry state after restart. Sample the model volume for category estimates and retain the admission check. | Verified stable identity across restart, distinct revisions and projectors, damaged plan isolation, failed plan recovery without an automatic transfer, and low and high free space. |
| R17, R58 | Cap candidate windows at the declaration and reserve at most half for output. Preserve structured decoder minimums and measured profiles. Expose limited Documents separately from structured eligibility. | Tested 1,024, 2,048, 3,072 and absent declarations, including enlarged requests. The chooser and reasoning switch accept a limited pin. A pinned DOCX read made one plain-text call and had no structured profile. OCR remained unavailable. |
| R45, R60, R73 | Preserve expanded rows and focus during polling. Bound the model menu to the viewport and reposition on resize. Update exported setup guidance. | Synthetic UI tests covered refreshed model details, 80 choices, resize and focus return. The site export used the real pages with synthetic assets and release metadata. |

### Clean LF verification

A local clone used `core.autocrlf=false` and `core.eol=lf`. Before applying edits, status was clean and all 416 tracked files matched their Git blobs. After testing, 373 tracked files were LF and none were CRLF or mixed. The only untracked files in the clone were the two new test modules. All 21 source and test paths matched the working tree after LF normalization. The tracked binary diffs also matched. Audit files are outside this comparison.

The source and test snapshot digest was `75be83e06f3e5b911ab0ea6c14576ce6638c6f39c6e933c525009eb94885cf89`. For each changed or new path in lexical order, feed the UTF-8 repository-relative path with forward slashes, a NUL byte and the raw SHA-256 digest of its LF bytes into one SHA-256 calculation.

| Selection | Run | Passed | Skipped |
|---|---:|---:|---:|
| Coordinator, 35 modules | 1,591 | 1,552 | 39 |
| Desktop, updates, packages, release and credentials | 335 | 321 | 14 |
| Contracts, worker and deployment simulations | 378 | 358 | 20 |
| Six script modules | 86 | 84 | 2 |
| C07 | 33 | 33 | 0 |
| Site, launcher and APT simulations | 15 | 15 | 0 |
| Node | 265 | 265 | 0 |
| **Total** | **2,703** | **2,628** | **75** |

The 2,438 Python and 265 Node outcomes count each selection once. No failures or errors remained. Follow the [Batch 3 selection](forensic-batch-3.md#clean-lf-verification), including the loopback fixture guard and Windows shell adapters. Coordinator discovery includes `test_provisioning_transfer.py` and `test_runtime_ownership.py`. The site adapter ran the embedded exporter. Guard, launcher and APT tests used simulated commands.

The first coordinator run had four sandbox-denied Windows link or junction fixtures. Two tests loaded intermediate versions of the removal callback and process ownership code. The full coordinator groups were rerun with the integrated changes, including normal Windows access for the filesystem cases. The model group ran again after the damaged-plan check. The 46 provisioning and runtime ownership cases were also repeated with one skip. Node and site tests were rerun after the menu change.

The 75 skips include platform, privilege, native opt-in and fixture requirements. **112 additional methods were excluded**. Two checkout constructors create commits. The remaining 110 require unavailable signed-feed tooling or Debian facilities, comprising 32 Debian root, 25 update-install, 32 Beta and 21 signed update tests. Neither TUF nor securesystemslib was available. No dependencies were installed.

## Remaining acceptance

Verify child bind addresses, external Ollama survival, managed process recovery and interrupted removal on supported systems. Check keyboard reachability, resize, focus and zoom in WebView2, WKWebView and WebKitGTK. Exercise real transfer interruption and proxy behavior with the packaged transport. Local tests used urllib3 2.4.0. Real model fit, Unicode paths and cold starts still need approved device exercises. No live model, model download, remote-device, installation, migration or release action was performed. For rollback, drain active operations first and retain staged bytes, verified files, manifests and external model stores.
