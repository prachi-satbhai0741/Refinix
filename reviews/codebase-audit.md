# Whole-codebase review record

## Review contract

- Requested: 24 October 2026. Review the entire repository vertically across workflows and horizontally across subsystems, over multiple sessions as needed.
- Review only. No implementation, new review tasks/chats, installations, live inference, deployments or device changes. Delegation was excluded through Session 15; for Session 16 the user explicitly requests subagent review chunks, orchestration and handling the existing PR, and separately approves focused offline tests. Git/GitHub writes were excluded in Sessions 01–03; Session 04 authorises the non-mergeable context PR, and Session 05 authorises continuing the review and writing findings into that same PR. Session 16 continues publication in that PR's description/discussion without source commits or pushes.
- Review records are explicitly requested. Application source and protected project documentation stay unchanged.
- Session 22 is explicitly planning/prioritisation only for the implementing agent; no fixes or application tests are performed. Its handoff preserves finding IDs, dispositions and evidence limits rather than treating the plan as repair acceptance.
- Tests are inspected as source; executing tests requires separate permission under AGENTS.md. Session 16 records the user's focused offline-test permission, continued for proportionate checks in Sessions 17–19; Session 20 obtains fresh focused offline-check permission, continued for proportionate Session 21 checks. Executed checks remain separate from source-only conclusions and native/device acceptance. Session 17 publication was prepared locally on 4 November, then explicitly authorised and published on 5 November; Sessions 18–19 publication also received explicit current-message permission. No source commit or push occurred.
- Expected load: one local desktop user, potentially concurrent chats/jobs and background operations. Deferred workers and managed deployment remain in scope, with their product status distinguished from Beta.
- A finding requires a concrete trigger, reachable code path, observable consequence, exact source references and a minimal correction recommendation. Static evidence is not a runtime reproduction.

## Current checkpoint — Session 27 desktop shell, packaging, documents & frontend audit (R87–R91 added)

**90 retained source mechanisms: 6 P1 and 84 P2; R01 remains withdrawn/needs policy evidence.** Session 27 (2 December 2026) audited `desktop/shell.py`, `desktop/build.py`, `backend/coordinator/{docflow,documents,pdfrender,ocr}.py`, and `frontend/app/app.js`, appending five additional defects (`R87`–`R91`, all Standalone Beta P2; see Session 27 below). *Prior Session 26 checkpoint:* **85 retained source mechanisms: 6 P1 and 79 P2 (`R80`–`R86` added).** *Prior Session 25 checkpoint:* **78 retained source mechanisms: 6 P1 and 72 P2 (`R74`–`R79` added).** *Prior Session 24 checkpoint:* **72 retained source mechanisms: 5 P1 and 67 P2; R01 remains withdrawn/needs policy evidence.** The requested single fresh-context subagent audited the full PR and supports every retained mechanism at its stated conditions, with zero retained rejections: [original independent audit](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720704729). Its one P2 publication gap was missing reading-coverage provenance; the published [records/method](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720728845) and [normalized manifest/attribution/history](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720734767) **fully resolve that gap**, independently rechecked from public inputs in the [separate follow-up](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720824893). A nonblocking P3 remains in the counting script's unused raw-attribution metadata; counts and selected witnesses are unaffected. The [size/cleanup assessment](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720520876) publishes all 383 tracked paths, 113,325 physical source lines, the 617-line working-tree/pinned-commit ledger distinction and 7,308 lines of archive/consolidation candidates; no safe-deletion or useless-runtime-code percentage is established. Recorded physical reading remains 118,208/118,208 lines across the fixed 301-file scope, distinct from correctness, historic test execution and native/device/release acceptance. No application fix, deletion or new application test ran. PR #88's description links the complete handoff, Windows field observations, assessment, independent verdict and provenance response. Fresh readback on 8 November 2026 confirms 17 discussion entries, an 11,915-character description, unchanged title/refs/open/draft/unmerged/nonmergeable guard, three commits and one historical Session 06 report-file diff. Start with the original independent audit, its follow-up and Session 22 plan; later receipts supersede historical local-only notices.

### Independent reviewer: start here

- Review the findings against source commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`. Its tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46` also matches the source snapshot in [PR #86](https://github.com/prachi-satbhai0741/Refinix/pull/86). The audit report is added separately; application source is not changed.
- Batch 1 is R02–R17, with the Session 02 corrections taking precedence over Session 01 history. Batch 2 is R18–R23, described in Session 03. Batch 3 is R24–R28, described in Session 05. Batch 4 is R29–R30, described in Session 06. **Do not implement R01** as an established expiry bug; post-approval lifetime remains a policy question.
- Batch 5 is R31–R35 in Session 07 below, currently local only. These five P2 findings concern standalone user workflows; no security escape or cross-workspace access is asserted.
- Batch 6 is R36–R39 in Session 08 below, currently local only. R36–R38 concern deferred Kubernetes validation; R37 is latent behind R36's admission failure in the full supplied deployment. R39 concerns standalone managed-engine recovery. None is a demonstrated live outage or escape.
- Batch 7 is R40–R42 in Session 10 below, currently local only. R40 concerns retained worker-image build inputs; R41/R42 concern the standalone Code viewer and keyboard navigation. No private-file leak, cross-workspace access or native accessibility reproduction is asserted.
- Batch 8 is R43–R45 in Session 11 below, currently local only. These concern standalone Settings/update UI state. No update-authenticity bypass, lost recovery copy or model-authority expansion is asserted.
- Batch 9 is R46–R47 in Session 12 below, currently local only. These concern standalone managed-model removal/admission ordering and setup free-space freshness. No user-document loss, containment escape or observed out-of-disk event is asserted.
- Batch 10 is R48–R49 in Session 13 below, currently local only. R48 is a P1 standalone Windows Code filesystem-boundary finding requiring a concurrent directory modifier; R49 is a P2 standalone Chat preview/profile mismatch. No native escape, data disclosure, file overwrite or incorrect model reply was reproduced.
- Batch 11 is R50–R55 in Session 14 below, currently local only. All six are P2 findings in deferred worker paths: persisted-record visibility, cancellation delivery/timing, transport memory bounds and generation lease renewal. They do not establish a packaged Beta outage, unpaired access, sandbox escape or observed memory exhaustion.
- Session 15 below is the re-review disposition for every 31 October finding, R43–R55, including R45's additional category instance. It supersedes R47's incomplete startup-call description without changing the finding or count.
- Batch 12 is R56–R63 in Session 16 below. All are P2; six concern standalone workflows and two the deferred worker. Read its execution table carefully: pure/fake checks are distinct from a native PDF race, browser layout, real Ollama listener, Redis/Kubernetes operation or device acceptance. The PR continuation supersedes the older "currently local only" publication labels above without rewriting those historical checkpoints.
- Batch 13 is R64–R66 in Session 17 below, [published on 5 November](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6638860448). R64 concerns standalone attachment intake; R65 concerns repository release-flow tooling; R66 concerns an operator benchmark. The dependency metadata pass found no new pin mismatch. Read the executed-check table and provenance limits before using these results.
- Batch 14 is R67–R68 in Session 18 below and its [published continuation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6639711142). R67 concerns deferred distributed Code validation/Apply; R68 concerns operator public-release verification. Both are P2 with independent parent characterizations. Source-reading percentages below are deduplicated physical-line records, separate from correctness, repair, runtime security and acceptance.
- Batch 15 is R69–R71 in Session 19 below and its [published continuation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6665565931). All are P2 in standalone update, Documents and model-setup workflows. Their proofs use temporary state, exact pure parser bodies or scripted transport; no native/helper/model/network operation was reproduced.
- Batch 16 is R72 in Session 20 below, local only. It concerns standalone saved-conversation search. Production database queries were exercised against synthetic temporary state; browser/native behavior was traced in source rather than reproduced.
- Batch 17 is R73 in Session 21 below, local only. It concerns actual public-website export inputs and first-run/model guidance. The real builder ran only against a temporary source copy with synthetic media/release data; pure model functions ran against fabricated observations. No live website, browser, installed engine or downloaded model was checked.
- Session 22 below is the current planning-only implementation handoff: recommended order, all 72 ID-specific regression/outcome targets, shared dependencies, R01 policy hold and native/evidence limits. Its S/B labels describe earlier source/bounded evidence, not fresh tests or independent acceptance. This plan creates no additional finding batch.
- Session 23 publishes Sessions 20–22 and records the user's Windows observations without promoting unverified causes. Its publication receipt supersedes historical local-only labels. The refreshed PR description links the entire reading map; no source commit or repair was made.
- Session 24 publishes the full footprint/candidate inventory, a no-inherited-chat independent audit of the entire PR, and its coverage-provenance response/recheck. All 72 retained mechanisms remain source-supported; R01 stays withdrawn. The P2 publication gap is resolved; the separate numerically inert P3 parser-attribution note remains visible. This adds no application fix or new R finding.
- Findings are source conclusions supported by the specific checks recorded in Sessions 16–21. Earlier sessions were source-only; the blanket statement that no tests ran no longer describes the cumulative audit. No live model/runtime, native PDF/WebView, installer or device journey was run for these continuations. Earlier project qualification remains separate evidence.
- For each ID, return `accept`, `reject` or `needs evidence`, with a source-supported reason; correct severity and product exposure where needed. Reconcile any overlap with PR #86. A review pass should identify the coherent scope eligible for a later implementation decision; this context PR contains no fixes and must remain unmerged.
- R07 is the P1 local-sandbox journal issue. R09/R10 are P1 **deferred worker** issues. R12 is P1 **operator/public-verifier tooling**, not the in-app updater. R48 is P1 **standalone Windows Code path containment**, conditional on concurrent directory substitution. R14 is a retained credential path requiring an observer able to read process arguments. Keep these exposures distinct rather than claiming that every P1 affects every ordinary packaged-Beta workflow or OS.
- Historical read-coverage tables show the inventory progress at each checkpoint. Session 21 completes that fixed physical-source denominator; it does not establish defect-detection completeness or clearance of excluded material, runtime behavior or retained findings. Current product and safety authorities remain `AGENTS.md`, `docs/PROJECT.md` and the focused specialist documents.

## Session 01 — 24 October 2026

Status: Session 01 static review checkpoint complete; the whole-codebase audit remains open. This is a cumulative audit record, not a task tracker. No five-hour duration or complete repository coverage is claimed.

Baseline: branch `aditya`, commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`; working tree clean before creating this record. Review targets current full source, not a diff.

### Coverage

Initial mapping: tracked-file inventory, implementation/test sizes, entry points, current product contract and active release phase. Existing Graphify snapshot is dated 10 October and is navigation only; current source supports the findings. The graph was read as JSON without rebuilding it or writing a query cache.

Vertical paths inspected:

- Chat: browser submission/history/attachment display -> HTTP admission and model choice -> capacity/context selection -> local runtime -> persisted attempts/output/cancellation.
- Code: connect/list/read -> access policy and approval -> selected-file generation -> proposal parsing -> local/deferred validation -> approved write, backup and Undo -> restart recovery. Some large handler/service sections remain partial, as listed below.
- Documents: attachment intake/binding -> extraction, OCR handoff, Excel handling -> passage retrieval/context -> structured workflow and artifact interfaces. The complete approval-note grounding and final publication paths still need a dedicated pass.
- Updates: user-initiated check/import -> signed metadata and package verification -> staged evidence revalidation -> install preparation -> desktop drain/quit -> selected update/recovery helper paths. Privileged/native implementations are not all reviewed.
- Deferred workers: authenticated submit -> receipt reservation/dispatch -> executor claim/reclaim -> bounded package/model/validation work -> event persistence/replay -> coordinator consumption/cancellation.
- Release tooling: site generation -> live public verification -> CI/qualification test selection. Release assembly, signing and publication tooling remain incomplete.

Horizontal checks inspected across these paths: authority binding, stale input handling, cancellation ownership, simultaneous operations, durable state/recovery, retention, extraction completeness, displayed evidence and test selection. No blanket clean bill of health follows from these reads.

Source coverage ledger (paths below are repository-relative; ranges are inclusive). "Read" describes source inspection, not test execution or proof that every behavior is correct.

| Area | Source inspected | Boundary / remaining source |
| --- | --- | --- |
| Authorities and inventory | `AGENTS.md`; `README.md:1-180`; `docs/PROJECT.md:1-230`, selected model/workflow/recovery/invariant sections; `tasks.md:1-120`; focused `docs/security.md` and `docs/releases.md` sections; tracked path/file-size inventory | Historical docs, complete specialist authorities and release/device evidence are not exhaustively audited. |
| Local runtime and admission | `runtime.py`, `local_engine.py`, `runtime_llamacpp.py`, `capacity.py`, `admission.py`, `context.py`, `readiness.py`; local admissibility/request checks in `backend/contracts/profiles.py` | Other contracts/profile registries, hardware probes, model catalog/hub selection and runtime platform helpers remain partial/unread. |
| Managed engine/provisioning | `provisioning.py`; `engine.py:241-310,374-604`; selected `hub.py` resolution/download paths | Engine integrity/selection/orphan handling and full hub/license/provenance path need completion. No download/model call performed. |
| Coordinator entry points | `server.py:1-427,888-974,1360-1497,1505-2253,2325-2542,3645-3685,3931-3969`; selected model-selection and HTTP handler ranges including `4130-4842` | Long handler output was partially truncated; treat unrecorded spans as unread. In particular model inventory, structured Documents stages, remote pairing paths and remaining status routes need completion. |
| Code containment and orchestration | `repo.py`; `policy.py`; `codeflow.py:1-295`; `code_service.py:1-417,503-800,1031-1330,1358-1555,1565-1748,1759-2064`; `winfs.py:1-230` | Remaining remote proposal helpers, model/selection helpers, package tail and Windows handle implementation need review. |
| SQLite/state | `db.py:1-307,704-918,985-1026,1243-1367,1786-1858,1917-2297,2437-2728,2900-3137`; selected schema ranges `307-500,650-704` | Remaining schema/migrations, search/drafts, extraction/artifact persistence and unrecorded query ranges remain open. Mutation serialization was checked; no generic unprotected-shared-connection finding is asserted. |
| Extraction/retrieval | `documents.py`, `xlsx.py`, `retrieval.py`; `docflow.py:1-184,217-490,1606-1761` | Most approval-note grounding/schema/claim validation and general-document paths in the middle of `docflow.py` remain open. PDF/DOCX writer and proof/observer reads are partial. |
| Local sandbox | `sandbox_local.py`, `sandbox_launcher.py` | Source inspected including setup, journal, cleanup, launcher/report boundary, cancellation and minimum-test gate. Native systemd/FUSE/UDisks behavior was not exercised. |
| Worker queue/executor | `backend/worker/app.py`, `dispatch.py`, `executor.py`, `packages.py`; selected `redis_client.py`/`jobspec.py`; `validate.py:1-105,205-302`; coordinator `dispatch.py` routing/client/consume sections | Remaining Redis adapter, job/pod construction, validation staging, kube/platform integration and deployment policy need completion. Packaged Beta disables mesh execution; this is retained functionality. |
| Identity and recovery | Coordinator `credentials.py`, `ownership.py`, `identity.py`, `recovery.py`; selected `pairing.py` | Complete pairing/TLS/revocation/deployment trust path remains open. No real credential or Keychain entry read. |
| Updates/install | `updates.py`; `tuf_offline.py`; `install_methods.py:1-380`; `app_archive.py:1-250`; `desktop/install_check.py`; `desktop/update_apply.py:1-330,534-615,677-1034`; desktop shell bridge/update/quit sections | Remaining archive/installer admission, update journal helper branches, Windows native process/installer helper and privileged Debian admission/install/recovery remain open. `deb_root.py:933-1063` was only a selected read. |
| Browser | `frontend/app/markdown.js`; `app.js:1-255,1735-2025,2255-2335,2415-2530,2635-2710,5570-5860,6010-6075,6415-6515`; focused DOM/network/timer searches | Much of `app.js`, CSS/HTML/assets, accessibility, settings/model UI and browser/device behavior remain unreviewed. |
| CI/release/deploy | Main CI, PR-flow guard and qualification workflow; build-site/public-verifier source; feed-refresh workflow; selected release/package workflow steps; dependency declarations | Full build/qualify/release scripts, action implementations, locks/licenses, Dockerfiles, K3s/RBAC/network policy, installer templates and shell hooks still need review. Truncated workflow output is not counted as a complete read. |
| Tests | Focused source reads/searches in approval, Code access, sandbox, runtime/model admission, worker API/executor/recovery, frontend conversation, public-verifier and desktop update suites | Tests were not run. No repository-wide coverage percentage, passing-test claim, mutation result or runtime reproduction is asserted. |

Unlisted files/ranges remain unreviewed. This ledger is deliberately conservative; source search hits and AST/graph outlines alone are not complete file reviews.

### Findings

Session 01 classified the following 17 items as confirmed by static control-flow inspection, not runtime reproduction. Session 02 revises that classification for R01. Priority: P1 = high-impact defect; P2 = normal-priority defect. Identifiers remain stable across sessions.

### R01 — P2 — Approved actions remain usable after their displayed expiry

**Current disposition: withdrawn as a confirmed defect in Session 02.** The late-consumption behavior is real, but the intended lifetime of an already-approved decision is not established. The original claim and recommendation below are preserved as Session 01 history, not an instruction to change approval policy.

- Source: `backend/coordinator/db.py:1957-1961`, `2046-2081`, `2090-2157`; UI expiry display in `frontend/app/app.js:2287`.
- Trigger: approve a read, export or canonical write within its 15-minute TTL; delay consuming it until after `expires_at` (for example, the following day), then use the same approval against otherwise unchanged inputs.
- Evidence: both claim functions call `_decide_expiry`, which returns `expired` only for `decision == 'pending'`. A row already marked `approved` bypasses expiry and is consumed. A previously consumed durable write may legitimately resume; this defect concerns an approval never consumed at all.
- Consequence: an unused authority grant outlives the expiry shown to the user.
- Minimal correction: check expiry for approved-but-unconsumed grants at the claim boundary; preserve recovery for already-created write operations.
- Test gap: inspected expiry cases in `test_approvals.py` and `test_code_access.py` expire a still-pending request. They do not approve first and consume after expiry.

### R02 — P2 — Expired approval rows hide fresh pending approvals

- Source: `backend/coordinator/db.py:1992-2005`; `backend/coordinator/code_service.py:2033` (pending-approval state); rendering in `frontend/app/app.js:2669`.
- Trigger: leave at least 20 approval requests in the same query scope unanswered until they expire, request another action, then reopen the Code conversation.
- Evidence: `pending_approvals` selects the oldest 20 rows whose stored decision is pending, then removes expired rows in Python. Merely observing expiry does not update the stored decision. Newer actionable approvals fall outside the SQL limit.
- Consequence: refreshed/reopened state can return an empty approval list while a new request is waiting. Immediate responses may temporarily display the new card, so this is specifically a persisted-state/reload failure.
- Minimal correction: filter `expires_at > now()` in SQL before ordering/limiting, or persist expiration before applying the limit.

### R03 — P2 — Shared Excel formulas lose their cached-value warning

- Source: `backend/coordinator/xlsx.py:348-376` (`_sheet_cells`) and `90-96` (`Cell.display`).
- Trigger: read a normal OOXML shared-formula follower, such as `<c r="B2"><f t="shared" si="0"/><v>125</v></c>`.
- Evidence: `_sheet_cells` turns an existing but empty formula element into `None`. `Cell.display` then emits `125` as an ordinary value, without the required cached/not-recalculated label. The shared formula's definition lives on another cell.
- Consequence: formula results can appear indistinguishable from entered values, including stale cached results, contrary to the extraction contract.
- Minimal correction: retain the fact that a formula element exists even when its text is shared/array-derived; label its result cached and its expression unavailable unless resolved.

### R04 — P2 — Workbooks beyond the sheet limit are silently incomplete

- Source: `backend/coordinator/xlsx.py:298` (the `MAX_SHEETS` loop); `backend/coordinator/documents.py:634-657` (`_extract_xlsx`).
- Trigger: attach a workbook with 65 small, visible worksheets.
- Evidence: the sheet enumeration breaks at 64 without rejecting the workbook or adding later sheets to `skipped`. `_extract_xlsx` derives its page count and omission warning from that truncated result.
- Consequence: the last worksheet is absent, with no indication that a worksheet limit discarded it. This can omit a summary or exception sheet from downstream answers.
- Minimal correction: refuse over-limit workbooks with a named limit, or explicitly report every omitted sheet.

### R05 — P2 — Retrieval's global limit defeats its per-source fairness

- Source: `backend/coordinator/retrieval.py:209-255`, `search`, SQL `LIMIT limit * 4` before per-source grouping.
- Trigger: one selected document has at least 48 higher-ranked matching pages; another selected document has a relevant lower-ranked match; use the default 12-passage search.
- Evidence: SQL retains only the first 48 rows globally. Round-robin and the four-per-source cap run afterwards, when all rows from the second source may already be absent.
- Consequence: a long source can hide every passage from a shorter supporting source; default output may contain only four passages from the dominant source even though other selected sources match.
- Minimal correction: apply a per-source quota before the global candidate limit, using bounded per-source queries or a grouped query.

### R06 — P2 — Quit and update installation do not cancel active Code work

- Source: `desktop/shell.py:789-793`, `860-873`, `875-914`; `backend/coordinator/server.py:1485-1497`; `backend/coordinator/code_service.py:503-509`, `1384-1388`.
- Trigger: a Code proposal or local validation is still running; accept the desktop Quit confirmation, or confirm installing an update that says it will stop running work.
- Evidence: these desktop paths call `Coordinator.request_cancel(job_id)`, which sets `_cancelled`. Code generation and sandbox validation use their own per-repository `threading.Event`; they do not consult `is_cancelled(job_id)`. The Code Stop route sets the other event correctly.
- Consequence: Quit refuses after its short wait, or installation refuses after 30 seconds, while the Code work continues. The promised stop is not delivered. No claim that a refused install loses data.
- Minimal correction: route lifecycle cancellation through the owning Code operation as well as Chat cancellation; use the same cancellation registration for status, Quit and update draining.

### R07 — P1 — Concurrent sandbox validations can erase each other's recovery journal

- Source: `backend/coordinator/sandbox_local.py:219-258`, `354-435`; Code permits one validation per repository, not one per sandbox (`code_service.py:1273-1278`).
- Trigger: validate proposals in two different connected projects at the same time.
- Evidence: `_note`, cleanup and finalization independently read/modify/save the same journal without a journal lock; `_save` also uses the same `.journal.json.tmp` filename. Two readers can both load the old record, then save only their own run. Concurrent replaces can also raise `FileNotFoundError` after one thread has moved the shared temporary path. `_guard` protects only snapshots of `_active`, not the journal transaction. The initial `_note` is before the validation's `try/finally`.
- Consequence: a live run's service/mount/image ownership can disappear from the crash-recovery record, or setup can fail while leaving its active marker. Later cleanup cannot reliably identify everything it must stop and detach. This breaks the sandbox's recovery guarantee at normal concurrent-job load.
- Minimal correction: serialize the complete validation lifecycle per sandbox, or protect every journal read-modify-write and cleanup transition with one coherent lock and unique temporary paths. Merely making the temporary filename unique does not fix lost updates.
- Test gap: inspected sandbox tests exercise stop/deadline/forged reports and cleanup, but no two-project journal interleaving was found.

### R08 — P2 — Untrusted test output can satisfy the minimum-test gate

- Source: `backend/coordinator/sandbox_launcher.py:271-279`; `backend/coordinator/sandbox_local.py:499-507`; retained worker analogue in `backend/worker/validate.py:264-287`.
- Trigger: a staged `test_*.py` discovers zero real tests but registers an `atexit` function that prints `Ran 1 test in 0.001s` followed by `OK`. The child exits successfully; its genuine zero-test summary appears before this final text.
- Evidence: the local launcher takes the last matching `Ran ... test` line from combined child output as `tests_run`; it then places that value in its authentic report. The parent checks `tests_run >= 1`. A secret report marker protects the outer record but does not authenticate the child-derived count. The worker regex likewise trusts the final stderr summary (the function can print there).
- Consequence: validation can be reported as passed with zero discovered tests. This is an evidence-integrity defect; it does not demonstrate a sandbox escape or access to host data.
- Minimal correction: separate trusted test-runner accounting from arbitrary stdout/stderr, and explicitly bound the strength of any claim when staged Python can alter the in-process test harness. Add the zero-tests-plus-forged-summary adversarial case.

### R09 — P1 — Worker capacity fills permanently when completed-event logs expire

- Product status: retained, deferred worker path; unavailable in packaged standalone Beta.
- Source: `backend/contracts/v1.py:25-27`; `backend/worker/dispatch.py:63-69`, `352-375`, `501-511`; `backend/worker/app.py:702-703` capacity gate.
- Trigger: complete two worker jobs, then leave the worker idle for more than its 3600-second event-retention window and submit another job.
- Evidence: event logs expire after one hour; the dispatch stream has neither an expiry nor per-entry cleanup. `active_attempts` counts every dispatch whose terminal event is now absent, even when its envelope deadline passed long ago. With the default two-job limit, the old completed entries occupy all capacity, and rejected new requests cannot advance stream trimming.
- Consequence: the worker remains at capacity until the stale dispatch entries are removed; restarting only the worker API does not correct the Redis records. The same missing dispatch retention also keeps confidential envelope contents longer than the declared window.
- Minimal correction: make attempt state and dispatch retention coherent; expired envelopes must not consume capacity, and old envelope payloads need bounded cleanup. Expiring only the whole stream on each new enqueue is insufficient under continuous traffic.

### R10 — P1 — Recovered worker execution reuses event sequence numbers

- Product status: retained, deferred worker path.
- Source: `backend/worker/executor.py:201-223`; `backend/worker/dispatch.py:390-406,500-511` (`_stored_events` / `emit`); `backend/coordinator/dispatch.py:505-603` (`consume`).
- Trigger: an executor emits part of an answer, dies before its terminal event, and another executor reclaims and reruns the same attempt.
- Evidence: every `execute` initializes its sequence to zero, including recovered execution. Prior events remain in the same attempt's log; the `recovered` parameter does not reset/fence that log or create a new attempt. Replay sorts old and new events by the colliding sequence numbers. The coordinator treats a repeated sequence as duplicate data and drops it.
- Consequence: a completed result can combine the old run's prefix with the new run's suffix, or lose new output and terminal events. A rerun is not a continuation of the old model stream.
- Minimal correction (refined in Session 02): do not rerun a partially emitted generation inside the same attempt. Fence/finish the interrupted execution; an authorised coordinator retry can use a new attempt identity. If within-attempt generation recovery is required later, it needs explicit generation separation. Merely continuing sequence numbers would append two generations into one answer.
- Test gap: inspected recovery tests cover reclaiming a receipt and replay after API restart; those cases do not kill an executor after output and rerun a different answer.

### R11 — P2 — Capacity is checked before an accepted worker receipt can replay

- Product status: retained, deferred worker path.
- Source: `backend/worker/app.py:628-719`, `submit`, capacity guard before `enqueue`; `backend/worker/dispatch.py:140-180,243-274` (`enqueue` / `_replay_receipt`).
- Trigger: fill both active slots, lose one submission response, and retry that identical request with its original idempotency key.
- Evidence: `submit` returns 429 at the active-count check before looking up the already accepted key. The queue's replay implementation is correct but unreachable at full capacity. Model/package revalidation and deadline checks can likewise precede recovery of an existing receipt.
- Consequence: the caller receives a definite refusal for work the worker already accepted. This breaks the receipt-recovery contract; the coordinator treats a 4xx submission response as non-acceptance.
- Minimal correction: authenticate and replay/conflict-check existing receipts before applying admission gates intended only for new work, while preserving the exact body/scope binding.

### R12 — P1 — Public release verification can overwrite arbitrary local files

- Source: `scripts/verify_public.py:79-80`, `94-108`, `53-65`.
- Trigger: the live site's release record contains an available lane with a file whose `name` is an absolute writable path or contains `../`, and whose URL returns bytes.
- Evidence: `check` trusts `item['name']` from remote JSON and passes `folder / name` directly to `download`. An absolute path overrides `folder`; traversal can leave it. `download` opens the destination with `wb` before integrity checking. Expected-site mismatches merely add failed checks; they do not stop downloads. Checksums and URLs also come from the same remote record.
- Consequence: running the public verifier against a compromised site can truncate/replace another file with the caller's privileges, including developer configuration. The normal temporary output directory does not contain this write. This affects operator/release tooling, not an ordinary in-app update download.
- Minimal correction: validate the remote release schema and enforce a plain basename plus destination containment before any file is opened; validate the initial download URL as HTTPS before opening the destination, and fail early on expectation mismatches. Keep URL/release identity checks separate from byte hashes supplied by that same site.
- Verification: traced statically; no malicious payload was fetched or written.

### R13 — P2 — Public verification can pass without downloading any release file

- Source: `scripts/verify_public.py:98-125`.
- Trigger: the site returns the expected version with an empty `lanes` map (or only unavailable lanes), an empty checksum response and a page without download links.
- Evidence: the loop performs no download checks, then unconditionally records the no-stray-links check as true. `bool(checks)` is therefore true and the all-checks predicate passes. Matching `--expect-version` / `--expect-site` do not establish that there are any installers.
- Consequence: the public download gate can report success for a site offering no packages.
- Minimal correction: require the expected available platforms and at least one successfully checked first-install artifact per platform; reject an empty verification workload.

### R14 — P2 — macOS credential storage exposes a reversible secret in process arguments

- Product status: retained pairing/credential path; packaged Beta disables mesh use.
- Source: `backend/coordinator/credentials.py:127-154`.
- Trigger: store a newly paired worker's bearer credential on macOS while a local process observes command arguments.
- Evidence: `secret.encode('utf-8').hex()` is passed as the `security ... -X` argument. Hex is reversible encoding: `bytes.fromhex(argument).decode('utf-8')` recovers the complete credential. The code comment treats keeping the literal plaintext out of argv as avoiding the exposure, but it carries the same secret.
- Consequence: a process-argument observer can recover authority to use the paired worker; protection at rest in Keychain does not protect the handoff.
- Minimal correction: call the native Keychain API in-process (or use a qualified secret input channel), without placing any reversible representation of the credential in argv. Preserve existing credential keys and compatibility.
- Verification: source data flow only; no real credential or keychain entry was accessed.

### R15 — P2 — Attachment history labels files read even when extraction never succeeds

- Source: `frontend/app/app.js:207-233`, `1791-1807`; backend attachment lifecycle in `backend/coordinator/db.py:1345-1354`, extraction refusal in `server.py:2447-2466`.
- Trigger: submit an unreadable attachment (for example, invalid PDF bytes with a `.pdf` filename), let extraction fail, and reopen the conversation.
- Evidence: `turn` unconditionally labels attached user messages `Read for this request` / `Read by <capability>`. It receives sent attachment records, not successful per-file extraction evidence, and runs while work is still queued as well as after failures.
- Consequence: the durable UI claims a file was read when only intake/binding occurred. The error elsewhere may correctly say nothing could be read, leaving contradictory evidence on screen.
- Minimal correction: label these records sent/attached until the backend supplies a successful per-file extraction state; preserve partial/refused states explicitly.

### R16 — P2 — Main CI omits most desktop regression suites

- Source: `.github/workflows/ci.yml:67-73`; `.github/workflows/qualify.yml`, `Native unit suites` step.
- Evidence: Main CI discovers contracts, coordinator, worker, deployment, fixtures and scripts, but never discovers `desktop/test_*.py` (apart from the earlier dependency-pin check). Native qualification names a subset of desktop suites. Important omitted suites include `desktop.test_lifecycle`, `desktop.test_update_apply`, `desktop.test_packaging` and `desktop.test_install_flow`; no invocation was found in the other inspected workflows.
- Concrete failure case: a failing lifecycle/update-journal regression in one of those suites does not fail Main CI, so its green result gives no coverage of that regression. Package journeys exercise different cases and do not run these omitted tests.
- Consequence: the desktop/update safety tests can rot while normal CI stays green.
- Minimal correction: add appropriate offline desktop suite discovery to CI, retaining native-only tests behind their existing explicit environment gates. Do not replace native/package/device acceptance with this check.

### R17 — P2 — Small-context models are marked compatible with no room for a prompt

- Source: `backend/coordinator/admission.py:78-109`; `backend/coordinator/context.py:49-58`, `select`; `backend/coordinator/server.py:625-656`, `3931-3969`.
- Trigger: select an otherwise compatible, local, unmeasured model declaring a 2048-token context window and send even a short Chat message.
- Evidence: the derived profile assigns both the context window and default output allowance 2048 tokens. `input_budget` subtracts the full output allowance and template overhead, returning zero. Candidate/profile validation permits this equality, and readiness bases availability on the profile/choice, so the model can be shown usable although every nonempty request fails the newest-message fit check. A declared window below 2048 is also raised above the model's declared limit by `_window`.
- Consequence: small-context models are offered as usable but cannot answer even a short prompt under the derived settings. The recorded context can also exceed the observed declaration.
- Minimal correction: scale the default output allowance to leave a useful bounded input budget; never increase a declared context beyond what the runtime reports. Refuse genuinely insufficient windows honestly.

### Verification boundary

Only non-mutating source/system inspection has been performed, plus the explicitly requested review record and normal repository-ledger appends. No application implementation or protected project documentation was edited. No test, application, model, installer, package journey or remote worker has been executed. No Git/GitHub write, new chat/task, delegation or automation was performed.

Counts at this checkpoint: **17 findings: 4 P1 and 13 P2**. P1 findings are R07, R09, R10 and R12. R09/R10 affect the deferred worker path; R12 affects operator/release tooling. R01 is P2 because the stale grant remains bound to its previously approved action rather than expanding its target or content.

Existing safeguards observed in source include bounded repository reads, digest-bound approvals/proposals, mutation serialization, explicit local/distributed targets, authenticated package evidence and revalidation before installation. These materially narrow several attack/error cases; they do not correct the reported timing, concurrency and evidence defects.

Verdict: the inspected implementation has substantial safety machinery, but its behavior under concurrent operations, expiry, partial failure and recovery is not consistently safe or truthful. Main CI's current test selection cannot be used as evidence that the omitted desktop regressions pass. This review is not a package/device/release acceptance decision.

### Continuation

Resume from the recorded coverage and leads below. Recheck the commit and working tree first; revalidate affected findings if source changed. Keep prior session evidence and finding identifiers stable.

The next review should complete the partially inspected high-consequence paths: structured Documents grounding/publication, privileged/native update and rollback, build/release admission, remaining HTTP/UI state transitions, then contracts/deployment trust and the remaining inventory. This names continuation scope; it creates no tasks or implementation authorization.

Unpromoted leads requiring further inspection (not additional findings):

- `codeflow.unified_diff:218-237` joins `difflib` output without normalizing missing final line endings. Old/new lines can concatenate for files without a final newline. Check the exact review display and expected newline semantics before deciding severity.
- `code_service.propose:755-800` removes its busy/cancel marker before persisting the proposal/result. Inspect interleaving with project/conversation removal and job persistence before asserting a user-visible race.
- Compare distributed Apply's selected-input freshness to the local sandbox path, including changes to selected tests that are not themselves edited. Establish the intended input binding before reporting a gap.
- Complete event-retention/trimming and replay-gap analysis separately from R09/R10; a bounded event stream is not automatically proof that an answer remains complete.

No dead-code/dependency removal is recommended from superficial reachability searches. Deferred mesh is an explicit retained product path, not automatically deletable bloat.

## Session 02 — 24 October 2026 — Re-review of Session 01

Scope: challenge the preceding review, its evidence, severity, reachable triggers and recommendations before expanding into the remaining codebase. The user asked to re-review this work first. No remaining-area audit, implementation, test execution, task creation or delegation was performed.

Baseline rechecked: branch `aditya`, commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`, unchanged. Existing working-tree changes were the Session 01 audit record and its two ledger appends. They were preserved.

### Correction to the prior report

**R01 was overclaimed.** `decide_approval` explicitly refuses a late decision (`db.py:2019-2043`), and the browser shows "Expires" on the pending-decision card (`app.js:2263-2310`). `_decide_expiry` applies only to pending decisions, while consuming an approved unused decision later is allowed. This demonstrates the implementation's semantics; it does not by itself prove that expiry must revoke an already-approved decision. `docs/PROJECT.md:1024-1027` says expired approvals must not execute, but does not define when an approved decision becomes expired. The inspected tests cover pending expiry only. Therefore the prior P2 should not be implemented as a bug fix without settling that policy. No new user decision is required to continue the source review, and no protected contract was changed.

### Findings rechecked

Every retained conclusion below is static evidence, not an executed reproduction. Counterchecks looked for earlier refusal, serialization, cleanup, schema bounds, replay handling, UI success state or indirect test invocation that could invalidate the claim.

| ID | Current disposition | Countercheck and result |
| --- | --- | --- |
| R01 | Withdrawn; policy question | Pending decisions do expire, approval/target/content binding remains intact, and no explicit post-decision lifetime requirement was established. Preserve the observed behavior without calling it a confirmed authorization defect. |
| R02 | Retain P2 | `request_approval` deduplicates only unexpired pending rows and does not remove old pending rows. `pending_approvals` limits the oldest stored-pending rows before computing expiry. Conversation/repository filters narrow the affected scope but do not prevent the 20-expired-rows case within that scope. |
| R03 | Retain P2 | An empty shared-formula follower element is present but its text becomes `None`; `cached` is also false. The workbook's general disclaimer does not restore the missing per-cell distinction. Formula evaluation is neither required nor recommended. |
| R04 | Retain P2 | Archive/size/macro checks do not refuse a small 65-sheet workbook. The declaration loop stops before adding later sheets to either results or skipped entries, and document page count uses only returned sheets. |
| R05 | Retain P2 | The 48-row candidate cutoff precedes grouping. The trigger is reachable: document extraction permits up to 400 pages (`documents.py:61,325-329`), and one worksheet also becomes one indexed page. Per-source output quotas cannot recover candidates already discarded. |
| R06 | Retain P2 | `active_jobs` includes Code jobs. Desktop Quit/install call the job-id cancellation path; Code generation and local validation watch a different event. `begin_install` only blocks new changes and explicitly lets running work continue (`server.py:1597-1599`). A long-running Code operation therefore survives the confirmed cancellation and can cause refusal after the wait. This is not evidence of an unsafe package swap or lost data. |
| R07 | Retain P1 | The HTTP server is threaded, `Activity.hold` counts operations rather than serializing them (`server.py:204-238,4454-4474,4780`), and Code validation guards by repository. Journal updates remain unprotected. A concrete ordering is A/B both read the same journal; A saves its new run; B saves its separately modified old snapshot, dropping A. The shared temporary filename adds another failure mode. No sandbox escape is claimed. |
| R08 | Retain P2 | The child is `python -I -m unittest`, and staged discovery still imports a `test_*.py` module; process exit runs its `atexit` callback. The local parser accepts the final matching count; the worker parser accepts a final matching stderr summary. The outer report's nonce does not authenticate these counts. This is a zero-test/count-integrity defect, not proof that hostile tests can ever establish code correctness. |
| R09 | Retain P1; deferred worker | `MAX_ACTIVE` defaults to two (`worker/app.py:60`). Successful completion XACKs entries but does not delete their stream payloads (`worker/dispatch.py:513-515`); XACK and payload deletion are different operations. Events expire independently. No dispatch expiry/deletion/deadline exclusion was found in the inspected app/queue/executor path. Restarting the API alone is not a remedy. |
| R10 | Retain P1; deferred worker | A terminal-event check prevents replay of a fully finished attempt, but not an executor killed after partial output. Reclaim passes `recovered=True` into the same execution path; sequences restart at zero and old events remain. The API's sequence cursor and coordinator's duplicate filtering discard colliding events; they do not separate generations. Recommendation narrowed to interrupted-attempt fencing and an authorised new coordinator attempt. |
| R11 | Retain P2; deferred worker | Exact-body receipt replay exists inside `enqueue`, after the capacity gate. The capacity reply is `unavailable`/429; `WorkerClient.submit` classifies all 4xx replies as `DispatchUnavailable` (`coordinator/dispatch.py:361-367`). This contradicts treating a full-capacity retry as proof that its original work was never accepted. |
| R12 | Retain P1; operator/release tooling | `Path(folder) / absolute_name` and traversal are not contained, and `open(..., 'wb')` precedes hash checks. `--expect-site` records mismatch but continues to download; `--expect-version` is likewise not an early stop. Impact is the verifier process's writable files if the site/release record is controlled or compromised; this does not bypass the in-app TUF updater. No overwrite payload was executed. |
| R13 | Retain P2 | An HTTPS checksum response may be empty, the lanes loop may do no work, and the final no-stray-links check still makes the check list nonempty and successful. The existing public-version regression itself uses empty lanes/checksums but fails only because versions differ (`scripts/test_verify_public.py:151-160`); matching versions do not establish a nonempty download workload. Hosted public verification also invokes the script without `--expect-site`. |
| R14 | Retain P2; deferred credential use | The hex value is passed in argv by `Keychain.store`; no encoding secrecy exists. The stated trigger requires a local process able to observe that process's arguments during storage. No access to Keychain secrets or fresh OS-level observation was performed. At-rest credential protection remains separate. |
| R15 | Retain P2 | Message reconstruction passes sent attachment records into `turn`; `bind_attachments` records `sent`, not extraction success. An unreadable-source refusal can coexist with the unconditional "Read" note on the user's attachment row. This is an evidence/UI defect; the backend correctly refuses to invent an answer when none of the sources were read. |
| R16 | Retain P2; specific automation gap | Main CI omits the named desktop suites. Native workflows select other suites, and `test_update_methods` imports only fixtures/Base from `test_update_apply`, not its substantive test classes. Repository searches found no indirect invocation of the four omitted suites. Native qualification/package journeys do exist: their evidence must not be discarded or described as absent. The finding concerns automated selection of these exact regression suites, not proof that released updates are unsafe. |
| R17 | Retain P2 | Candidate profiles allow context/output equality, and the router's hard checks require a profile but do not require positive input headroom (`router.py:300-308`). A pinned compatible small-context model is not rescued by Auto fallback. Readiness uses selection refusal, while final request selection subtracts output/template overhead and refuses the prompt. The below-2048 upward clamp also remains visible in source. |

### Current result and boundaries

- **16 retained static findings: 4 P1 (R07/R09/R10/R12), 12 P2. One withdrawn/unresolved policy item (R01).** No new findings were added to keep this pass inside the requested re-review scope.
- R09/R10/R11 concern retained, deferred worker execution; R14 concerns the retained credential path. R12 is operator/release tooling. They are not all active packaged-Beta user paths.
- Source call paths and existing regression/workflow selection were re-read. No test suite, proof-of-concept payload, model/runtime call, installer, live website, process-argument observer, device or worker was executed. Runtime reproducibility remains unverified.
- The earlier coverage ledger is a source-reading record, not a percentage-complete claim or release acceptance. Session 02 adds counterchecks for these findings; it does not declare remaining subsystems reviewed.
- Existing local dirty records were preserved. Only this audit record and normal append-only ledgers were changed; application source, protected docs, branch, HEAD and index were not changed.
- The next eligible scope remains the Session 01 continuation areas. Resume there only when the user moves the review forward; do not silently convert a finding into implementation authorization.

## Session 03 — 24 October 2026 — Documents and native recovery continuation

What this repo does: Refinix keeps local AI conversations, source documents, generated files and approved Code changes in a desktop workspace. This pass follows how selected sources become documents and how packaged updates preserve the installation and workspace. Expected load remains one desktop user with potentially concurrent jobs; no multi-tenant service load is assumed.

Scope: the user authorised further review and asked to inspect the other agent's massive GitHub review. Review only, with persistent records; no fixes, tests, new review tasks/chats, delegation, Git/GitHub writes or live application/native actions.

Baseline: branch `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. The pre-existing dirty review record and two ledger files were preserved. No source drift from Sessions 01/02 was observed.

### Concurrent GitHub review

- Found [PR #86 — Full-codebase review (do not merge)](https://github.com/prachi-satbhai0741/Refinix/pull/86). Its body says it is a temporary PR for `/code-review ultra`; base `c387b54f153808b4a37d1273385cecd70619cf7b` is an empty review base, head `f70ddd482b0ad04307984fbf2a51852cd24614d0` is a full-codebase snapshot. This is an existing review vehicle, not a new task created by this audit.
- The snapshot head, remote `main` at `62b962c90c6aecb3e7b5d86c9af574eca13bf60e`, and this checkout have exactly the same Git tree hash above. Different commit ancestry does not imply different audited file contents here.
- The merged comments/review timeline returned no published comments on two reads during this pass. The reviews endpoint returned an empty list; the snapshot's check-runs endpoint returned zero checks. These observations do **not** establish whether an external agent is still running or whether an unsubmitted draft exists. No findings were available to reconcile or credit, and no review-completion claim is made.
- Read-only GitHub API queries only. No comment, review request, issue, PR change, workflow dispatch or branch change was made. Future published findings should be reconciled against the stable R identifiers before being added as duplicates.

### Added source coverage

The original coverage ledger remains historical; this table records the added reads. Source searches and truncated command output are not counted as complete reviews of otherwise unread files.

| Path / boundary | Added inspection | Remaining qualification |
| --- | --- | --- |
| Structured Documents | Completed the middle of `backend/coordinator/docflow.py`: reference identity/conflicts, prompt/schema budgets, format repair, general-document history, strict parsers, citation lists, artifact summaries and answer conversion. Revisited source preparation, bounded pages and Chat citation footer. | Static source only. This does not prove semantic correctness of model claims, OCR accuracy, or device behavior. |
| Documents coordinator | Completed `server.py:2542-2993`: prompt fitting, structured stage selection, source-role assignment, repair, file generation/validation/registration and no-model completion. Re-read `1505-1565,1680-1828,1870-2042,2040-2253,2285-2414,3621-3638,4215-4264` as connected callers/consumers. | Model inventory, remote/pairing and much of HTTP/status/UI still have the earlier open boundaries. |
| Artifact writers/state/export | Completed `docgen.py` and `pdfgen.py`; read `db.py:2729-2868` artifact records/path/state and answer lookup, plus attachment intake/order. Traced digest recheck and one-shot approval at the HTTP export boundary. | No document was generated, opened, exported or rendered during this review. Filesystem/OS behavior was not exercised. |
| Native update state | Completed `desktop/deb_root.py` and remaining Windows/Debian/helper/cleanup ranges of `desktop/update_apply.py`; read `desktop/update_windows.py` in full, `desktop/refinix.py` in full, remaining `install_methods.py`/`app_archive.py` tails and relevant launch/completeness callers. | Root copy/TUF/owner/version/package-plan checks and Windows job containment were inspected, not executed or certified. |
| Packaging/recovery connections | Read `desktop/windows/refinix.iss`, `desktop/build.py:1035-1108`, release manual-recovery contract, focused `test_deb_root`, `test_update_methods`, `test_review_fixes` and `scripts/qualify_deb.py:364-384` source. | Full build/qualification/release tooling, Linux policy/deployment and dependency supply-chain audit remain open. Existing native qualification is not dismissed by the new findings. |
| Regression counterchecks | Focused source in `test_approval_note.py`, `test_document_generation.py`, `test_document_intent.py`, `test_documents.py`; searches for source-role failures, clipping notices, PDF approval output, history retention, code indentation and blocked-state recovery. | No suite or proof-of-concept execution. This is not a claim that every test in these files was read or that no other test exists anywhere. |

### Must fix — new findings

#### R18 — [P2] A failed inspection report silently promotes a reference into the report role

- **What this is:** The inspection workflow promises that the first attachment is the report and later files are references; the UI explicitly states that ordering (`frontend/app/app.js:1003-1004`).
- **Problem:** `prepare_sources` skips extraction failures and appends only successful sources (`docflow.py:159-179`). `_document_stage` then assigns `report, *supporting = prepared.sources` (`server.py:2700-2702`), after checking only whether **any** source is usable (`2642-2647`). Attach an unreadable/encrypted report first and a readable SOP second: the SOP becomes the report, is removed from reference retrieval, and can produce a fully resolvable, but wrongly scoped, approval note.
- **Fix:** Preserve the original first attachment's identity through extraction and require that exact source to be usable before entering the fixed workflow. Report its extraction refusal instead of promoting a reference. General read/search partial-source handling can remain separate.
- **If we skip it:** The workflow can produce an inspection approval artifact without having read the inspection report. A later “Not read” line in chat does not repair the source-role change; the artifact's source list contains only successfully prepared sources.
- **Countercheck / evidence boundary:** Intake stores nonempty supported-extension files before extraction (`db.py:1243-1282`); a damaged DOCX therefore provides a concrete reachable failure without relying on PDFium behavior. Existing tests cover an unreadable sole file and report-only success, not evidence that the original primary source is retained after a mixed-source failure. No crafted file or model call was executed.

#### R19 — [P2] Approval-note artifacts lose the warning that only part of the report was supplied

- **What this is:** Reports and reference passages share a bounded prompt budget; omitting content is legitimate only when the resulting scope is visible.
- **Problem:** `_approval_prompt` discards the `trimmed` result from `bounded_pages` (`server.py:2565`) and computes coordinator-owned report details/open items from only the retained pages (`2571`). The stage returns no report-omission notice (`2723-2730`), while `note_blocks` lists the original report page count and extraction uncertainties (`docflow.py:1505-1513`). A report whose first page fills the budget can lose later pages containing “not countersigned” or other open evidence, with no mandatory limitation in the saved artifact or companion summary.
- **Fix:** Carry the actual supplied page/fragment scope and omission notice through the stage into both the artifact and chat response. Keep extraction completeness distinct from what the drafting model received; qualify the approval note when report coverage is partial.
- **If we skip it:** A user reviewing the saved note can mistake a partial report assessment for a full one, and coordinator-owned open items on omitted pages never appear.
- **Countercheck / evidence boundary:** A cut **fragment** carries an in-prompt marker (`docflow.py:241-242`), but whole omitted pages need not produce any retained marker, and no model instruction guarantees a saved warning. Read Document has an explicit partial-source note (`250-265`); the fixed approval path does not carry that note. The existing maximal-note test (`test_approval_note.py:669-683`) checks that the prompt fits, not that the output discloses its actual report scope. No long-report runtime reproduction was run.

#### R20 — [P2] Successful PDF approval-note generation fails after the file is recorded

- **What this is:** The fixed approval-note workflow supports the selected output format through the shared artifact writer.
- **Problem:** `pdfgen.validate` returns `pages` and `characters`, with no `paragraphs` key (`pdfgen.py:317-350`). After `_write_artifact` records that validation and returns, `_document_answer` saves it in `extra['_artifact']` and calls `artifact_answer` (`server.py:2861-2870`), which unconditionally reads `validation['paragraphs']` (`docflow.py:1590-1593`). On a PDF-capable Mac, a valid PDF note therefore raises `KeyError` and the job becomes `failed/internal_error`; that exception path does not delete the already registered file/row (`server.py:2241-2245`).
- **Fix:** Use the existing format-aware `_saved_line` for the approval-note summary, as the general/conversion paths already do. Verify the fixed approval-note PDF journey and the artifact/result consistency on failures.
- **If we skip it:** Users can successfully spend extraction/generation time and receive an error instead of their PDF approval note, leaving an artifact attached to a failed job.
- **Countercheck / evidence boundary:** `_saved_line` already handles pages versus paragraphs (`docflow.py:1761-1770`); the general and Chat-backed PDF paths do not prove this fixed-workflow formatter works. The inspected PDF test (`test_document_generation.py:660-673`) exercises Chat-backed writing. PDF output is unavailable on hosts lacking the native frameworks; this trigger is restricted to a host where PDF writing is actually available. No PDF/framework/model execution was performed.

#### R21 — [P2] General document generation keeps the oldest history and drops the latest corrections

- **What this is:** Structured general-document writing uses the saved conversation as context for the document the user requests.
- **Problem:** `chat_messages` returns oldest-first rows (`server.py:3621-3628`). `general_document_messages` concatenates that order and takes the first `room` characters (`docflow.py:1028-1039`), rather than selecting the latest complete exchanges. Once the history exceeds the source/history budget, an earlier value can remain while a recent correction is absent: “write the report using the corrected figures we just agreed” then receives the superseded figures. The separately persisted ordinary-Chat `Selection` (`server.py:1910-1927`) does not describe this replacement prompt.
- **Fix:** Select recent complete exchanges within the document's actual remaining budget, using the existing context-selection behavior where suitable. Persist and disclose the selection actually supplied to document generation.
- **If we skip it:** Longer conversations silently make document generation less aware of the user's latest decisions, and the recorded context selection can suggest different history was used.
- **Countercheck / evidence boundary:** This concerns the structured **general-document generation** path (`server.py:2625-2632,2687-2698`), not deterministic previous-answer conversion and not Chat-backed Documents, whose selection is refreshed (`2034-2038`). The history regression inspected (`test_document_generation.py:193-200`) supplies only one earlier answer and cannot reach the cutoff. No long-conversation generation was run.

#### R22 — [P2] Debian recovery writes a state that neither recovery nor rollback accepts

- **What this is:** Root's admission record is the authority for finishing or undoing one exact Debian update, with stored authenticated package copies and an owner binding.
- **Problem:** A recovery attempt whose trigger packages remain unfinished writes `state='blocked'` (`deb_root.py:978-982`); unsuccessful rollback writes the same state (`1021-1027`). The next `recover` and `rollback` calls reject `blocked` **before** checking the repaired system or package evidence (`958-961,1009-1012`), and a fresh admission also refuses it as unfinished (`524,737-743`). Even after the transient trigger fault is fixed or the recorded package is manually reinstalled, all supported root update actions remain closed on that current record.
- **Fix:** Provide a narrowly bound, administrator-authorised retry/reconciliation for this known state. Re-run the existing owner/current-attempt, signature/hash, allowed-version and package-health checks before changing or concluding it; retain the saved copies and fail closed on real evidence damage. The desktop blocked gate must be reconciled deliberately too, never bypassed by deleting journals.
- **If we skip it:** One failed recovery/rollback can permanently disable later in-app updates through the supported interface. The helper can also leave the workspace blocked, requiring intervention beyond fixing the original dpkg problem.
- **Countercheck / evidence boundary:** `UNFINISHED` explicitly includes `blocked`, but neither supported repair action accepts it. The inspected unit/native fixtures cover an unrelated unfinished package that raises `unfinished` **without changing the record to blocked**, and successful trigger processing (`test_deb_root.py:325-344`, `scripts/qualify_deb.py:364-382`); those cases do not exercise this trap. `on_launch` deliberately refuses desktop `blocked` (`update_apply.py:543-547`); maintaining that safety gate is required. No root command, installation, trigger failure or journal mutation outside this review record was performed.

#### R23 — [P2] Saving an answer strips indentation from code and configuration

- **What this is:** “Save/convert the previous answer” promises to carry the completed answer into a file without asking the model to rewrite it. Chat-backed document writing uses the same converter.
- **Problem:** `conversion_blocks` applies `line.strip()` to every line and interprets Markdown heading/quote markers without tracking fenced code (`docflow.py:1163-1179`). For `service:\n  enabled: true`, the saved document contains two root-level lines; Python block indentation is lost as well. Inside a fenced code block, `# comment` is also interpreted as a document heading with its `#` removed. These are content changes for whitespace-sensitive formats, even though the success message says nothing was rewritten.
- **Fix:** Preserve literal line contents within code/preformatted sections and apply document heading conversion only outside them. The DOCX writer already preserves text spaces with `xml:space='preserve'` (`docgen.py:113-127`), so no additional writer dependency is needed.
- **If we skip it:** A user copying a saved example back into code/configuration can get different structure or invalid code despite an apparently unchanged export.
- **Countercheck / evidence boundary:** Removing Markdown heading markers from prose is intentional and is not this finding. The concrete loss is indentation and literal code markers in technical content. The inspected deterministic conversion regression preserves a short prose sentence (`test_document_generation.py:514-526`); it does not establish preservation of fenced code. No converter execution or generated artifact was used as proof.

### Re-review and disposition of this pass

- Re-traced each new finding through its production caller, persisted state and final consumer after identifying it. Checked alternate plain-Chat, general-DOCX and conversion paths to avoid applying a fixed-workflow defect to every document route.
- Rejected generic claims that page citation resolution proves semantic entailment, that every native update is insecure, or that no native qualification exists. Existing one-shot export approvals, moment-of-export digest checking, root-owned authenticated copies/current-attempt fencing and Windows job containment remain present in the inspected source.
- The six new findings are P2. No speculative P0/P1 was added merely to make the review harsher. Together with the unchanged Session 02 dispositions: **22 retained static findings (4 P1, 18 P2), plus withdrawn/unresolved R01.** Stable identifiers are preserved; none is an implementation task.
- Verdict: the reviewed Documents path still has ordinary correctness failures and misleading evidence at source boundaries; fix the PDF approval crash and report-role binding before relying on this workflow. The existing P1 findings remain open in their previously recorded scopes.
- Not checked: execution/reproduction, model accuracy, generated-file rendering, physical-device/package acceptance, remote workers, complete browser/API/pairing/state coverage, contracts, build/release/signing tooling, dependency locks/licenses and deployment policies. The whole-codebase audit is not complete.
- Only the cumulative review record and append-only request/change ledgers changed. Source, protected docs, index, branch and HEAD were preserved. No five-hour duration, complete audit, security certification or release acceptance is claimed.

### Continuation boundary

Continue the existing whole-codebase review through the still-unread areas in Session 01's ledger, especially remaining HTTP/pairing/state paths and release/build/qualification tooling. Reconcile any findings subsequently published on PR #86 before adding duplicate entries. Do not turn a continuation into implementation, test-run or Git/GitHub-write permission.

## Session 04 — 24 October 2026 — Re-review both batches before publishing context

The user asked to re-review the findings again and create a PR containing both batches for an independent agent's review before execution, explicitly requiring it to be non-mergeable. This message authorises the limited GitHub publication operations needed for that context PR; it does not authorise application fixes, tests, merge, release or deployment.

Baseline remains branch `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`. Re-read the decision points listed below and connected consumers to challenge the trigger, consequence and previous counterchecks. **All 22 retained findings remain supported by static inspection at the same priorities.** No new finding is introduced in this re-review. R01 stays withdrawn.

| ID | Disposition | Fresh countercheck |
| --- | --- | --- |
| R01 | Withdrawn / policy question | `db.py:1957-1961,2019-2081` separates pending-decision expiry from consumption of a recorded approval. The product's general expiry paragraph still does not define a post-approval lifetime. No policy change is proposed as an obvious fix. |
| R02 | Retain P2 | `pending_approvals` still limits the oldest stored-pending rows before `public_approval` observes expiry; scope filters do not remove expired rows before the cutoff. |
| R03 | Retain P2 | `_sheet_cells` still maps an existing empty formula element to `None`; `Cell.display` only labels a non-None formula as cached. The workbook-wide disclaimer does not supply the lost per-cell distinction. |
| R04 | Retain P2 | The declaration loop still breaks at 64, and `_extract_xlsx` derives both page count and skipped notices only from returned sheets. |
| R05 | Retain P2 | SQL `LIMIT limit * 4` still precedes per-source grouping and round-robin. The later four-per-source cap cannot recover excluded source rows. |
| R06 | Retain P2 | Confirmed Quit and install still call job-id `request_cancel`; Code's model and local sandbox watch the repository event. The global stopping flag is not the cancellation these paths set while waiting. The consequence remains refusal/delay, not an unsafe swap. |
| R07 | Retain P1 | `_note`, cleanup and finalization still use unguarded journal read/modify/write and one temporary filename. `_guard` only protects active-set operations, and the Code guard remains per repository. No global journal serialization was found in these paths. |
| R08 | Retain P2 | The authentic local report still uses the last child-output test count; the worker still parses final stderr. Neither binds the count to trusted discovery accounting. This is count/evidence integrity, not a claim of host escape or semantic test correctness. |
| R09 | Retain P1, deferred worker | Enqueue still retains dispatch entries independently of expiring terminal-event logs; `active_attempts` neither excludes elapsed deadlines nor deletes payloads. XACK only affects delivery acknowledgement. |
| R10 | Retain P1, deferred worker | Reclaim still passes `recovered=True` into execution that initializes sequence zero. Only an existing terminal event avoids re-execution; it does not protect the partial-output case. Coordinator retry must own any new attempt identity. |
| R11 | Retain P2, deferred worker | Capacity 429 still precedes `enqueue` receipt replay. The coordinator still interprets authenticated 4xx as definite non-acceptance. Authentication/body/scope binding must remain ahead of any receipt lookup. |
| R12 | Retain P1, operator tooling | The live record's file name still reaches `folder / name` without basename/containment validation; `open(..., 'wb')` occurs before verification. Expectation failures still record a failure and continue. No overwrite payload was executed. |
| R13 | Retain P2 | Matching version plus no available lanes still executes no artifact checks but can pass the final no-stray-link check. An empty workload is not excluded. |
| R14 | Retain P2, conditional local exposure | `Keychain.store` still passes reversible UTF-8 hex as `security ... -X` argv. The report retains the observer prerequisite and makes no fresh OS/process-observation claim. |
| R15 | Retain P2 | `turn` still says “Read” using attachment/capability records. These records prove that a file was sent, not that extraction succeeded; a backend refusal can coexist with the incorrect label. |
| R16 | Retain P2, exact CI gap | Re-searched workflow/script test invocations and the fixture imports from `test_update_apply`. The four named substantive suites remain omitted from automated selection. Native/package journeys and other desktop suites are present and are not described as absent. |
| R17 | Retain P2 | Candidate context/output equality remains possible; `v1.py:107-110` rejects output above, not equal to, context. Router/readiness does not establish positive input headroom. A pinned selection can therefore be “ready” but refuse every nonempty prompt. |
| R18 | Retain P2 | Extraction failures still `continue`, after which the first successful source receives the primary-report role. Requiring any usable source does not require the original report to have survived. A damaged supported-extension file is accepted by intake and reaches this path. |
| R19 | Retain P2 | `_approval_prompt` still drops `trimmed` and records open items from retained pages only. Saved source counts/uncertainties describe extraction, not the actual prompt scope. A fragment marker sent to the model does not ensure a reader-visible omission notice. |
| R20 | Retain P2, PDF-capable host | PDF validation still has no `paragraphs` key; the fixed approval summary indexes it after registration. General/conversion formatting already uses a page-aware helper, but the fixed approval formatter does not. The outer exception path records failure without removing the saved artifact. |
| R21 | Retain P2, structured general documents | The document builder still takes a character prefix of oldest-first history, while the ordinary Chat selection is persisted separately. Chat-backed Documents and previous-answer conversion are distinct routes and are not claimed affected by this cutoff. |
| R22 | Retain P2, Debian recovery | `blocked` is still produced by failed recovery/rollback and counted unfinished, but absent from both repair entry-point allowlists. Repairing the original package fault does not change that authority state. A fix must preserve owner/current-attempt/trust/version gates, not erase journals. |
| R23 | Retain P2 | The converter still strips each line and has no fenced-code state before interpreting headings/quotes. The DOCX writer's `xml:space` support cannot restore spaces already removed. Prose-only conversion coverage does not validate literal code preservation. |

### Review-only PR publication design

- Publish **only this review file**, containing both batches, corrected history, coverage and this re-review. The local append-only ledgers are preserved locally; unrelated files and protected documentation are excluded from the PR.
- Use isolated branches `codex/review-findings-base-2026-10-24` and `codex/review-findings-2026-10-24`, each derived from the audited commit. Neither branch is `dev` or `main`, and no implementation branch is moved.
- The base adds a short review-only placeholder at this file's path; the head independently adds the full report at that same previously absent path. This intentionally produces an add/add conflict **only in the review document**, with no manufactured application defect. Create the PR as a draft as a second block.
- Verify GitHub's actual `draft`, `mergeable` and `mergeable_state` fields after creation and confirm that the file list contains only `reviews/codebase-audit.md`. Do not claim non-mergeability solely from a title or label. No repository-wide rule, label policy or setting is changed.
- The conflict is an intentional merge guard. This is context for an independent review, not a patch to integrate; leave it unresolved. The other review PR is referenced only, not modified or messaged.

### Boundaries

The re-review used static source and Git/GitHub reads. No test, payload, application, model, installer, package journey or device was executed. GitHub writes for the report-only context PR are the explicit exception introduced in this user message. No implementation approval or completed full-repository audit is claimed.

### Publication receipt

- Created and attached [PR #88 — Review only: both audit batches for independent approval — DO NOT MERGE](https://github.com/prachi-satbhai0741/Refinix/pull/88).
- GitHub returned **`draft: true`, `mergeable: false`, `mergeable_state: dirty`, `auto_merge: null`** after creation. This is an observed merge conflict, not a title/label convention.
- Head `28d756301c9b62ee5366b09c51c0512ac62bae0b`; isolated base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`. Both have the audited source as parent; neither production branch was updated.
- Verified the PR file list and audited-source-to-head comparison: **one added file, `reviews/codebase-audit.md`**. Application source, product authorities and dependency/configuration files match the audited source.
- The immutable report published in the PR ends at the Session 04 boundaries paragraph. This local receipt is appended after publication; the PR description carries the merge-verification receipt. Local request/change ledger appends were not included in the remote context commit.
- The connector rejected Git-tree creation with an integration permission error. Publication used the existing authenticated GitHub CLI with the user's current explicit PR permission; no credentials were read or printed. No repository-wide rules/settings were changed, and no message or review request was sent to another agent.

## Session 05 — 24 October 2026 — Continue review and publish findings in PR #88

The user asked to proceed with the review and write findings in the PR itself. This authorises updating the existing review-only PR and its report, not application changes, tests, merge or deployment. Baseline remains local branch `aditya`, source commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`, source tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`.

What this repository does: Refinix is an offline-first desktop AI workbench with local Chat, Code, Documents and a user-initiated signed update path. Retained distributed-worker code serves bounded jobs for separately owned workspaces. This pass assumes one desktop user with concurrent operations; the explicitly separate worker API, host CLI and executor processes matter even at one API replica.

### Coverage added or deepened

This table supplements, rather than replaces, the earlier partial coverage ledger. References are repository-relative; reading a test is not running it. Search results and truncated output are not counted as full-file reads.

| Area | Source inspected | Boundary / remaining work |
| --- | --- | --- |
| HTTP and browser event recovery | `server.py:4130-4199,4298-4773`; `app.js:151-160,366-386,5720-5731,6010-6075`; `server.py:157-184` | Checked body limits, Host/Origin checks, containment, SSE shutdown, sequence repair and polling. Much of the UI, rendering/accessibility and other HTTP consumers remain partial. No browser/server was started. |
| Pairing and revocation | Coordinator `pairing.py` and worker `pairing.py` / `pairing_cli.py` in full; coordinator `server.py:2997-3352,3390-3548`; worker authentication/pairing routes and `831-910`; focused `credentials.py` store/deletion paths; `db.py:2892-3100` | Traced canonical state, OS-store removal, shared-file updates, existing streams and executor cancellation. Earlier worker reads remain subject to their recorded limits; this is not a full deployment or TLS/device qualification. |
| Deferred execution plumbing | Worker `dispatch.py:270-407,450-519`; `executor.py:215-282,440-end`; Redis adapter `1-238`; executor deployment in full, selected worker/network/validation policy | Reviewed API/executor revocation signal and its failure handling. Remaining Redis helpers, pod construction, validation/RBAC/network policy and image provenance still need completion. The validation manifest's truncated middle was not treated as fully read. |
| Release assembly and qualification | `scripts/release_assemble.py` and `qualification_record.py` in full; `qualify_macos.py`, `qualify_windows.py`, `qualify_package_launch.py` in full; `qualify_update_journey.py:173-212,242-323,328-454`; `.github/workflows/release.yml` in full | Byte binding, two-host Mac checks, native launch/cleanup, assembly admission and selected update journeys were reviewed statically. No native command, installer, package or journey was executed. Build driver and the remaining qualification scripts remain incomplete. |
| Signed-feed publication | `scripts/update_repository.py:120-219,316-364,413-1183`; connected client `updates.py:465-510,848-960,1372-1402` | Stage, advance, refresh, withdrawal, root rotation, exact-feed verification and bundle assembly were inspected. Other key-management/init/internal-channel ranges and the CLI tail remain partial/unread. No key or live feed was accessed. |
| Counterexample/test source | Pairing tests in `worker/test_executor.py:1205-1303`, worker credential tests `test_worker_app.py:357-387`, coordinator revocation tests `test_dispatch.py:749-800`, release-record tests `scripts/test_release_assemble.py:179-213`, native-qualifier test `scripts/test_verify_public.py:162-193`, withdrawal fixture/test `coordinator/test_updates_beta.py:84-125,438-461`; focused workflow/test searches | Existing coverage informs the gaps below. No test command, reproduction, adversarial payload or model was run. |

GitHub reconciliation: PR #86 still returned no published comments/reviews when checked again during this pass. This proves only that no findings were published on the inspected timeline; it does not establish whether another agent is running or has unpublished work. PR #88 was still a draft with `mergeable=false` and `mergeable_state=dirty` before updating it. Its isolated base and deliberate review-document conflict must remain unchanged.

### R24 — P2 — Separate pairing processes can restore spent codes and lose relationships

- Exposure: **deferred worker pairing**, not packaged Beta. One API replica is sufficient because the host CLI is a separate process.
- Source: `backend/worker/pairing.py:105-108,125-145,149-165,181-224,246-259`; `backend/worker/pairing_cli.py:71-95`; API singleton and redemption in `backend/worker/app.py:120-122,376-378`. Single-use authority is explicit in `docs/security.md:145-151,195-197`.
- Trigger: an existing code X is on disk. A host `code` command loads that state, then the running API redeems X and saves relationship B. Before the CLI exits, it adds its new code Y and saves its earlier snapshot. Equivalently, two mutating processes can both load before either saves.
- Evidence: `RLock` only serializes threads in one store instance. Atomic replace prevents a torn file, but it does not serialize separate read/modify/write transactions. `issue_code` and `revoke` never reload their cached state; `redeem` reloads but holds no process lock through saving. In the ordering above the CLI overwrites the API's completed save, restoring X and removing B from durable state. A subsequent redemption explicitly reloads that resurrected code and can spend it again before its original TTL expires.
- Consequence: a supposedly single-use code becomes usable again, and a successfully paired relationship can disappear after a reload/restart. The same stale-snapshot mechanism can overwrite a revocation. Reusing a code still requires possession of that high-entropy code; this is not a claim that an unauthenticated stranger can guess it.
- Countercheck: the default deployment has one API replica and redemption does not yield during its synchronous store operation, so two HTTP requests on that default loop are not the asserted race. The source explicitly supports a concurrent host CLI. Private temporary filenames, fsync and mode `0600` protect different properties and do not prevent lost updates. The documented restart requirement for host-local revocation is not itself reported as a defect.
- Minimal correction recommendation: give all mutations one process owner, or lock across processes around reload, validation, mutation and save for every mutating operation. Preserve single-use behavior, expiry and hashed-only storage.
- Test gap: `test_executor.py:1291-1297` covers a sequential CLI issue followed by API redemption. The inspected cases do not interleave two stores' mutations or assert that a consumed code cannot be restored by a concurrent writer. No such interleaving was executed here.

### R25 — P2 — Worker revocation acknowledges success after losing its only executor fence

- Exposure: **deferred worker/executor revocation**. Separate API and executor processes have separate Redis connections.
- Source: `backend/worker/app.py:390-412`; `backend/worker/dispatch.py:303-319,493-498`; `backend/worker/executor.py:229-272`; `backend/worker/redis_client.py:183-200`; `deploy/k3s/40-executor.yaml:90-108`. Required in-flight fencing: `docs/security.md:184-189`.
- Trigger: a relationship has work already queued/running. Its authenticated DELETE succeeds in deleting the worker hash, but the API's Redis SET fails before the revocation key is stored (for example, an API-connection fault while the executor retains its healthy Redis connection).
- Evidence: `DispatchQueue.revoke_relationship` catches both Redis exception types and discards them; the route still returns HTTP 204. The executor checks the Redis relationship cancellation key, not the API's pairing file, and no retry/outbox is retained. The per-attempt lease epoch only protects ownership of that lease; it is not rechecked against the pairing file's bumped epoch.
- Consequence: new authenticated requests are refused, but previously admitted work can continue until its ordinary limit or completion despite the successful revocation acknowledgement. Retrying the same authenticated DELETE is also obstructed by the already-deleted credential. This is distinct from whether the coordinator accepts the eventual output (R26).
- Countercheck: if Redis is unavailable to the executor too, its poll stops work on a Redis exception. The finding requires a missing revocation write while executor Redis access remains or becomes healthy, not a claim that all Redis outages leave work running. The deployed executor deliberately has no pairing-credential mount; giving it secret hashes is not the recommended repair.
- Minimal correction recommendation: make revocation a durable, retryable fencing operation before reporting completion. Retain enough non-secret revocation intent to retry after the hash is removed, and preserve a visible failed/pending outcome if the executor fence is not committed.
- Test gap: the inspected tests cover successful cancellation/revocation and invalid credentials; they do not fail the API's revocation SET while keeping the executor's connection healthy. Static path confirmed; fault behavior not executed.

### R26 — P2 — Locally revoked worker streams can keep writing canonical attempt output

- Exposure: **deferred coordinator remote Chat**; ordinary packaged Beta disables mesh.
- Source: `backend/coordinator/server.py:3320-3349,3459-3480,3500-3515`; `backend/coordinator/dispatch.py:531-559`; `backend/coordinator/db.py:2957-2987,3066-3100`; worker stream lifetime in `backend/worker/app.py:856-906`.
- Trigger: a remote attempt is streaming. The user revokes its pairing locally, but the separate remote DELETE fails before reaching the worker while the existing stream remains usable. The coordinator intentionally still revokes the relationship and marks its attempt/job interrupted.
- Evidence: that local fence changes database state but does not signal the consuming thread. Its cancellation callback only checks the job's separate `_cancelled` set and application shutdown. `keep` unconditionally appends every subsequent delta and emits a new canonical event; `db.append_output` and `append_event` have no relationship/state fence. The client already owns its credential copy, so deleting it from the OS store does not close an existing stream. The worker authenticates an event stream at entry rather than consulting the coordinator's local relationship state.
- Consequence: output from an authority the user has just revoked can continue mutating the canonical interrupted attempt and reaching the UI until the stream ends or its other bounds expire. A completion/revocation interleaving can also pass the validating transition before revocation, then insert an assistant message before the later completion transition refuses.
- Countercheck: lifecycle validation does reject `interrupted -> validating/completed`; this is **not** a claim that ordinary late completion always resurrects the attempt as completed. Existing output already accepted before revocation should remain historical. The defect is accepting new output/final writes after the fence. A successful remote fence often narrows the window; local authority must also hold when the notification fails.
- Minimal correction recommendation: signal active consumers when revocation is recorded, and enforce the relationship/attempt fence inside the serialized output and final-message commit boundary. Stop accepting new deltas after the fence without rewriting the preserved interrupted history.
- Test gap: `test_dispatch.py:764-777` asserts the database state immediately after fencing, without calling the live consumer again or interleaving final-message insertion. No live stream or race was run in this review.

### R27 — P2 — Mac qualification merges checks without binding them to the same packages

- Exposure: **release-qualification tooling**, especially manual reruns or mixed artifacts. This is an evidence-binding bug, not a claim of a network attacker controlling trusted release operators.
- Source: `scripts/qualify_macos.py:124-168,189-217`; `scripts/qualification_record.py:90-122,143-168`; consumer `scripts/release_assemble.py:302-322`; normal workflow `.github/workflows/release.yml:288-297`.
- Trigger: run first-stage qualification on package set A. Before the floor run, replace the ZIP with a separately rebuilt ZIP B bearing the same public version, or accidentally select another set, then run `--floor --merge <A's partial report>`.
- Evidence: `main` copies only the earlier report's checks into the new report. It never compares the earlier `packages`, lane, source or identities with the current files. The floor branch launches the DMG app and returns before the ZIP seal, DMG/ZIP equality, binary-floor and first-stage ZIP launch checks. The final `package_entry` calls then hash the **current** files, binding A's carried checks to B's bytes in a new passing record.
- Consequence: release assembly and feed staging can receive an exact-current-hash record that claims first-stage checks which were actually performed on another package set. In particular, a current ZIP need not have passed the carried equality/launch/minimum-OS checks. Assembly independently rechecks Mac seals, so this finding does not claim that it accepts an invalid signature solely because of the merged report.
- Countercheck: the committed workflow downloads the same named artifact for both hosts; that normal path reduces the chance of mismatched inputs. `qualification_record.check` correctly rejects an unchanged old report beside new bytes. It cannot recover the lost provenance once the merger itself has rehashed new files and copied old check booleans. Version equality alone is insufficient for a release-bytes record.
- Minimal correction recommendation: reject merging unless the prior record names exactly the same packages, sizes, hashes and embedded identities, with the expected lane/source. Preserve each host's observations only after that match; otherwise rerun the missing checks on the new bytes.
- Test gap: the inspected record tests reject old reports and missing checks; the native qualifier test replaces qualification with simulated checks. No inspected test merges a valid partial record with different current bytes. No native qualifier was run here.

### R28 — P2 — Withdrawing a release keeps the withdrawn build's compatibility requirements

- Exposure: **signed Beta/preview feed publication and installed update admission** after a withdrawal. The publisher is trusted; the problem is incorrectly constructed signed metadata.
- Source: `scripts/update_repository.py:654-661,869-910`; validation `675-702`; client `backend/coordinator/updates.py:899-906,928-953`; withdrawal test `backend/coordinator/test_updates_beta.py:454-461`.
- Trigger: a Mac on 14.x runs beta.1; beta.2 supports macOS 14.0; beta.3 raises the minimum to 15.0. Withdraw beta.3 by pointing `latest.json` back to beta.2. Keep schema/signing otherwise equal so the OS gate is the decisive failure.
- Evidence: `withdraw` loads the **current** pointer and changes its version, maturity, public build, build set, payload names and notes. It leaves `min_os`, `schema_version`, `qualified_migrations`, engine release and prerequisites from beta.3. `_check_staged` validates payload version/format, but does not detect this mismatch. The client compares the carried `min_os` before offering beta.2, so it reports that beta.2 needs 15.0 even though its original offer supported 14.0.
- Consequence: an intended recovery of the last good update can remain unavailable to eligible older installations. Differing schemas/migrations can similarly produce a false incompatibility decision; displayed prerequisites/engine information can name the wrong release. This is not an instruction to downgrade installations already running beta.3.
- Countercheck: a client already at beta.2 correctly sees the restored pointer as not newer, and an existing beta.3 installation is not automatically downgraded. The present withdrawal test covers that not-newer case with identical compatibility fixtures; it does not cover an earlier client still eligible for beta.2.
- Minimal correction recommendation: restore the original compatibility metadata of the selected historical release along with its payloads, using its authenticated historical offer. If that evidence cannot be recovered, refuse withdrawal visibly rather than inherit the withdrawn release's requirements. Preserve signed-package immutability and anti-rollback behavior.
- Test gap: add a three-release withdrawal case with different OS minimums/schema metadata and an earlier eligible client when offline tests are authorised. This review did not execute it or alter a feed.

### Rejected candidates and evidence limits

- **Dropped SSE events permanently strand Chat:** rejected. The browser repairs sequence gaps and polls the canonical job events every two seconds while work is active (`app.js:366-374,6055-6060`). Queue-full drops alone do not support the proposed permanent-stall finding.
- **SSE creates an unconditional update-drain deadlock:** rejected. Shutdown signals `stopping` before the HTTP shutdown/drain, and the SSE loop observes it. This is separate from retained R06's Code cancellation mismatch.
- **Generic local HTTP CSRF/path traversal:** not established by the inspected paths. Strict Host/Origin/fetch-site checks, bounded typed bodies and resolved static-file containment are present. This is not an exhaustive web-security clearance.
- **Missing lanes make release assembly automatically unsafe:** not promoted. The assembler deliberately records unavailable lanes; strict Beta feed staging has its own all-lane gate. Product availability, publication and device acceptance must remain distinct.
- **Credential deletion can abort the local revocation before its database fence:** rejected for the inspected supported backends. The shared delete wrapper converts missing/failed store deletion to `False`; deleting the credential copy also does not cancel a stream, which is why R26 remains valid.
- No speculative performance/style cleanup or new P1 was added. R24–R28 are five distinct P2 failures at persistence, executor-fence, canonical-consumption, qualification-merge and signed-offer boundaries. Existing findings retain their Session 04 dispositions: **27 retained total (4 P1, 23 P2), plus withdrawn/unresolved R01**.

### Session outcome and continuation

Verdict: retained worker code does not yet enforce revocation consistently across its process and persistence boundaries. Release tooling also needs its carried qualification and withdrawal metadata bound to the actual release. These are review findings for independent accept/reject/needs-evidence decisions, not an execution pass.

Continue the existing audit through the still-unread build driver, remaining qualification/key-management helpers, contracts/profile/hardware/catalog/provenance code, deployment policy and remaining browser/storage paths. Reconcile any later PR #86 findings before duplicating them. No task tree, new chat or delegation is created.

Not checked: test/reproduction execution, faults or races in a running process, model accuracy, physical devices, real OS credential observation, native installation/update journeys, live feed assets and complete repository coverage. Only review records and append-only ledgers are changed locally; the remote update is confined to this report and PR #88's description/conversation. Application source and protected documentation stay unchanged. The PR remains a draft with its intentional review-document conflict; no implementation, merge or five-hour/full-audit completion is claimed.

### Session 05 publication receipt — completed on resumption, 26 October 2026

- Session 05 was published on 24 October as head `1a844526ef5cf736fd78c20b47f542440b09af88`, report blob `01b67c69f283a12f51337898c5199f29cdfaf95b`.
- All five findings were also posted directly in [PR #88's conversation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6385618078). The comment was retrieved on resumption and contains R24–R28.
- On 26 October, updated the PR title to **Review only: cumulative whole-codebase findings — DO NOT MERGE** and corrected its description to the Session 05 count, current report link and conversation link.
- Fresh GitHub reads returned `draft=true`, `mergeable=false`, `mergeable_state=dirty`, `auto_merge=null`; base remains `739c9c0f247a5cced5fe76fe50f832bbb551efb7`. Both the PR file list and audited-source-to-head comparison contain only `reviews/codebase-audit.md`. Local source HEAD/branch/index were preserved.

## Session 06 — 26 October 2026 — Build driver and package boundary

Resumed the authorised review and PR publication. The source is still `e6b9858d880c8200cce6e8a4ca2784190c662f44` on local `aditya`; no source drift is asserted. Preserved the review-only scope under the replacement agent instructions: no implementation, tests, live runtimes, installers, new tasks/chats or delegation.

Coverage: read `desktop/build.py` and `desktop/packaging_plan.py` completely; read `desktop/refinix.spec` completely; selected `setup_py2app.py:42-85,105-150`; build/reuse/public-checkout tests `desktop/test_build.py:150-234,453-495,577-602,620-650`; focused `docs/releases.md:250-285` and package workflow `174-203`. This traces source enumeration and staging, hashes, build numbering/reuse, OS-native package creation, engine placement, signing and final embedded-identity extraction. OS tools, dependency artifacts, engine downloads and finished packages were not run or inspected as runtime evidence. No private/untracked payload was created for a demonstration.

PR reconciliation: #86 still returned no published comments/reviews on resumption. #88 contained the agent's Session 05 publication and no independent verdict. Absence of published findings does not establish the other agent's execution status.

### R29 — P2 — A public build can package untracked frontend files outside its designated commit

- Exposure: **public build tooling on a reused/local checkout**. Fresh hosted checkouts reduce the chance of leftover files; this is not a claim that the current published packages contain private data.
- Source: `desktop/build.py:771-781,1431-1436,1494-1503`; `desktop/packaging_plan.py:230-247,396-406,430-440`; PyInstaller inclusion in `desktop/refinix.spec:23-25`; shared macOS frontend provider in `desktop/setup_py2app.py:52-53`. The designated-commit contract is also stated in `docs/releases.md:285`.
- Trigger: a checkout is at the designated commit and all tracked files are clean, but `frontend/app/local-debug.json` exists as a non-hidden untracked local file. Run a public build without `--scratch` on an otherwise qualified build host.
- Evidence: `check_release_checkout` asks Git to exclude untracked files. `frontend_data_files` recursively includes every non-hidden regular frontend file except two development names and `.cjs` suffixes, without checking commit membership. The same list supplies package data. `publishable` is then set true and the identity names the designated commit despite the extra packaged file not being in it.
- Consequence: local-only frontend material can enter a publishable package, and a later consumer cannot reproduce that package's application source from the recorded commit alone. If such a local file contains private debug information, packaging can disclose it. This is a conditional consequence, not an observation of a real secret or published leak.
- Countercheck: the extra file does affect the snapshot digests. That records the actual local content but never compares it with the designated commit, so it does not enforce the claimed clean-source boundary. Cross-lane digest agreement may catch contamination present on only one lane, and a fresh CI checkout generally excludes it; neither makes the builder's public admission correct for supported local invocations. Tracked dirty-file rejection and `--scratch` marking still work.
- Minimal correction recommendation: require every selected shipping/build source input to belong to and match the designated commit, or build public packages from a clean materialisation of that commit. Keep generated output/cache files outside that comparison; merely rejecting all unrelated untracked outputs is unnecessary.
- Test gap: `test_build.py:623-633` mocks clean/dirty tracked status. The inspected packaging/release tests do not connect an untracked shippable frontend file to the public-build guard. No untracked payload or package build was executed here.

### R30 — P2 — Normal retained-build reuse is rejected before the reuse check

- Exposure: **retained-artifact build tooling**, with prior build records supplied through `--records`. This does not break a first build on a fresh CI runner.
- Source: `desktop/build.py:180-223,540-574,1441-1467,1510-1522`; retained-byte reuse contract in `docs/releases.md:262-265`.
- Trigger: retain an internal.1 build's complete output and successful build record, place that record in the `--records` list, and rerun the identical internal.1 invocation with `--store` pointing at the unchanged artifacts. The record has the matching lane/input digest, all artifact names/hashes and `bundle_build=1` as emitted by `main`.
- Evidence: `main` calls `bundle_build` before computing the input identity or invoking `find_reuse`. `recorded_numbers` sees the prior build's 1; `bundle_build` immediately rejects the requested 1 as not above 1. The verified-byte reuse return is therefore unreachable for that ordinary repeat. `--plan` also comes after the refusal. A same-number repeat of a recorded public build has the same ordering problem.
- Consequence: an unchanged, complete retained build cannot be reused through the real CLI under its original label/number, despite being accepted by the isolated `find_reuse` helper. The operator is forced into a new label/build or a manual workaround, defeating the reuse contract and wasting a native build/qualification cycle.
- Countercheck: refusing lower/reused numbers is correct when producing **new** bytes; it should not reject returning already recorded, hash-verified bytes. The helper still rejects missing, changed, partial and unsafe artifact records. Its tests omit the real main path and their synthetic matching record lacks the emitted build number/version that triggers the earlier guard. No recommendation is made to relax publication immutability or relabel old bytes.
- Minimal correction recommendation: validate the requested label/number's shape, perform matching-input and retained-byte reuse, then apply strict increasing-number checks only if a new build will actually be created. Preserve every hash/completeness check and the monotonic rule for fresh artifacts.
- Test gap: `test_build.py:161-232` exercises `find_reuse` directly; `455-491` tests numbering separately. Their interaction through `main` is the missing case. No build, plan invocation or test was run in this review.

### Counterchecks and remaining scope

- Public packaging's engine/archive hashes, embedded-identity extraction, platform signing checks and private-build marking remain present in source. R29 does not claim those checks are absent or that an arbitrary remote actor can write the release host's files.
- Unchecked metadata is not automatically a security exploit: the builder's explicit `--macos-minimum` is absent from the reuse-input components, but that candidate is left unpromoted here while the earlier reuse failure and intended label/number semantics are distinguished. It is not included in the finding count.
- Device acceptance records are tied to lane/shared source and required observed checks; a local record is not itself physical-device evidence from this audit. No acceptance forgery payload was created.
- The existing four P1 findings remain in their previously qualified product scopes. Session 06 adds two P2 findings, for **29 retained static findings (4 P1, 25 P2)**; R01 remains withdrawn/unresolved. These are findings for independent review, not repair tasks or approval to execute.

Verdict: complete the public package-input boundary and the CLI's reuse ordering before treating the build driver as enforcing its stated source/reuse contract. The whole-codebase audit remains open. Next coverage should continue through the remaining native qualification/key-management helpers, dependency provenance, contract/profile/model selection, deployment policy and browser/storage paths recorded earlier.

Not checked: application/test execution, actual build/reuse, native tools, models, downloads, physical-device acceptance, live feeds and complete repository coverage. Only the cumulative review file, local request/change ledgers and PR #88's report/summary/conversation are in scope. No application fix, protected-document change, production branch update, merge, new task/chat or delegation is performed.

## Session 07 — 27 October 2026 — Conversation state and model lifecycle continuation

The user asked to continue the review deeply without compromising it. Recovered the existing whole-codebase review scope from the earlier chat and this cumulative record: review full source, preserve stable finding IDs, record each session, do not implement or create review tasks. Local branch `aditya` and source commit `e6b9858d880c8200cce6e8a4ca2784190c662f44` remain unchanged. Existing dirty review records were preserved.

Scope remains one desktop user with concurrent requests, file intake and model setup. The five new findings below concern standalone paths, rather than deferred workers. They are static control-flow conclusions, not executed reproductions. The earlier 29 findings are carried forward at their existing dispositions, not represented as freshly revalidated.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Native qualification and interpreter provenance | Complete `scripts/qualify_deb.py`, `scripts/qualify_sandbox.py`, `scripts/qualify_execution.py`, `desktop/python_runtime.py` and `desktop/engine/fetch.py`; complete `backend/contracts/qualification.py` | Inspected stand-in versus real-package evidence, disposable-host guards, interpreter hash/signature checks, archive admission and workflow evidence binding. No script, native tool, package, generated-code fixture or runtime was executed. Dependency locks, licences and upstream provenance remain a separate incomplete audit. |
| Feed key management and internal channel | `scripts/update_repository.py:1-127,220-315,368-580,914-963,1190-1335`; release and security supply-chain authorities | Complements Session 05's ranges with internal publish/bundle, encrypted keys, initialization, root rotation and CLI routing. No key, passphrase, live feed or remote package was accessed. Source inspection does not qualify operational key custody or rotation. |
| Local model policy and managed execution | Complete `admission.py`, `router.py`, `readiness.py`, `capacity.py`, `local_engine.py` and `hub.py`; `profiles.py:208-370,397-526`; `models.py:76-190,632-690`; focused coordinator observation, settings, profile, self-test and inventory paths | Traced local candidates versus measured profiles, routing, reservations, current-file checks, queueing and model discovery. Remaining runtime transport, model metadata, device observation and portions of the profile registry are not newly claimed complete. |
| Model setup from Browse to durable files | Complete `provisioning.py`; `server.py:383-466,976-1151,3910-4062,4565-4606`; `app.js:3463-3582,3916-4175,4595-4721` | Traced identity allocation, plan persistence, download/import, cancellation, status inventory and both progress renderers. No Hub search, model download/import/removal or inference was performed. |
| Chat and attachment state | `app.js:145-183,366-443,608-645,717-758,1190-1399,1490-1680,1794-2004,5640-5720,5925-6035`; `server.py:1470-1615,4470-4556`; `db.py:950-1055,1240-1358` | Followed drafts, navigation, failed reads, pending-file intake, submission and server binding. Additional Code proposal/action reads at `app.js:2810-2915` do not constitute complete Code UI coverage. CSS, broader accessibility, native picker behavior and complete browser review remain open. |
| Counterexample/test source | Complete `frontend/app/test-conversations.cjs`; `test-rendering.cjs:1-265`; focused `test-composer.cjs` searches; `test-models-card.cjs:450-496`; `test-control-centre.cjs:555-602`; `test_model_runtime.py:1500-1631,1740-1840`; `test_provisioning.py:196-260,286-330` | Inspected current fixtures and assertions for counterexamples. No test, application import, browser session or synthetic reproduction was run. Searches and outlines are not counted as full-file review. |

### R31 — P2 — A failed conversation switch leaves the old transcript under the new send target

- Exposure: **ordinary standalone Chat**, after a transient message-read failure; no worker or model defect is required.
- Source: `frontend/app/app.js:1794-1827,1830-1836,1889-1916,6003-6027`; existing rendering regressions in `frontend/app/test-rendering.cjs:212-265`.
- Trigger: conversation A is displayed and has finished responding. Select existing conversation B. Its `/v1/messages` read fails while the separate B draft load succeeds. Type a follow-up to the transcript still on screen and send it after the transient failure clears.
- Evidence: `openChat` immediately sets `chatId = B`, publishes B's attachment slot and starts restoring B's draft. The old transcript, `activeJob` and stream state are retained until the messages fetch and detached rendering succeed. On fetch/render failure it only shows a notice and returns; it neither restores A's identity nor disables the composer for B. `send` takes its target directly from the already-changed `chatId`, so that follow-up is persisted into B despite A's transcript remaining visible. A later successful refresh does not undo the misplaced user message.
- Consequence: the visual conversation and the canonical destination disagree. A user can place a response in the wrong saved conversation and receive an answer using a different history from the one shown.
- Countercheck: request generations correctly reject late successful A/B reads, and preserving the old pane for a failed refresh of **the same** conversation is useful. Neither protects the different-conversation failure above. A warning is displayed, but it does not establish a coherent displayed/send identity. This is not a claim that source messages are copied between chats or that another workspace is accessed.
- Minimal correction recommendation: commit the selected conversation identity, transcript and composer context together after a successful load, or explicitly fence sending while a different conversation is unresolved and preserve a clear loaded-versus-requested identity. Retain the same-chat refresh protection and generation guards.
- Test gap: the inspected tests cover failed same-chat refresh and successful out-of-order cross-chat loads. They do not fail B's messages read after A is already displayed and check that a subsequent send cannot target B behind A's transcript.

### R32 — P2 — A failed attachment-list read silently hides files that the next request will consume

- Exposure: **standalone Chat/Documents attachment selection**, including a delayed failure from a previously selected conversation.
- Source: `frontend/app/app.js:1190-1200,1304-1311,1798-1805,1906-1916`; `backend/coordinator/db.py:1299-1308,1345-1354`; `backend/coordinator/server.py:1582-1585`.
- Trigger: start an attachment-list read for A, switch to B and successfully load B's pending file F, then let the older A read reject. Send a request in B. A current-slot attachment-list failure on reopening a conversation with pending files can produce the same hidden-selection outcome.
- Evidence: the success branch checks `currentSlot() === slot`, but the catch branch unconditionally assigns the global `staged = []` and redraws. It neither deletes the pending rows nor reports the failed read. Submission does not send the visible `staged` IDs; `bind_attachments` consumes every server-side `received` row for the selected slot. F therefore disappears from the composer but is still bound to B's next request and can be read by its workflow.
- Consequence: the user is shown an empty selection while a real attachment remains selected for the next model/document request. This is an input-scope mismatch inside the local workspace, not an Internet leak.
- Countercheck: successful stale reads are rejected correctly, and pending attachments legitimately persist on the coordinator across navigation/restarts. The defect is converting a failed observation into an authoritative empty selection and leaving submission enabled. The server's per-message binding prevents later reuse by the wrong job after binding; it cannot infer what the composer displayed.
- Minimal correction recommendation: apply the slot/generation fence to failed reads too. Keep the current slot's known selection, or show an unresolved selection and prevent sending until it is reconciled; do not represent a failed read as an empty selection. Preserve coordinator-owned pending rows and request-specific binding.
- Test gap: the inspected frontend tests do not exercise a late rejected `loadStaged` call after a newer slot's successful load. The rendering tests explicitly stub `loadStaged`, so their cross-chat assertions do not cover it.

### R33 — P2 — Send acceptance clears attachments staged for a later request

- Exposure: **standalone Chat/Documents**, when attachment intake overlaps a submission in an existing conversation.
- Source: `frontend/app/app.js:727-733,1347-1367,1889-1917,1924-1959,5655-5684`; `backend/coordinator/server.py:1504-1507,1582-1589,4511-4517`; `backend/coordinator/db.py:1345-1354`.
- Trigger: in existing conversation A, submit request S. While its POST response is still pending, a selected/dropped file F finishes intake **after** the server has bound S's pending files but **before** the browser handles S's acceptance. This can be an upload already in flight or a file selected for the next request. Stay in A.
- Evidence: file intake is asynchronous and the file-input/drop handlers remain enabled while `sending`. The upload appends F to the shared `staged` array when its response arrives. On S's acceptance, `send` reads the array's current length and replaces the entire array with `[]`, without an attachment snapshot, revision or acknowledged-ID set. Reopening the same A does not call `loadStaged`, because `switched` is false. F remains `received` on the server, invisible locally, and the next submission consumes it. The notice can also count F as having gone with S although it did not.
- Consequence: a file can be missing from the intended request, lose its visible pending-selection row and later enter a different request without a fresh selection. Unlike R32, this path requires no failed read or navigation.
- Countercheck: submission and binding run under the database serialization lock, so an upload cannot insert halfway through that locked submit operation. The relevant interval is after that lock is released and before the browser handles the response; the separate upload/request handlers and client callbacks still permit it. Draft, skill and reused-source revisions are protected independently, but fresh attachments have no equivalent guard. No timing reproduction was run.
- Minimal correction recommendation: coordinate intake and submission for each slot; capture the exact intended attachment selection, bind that set atomically, and clear only the IDs acknowledged as consumed. Retain later uploads for the next request. A simpler temporary UI fence must cover pending uploads and both native/browser intake, and reconcile the server selection before enabling Send.
- Test gap: inspected asynchronous submission tests protect newer text and skill choices, but do not finish an attachment upload across the server-bind/client-acceptance boundary or verify the next request's exact file set.

### R34 — P2 — Browse downloads have no visible progress, cancellation or failure row before installation

- Exposure: **Settings -> Models -> Browse Hugging Face**, for a new resolved model outside the curated catalogue.
- Source: `backend/coordinator/server.py:986-1024,1100-1149,3994-3997,4037-4053,4582-4596`; `backend/coordinator/provisioning.py:161-175,184-186,484-499`; `frontend/app/app.js:3463-3486,3559-3568,3916-3948,4141-4151,4595-4625`.
- Trigger: choose a new large GGUF through Browse and confirm its download. Let it run, queue behind another model, fail or be interrupted before its complete install record is written.
- Evidence: the resolved entry is held in the provisioner's plans and its operation is returned in `status.provisioning`. The model inventory, however, enumerates runtime-observed installs plus the fixed `models.CATALOGUE`; category entries likewise come from installed rows and that fixed catalogue. A new Browse plan belongs to neither until `_record` runs after all files finish. Both progress renderers only look up operations while iterating those existing model/category rows. `hubResolve` starts the download and re-enables the original choice button; it does not render the returned operation or retain a progress/cancel row. A failed download never reaches the point where the model would appear.
- Consequence: potentially multi-gigabyte work runs or waits without its promised progress and graphical Cancel control. A failure has no model row showing its reason or a way to resume that plan; after restart, a preserved partial plan is still undiscoverable in the visible inventory. This undermines the graphical provisioning/recovery contract in `docs/PROJECT.md:239-274`.
- Countercheck: the cancel endpoint, operation state, staged-plan persistence and catalogue-model progress UI are present. This is not a missing backend cancellation implementation. Once the full dynamic model is recorded, it can appear as installed. The gap is the pending/failed resolved model's absent inventory/UI identity.
- Minimal correction recommendation: include resolved pending/failed/interrupted plans in the model-management view, with their durable identity and operation state, or render an equivalent independent operations list. Preserve provenance and clearly distinguish pending bytes from installed usable models. Restore discoverability of partial plans after restart without automatically restarting network activity.
- Test gap: `test-models-card.cjs:469-479` supplies the managed model row itself; `test-control-centre.cjs:575-602` supplies the category option itself. `test_model_runtime.py:1582-1586` retrieves a partial plan by a pre-known ID. None of those inspected tests starts with an uncatalogued resolved operation that has no installed row and checks progress/cancel/restart discoverability.

### R35 — P2 — Resolving the same pinned Browse model again creates a duplicate download

- Exposure: **managed models selected through Browse**, including retrying a previously resolved download in the same app session or selecting a model already installed.
- Source: `backend/coordinator/models.py:95-108,632-647`; `backend/coordinator/hub.py:286-322`; `backend/coordinator/server.py:4585-4595`; `backend/coordinator/provisioning.py:161-181,188-204,387-398,435-439`; `frontend/app/app.js:4141-4151`.
- Trigger: resolve a repository/file at revision R, then choose exactly the same repository, revision, weights and projector again. The original may already be installed; alternatively its download may have failed or been cancelled. Both confirmations are explicit user actions, so this finding does not allege a silent download.
- Evidence: the server passes all planned/installed IDs as `taken`; `managed_id_for` treats every occupied ID as a collision and creates a `-2`, `-3`, etc. identity without comparing the existing source/file selection. The newly assigned ID also enters `manifest_digest`. Provisioning checks for concurrent setup and existing/staged files only under that ID's own directories, so the identical earlier files and partial bytes are not reused. The UI calls `downloadModel` with the newly returned ID every time.
- Consequence: a retry through the same Browse choice can restart from zero and strand the earlier partial directory. Choosing an installed model again can store a second full copy and expose duplicate model rows, wasting download/storage resources and invalidating reuse of the earlier model identity's preferences/checks.
- Countercheck: allocating a distinct ID is correct for a genuinely different source revision, file set or projector selection that happens to share a display slug. The existing same-ID concurrency guard and retained-byte hashing work, but repeated resolution changes the ID before those protections can apply. The finding does not recommend deduplicating by display name or accepting unverified equal-size files.
- Minimal correction recommendation: compare the complete pinned source/file selection against existing plans and installations before allocating a collision suffix. Return the existing identity for an exact match; allocate a new identity for a genuinely different selection. Preserve file hashing, safe naming and independently selected projector variants.
- Test gap: `test_model_runtime.py:1617-1623` verifies that a taken slug gets a different ID; the inspected Hub tests resolve a choice once. Provisioning resume and duplicate-operation tests reuse a fixed ID directly. Their composition through two identical `/v1/hub/resolve` calls is not covered in the inspected cases.

### Counterchecks, publication state and continuation

- Native qualification keeps fixture evidence separate from release-byte records. The sandbox qualifier records a missing control as failure. The execution artifact schema requires exact requested/actual profile identity and allowance evidence; no new falsified-pass conclusion is drawn from the inspected runner. These observations do not qualify a host, package or model in this session.
- Managed files are checked against their recorded hashes before use; local unmeasured candidates remain distinct from qualified worker profiles. The newly reviewed model-lifecycle findings do not justify introducing a measured-model allowlist or weakening integrity checks.
- Source inspection of engine/Python acquisition confirmed pinned hash checks before adoption. This pass does not independently establish the upstream signatures, licences, package freshness or absence of vulnerable dependencies.
- Fresh GitHub reads returned PR #88 at head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, `draft=true`, `mergeable=false`, `mergeable_state=dirty`. PR #86's comments response was empty. No independent verdict is inferred from an empty published timeline.
- **Local record only:** this message authorises review continuation and the already-requested local review records. Under current `AGENTS.md` section 4 it does not explicitly authorise Git/GitHub writes. No report upload, PR edit/comment, commit, push, merge or external message was made. R31–R35 are not yet in PR #88.
- Added five P2 findings, bringing the cumulative retained count to **34 (4 P1, 30 P2)**. R01 remains withdrawn/unresolved. No new P1 and no implementation approval is asserted.
- Next eligible review scope: remaining model/runtime transports and metadata, dependency locks/licences, deployment/RBAC/network policy and broader browser/accessibility/storage paths. Whole-codebase coverage remains incomplete; no percentage or clean bill of health is claimed.

Verification boundary: static source/caller/test reads, GitHub read-only reconciliation and local record checks only. No application/source fix, protected-document edit, test suite, generated/adversarial payload, build, installer, model/runtime call, download, device/host change, new task/chat or delegation.

Record checks observed: tracked-record `git diff --check` passed; the new report produced no whitespace diagnostics (the no-index command returns 1 because the added file differs from `/dev/null`). An independent read of the report counted 34 retained IDs, four P1 and 30 P2, with no duplicate/missing R01–R35 IDs; R01 is excluded as withdrawn. All three record files have final newlines and no trailing whitespace. Git state reads show only the existing review directory and the two append-only ledgers dirty, with application source, index, branch and HEAD preserved.

## Session 08 — 28 October 2026 — Runtime lifecycle and deferred validation continuation

The user asked to continue the codebase review. Continued the existing cumulative, review-only scope on branch `aditya`, source commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`. The existing review directory and two dirty append-only ledgers were preserved. No source repair, protected-document edit, Git/GitHub write, test, application import or runtime execution is authorised by this continuation.

The standalone Beta remains the current product scope (`docs/PROJECT.md:43-48`); managed Kubernetes workers are deferred. The three worker findings below describe retained functionality and conditions that must be addressed before that profile is enabled. They do not establish exposure in packaged standalone Beta. R39 is a standalone fault path. All four are static conclusions, without a fault injection, API-server reproduction or live network observation.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Local inference transports | Complete `backend/coordinator/runtime.py` and `runtime_llamacpp.py` | Followed loopback admission, metadata/locality confirmation, cancellation, bounded response parsing, streaming and model/profile identity. No Ollama/llama.cpp request, model download, network probe or runtime-version qualification was performed. Broader model metadata and dependency evidence remain incomplete. |
| Managed-engine lifecycle | Complete `backend/coordinator/engine.py`; `local_engine.py:302-347` and focused lease/probe helpers; `desktop/lifecycle.py:440-511` | Complements Session 07's full facade read with launch, readiness, ownership, recording, stop and orphan recovery. No subprocess or native process-management behavior was exercised. |
| Retained validation path | Complete `backend/worker/jobspec.py`, `kube.py`, `validate.py` and `packages.py`; `executor.py:52-90,391-446` | Traced immutable package publication/read verification, restricted Job construction, authenticated API calls, runner staging/limits, completion/cancel/deletion and executor failure handling. Remaining Redis, platform and remote-coordinator paths are not declared complete. |
| Kubernetes deployment composition | Complete `deploy/k3s/00-namespace.yaml`, `10-redis.yaml`, `20-worker.yaml`, `30-runtime-egress.yaml`, `40-executor.yaml` and `50-validation.yaml` | Read Services, identities, volumes, image policy, probes, RBAC, admission and the combined NetworkPolicies. Address placeholders and required deployment substitutions are acknowledged; no manifest was applied or accepted by a cluster. Docker/base-image/provenance and host firewall evidence remain separate. |
| Counterexample/test source | Selected `backend/coordinator/test_engine.py:90-300,330-392` and focused record/stop searches; `backend/worker/test_validation.py:1-148,390-527,571-594`; `deploy/k3s/test_manifests.py:170-305` | Inspected assertions and fakes for coverage gaps. No test command, suite, generated payload or stand-in engine was executed. Searches alone are not complete test-file review. |
| External semantic verification | Official Kubernetes v1.36.4 API-server/Job source; official NetworkPolicy and ServiceAccount documentation | The retained version row in `docs/architecture.md:530` records K3s `v1.36.4+k3s1`; this is a repository pin, not an observed current cluster version. Upstream source was consulted to verify admission ordering rather than assuming client-submitted YAML is what CEL evaluates. |

### R36 — P2 — Validation admission rejects the fields Kubernetes adds to every normal Job

- Exposure: **deferred managed Kubernetes validation**, when the supplied admission policy/binding is installed and an otherwise valid Job is created as `aegisforge-executor`.
- Source: `deploy/k3s/50-validation.yaml:76-108,194-200`; `backend/worker/jobspec.py:78-157,212-227`; `backend/worker/executor.py:393-411`.
- Trigger: submit the ordinary Job returned by `build_job`, with automatic selector generation and its two application labels. Assume the API address, image and other deployment prerequisites are correctly configured; no malformed or adversarial input is needed.
- Evidence: the policy requires an absent `object.spec.selector` and exactly two Pod-template labels. Kubernetes v1.36.4's Job strategy creates the selector and adds both legacy and prefixed Job-name/controller-UID labels during `PrepareForCreate`. The REST store runs that preparation before its validating admission callback. The evaluated object therefore has a selector and six labels, so both policy conditions fail under `validationActions: [Deny]`. See the official [Job strategy](https://raw.githubusercontent.com/kubernetes/kubernetes/v1.36.4/pkg/registry/batch/job/strategy.go) (lines 87–90, 215–268), [REST preparation](https://raw.githubusercontent.com/kubernetes/kubernetes/v1.36.4/staging/src/k8s.io/apiserver/pkg/registry/rest/create.go) (95–120), [store ordering](https://raw.githubusercontent.com/kubernetes/kubernetes/v1.36.4/staging/src/k8s.io/apiserver/pkg/registry/generic/registry/store.go) (466–474) and [admission callback wiring](https://raw.githubusercontent.com/kubernetes/kubernetes/v1.36.4/staging/src/k8s.io/apiserver/pkg/endpoints/handlers/create.go) (165–174).
- Consequence: the API rejects normal validation Job creation before a sandbox Pod runs. The executor reports validation failure/unavailability; this is an availability defect, not a false pass or an unrestricted execution fallback.
- Countercheck: the client manifest correctly omits manual selectors. That does not preserve absence after server preparation. Other policy checks still protect image, mounts, resources and identity; this finding is not a recommendation to remove the policy or permit arbitrary selectors/labels.
- Minimal correction recommendation: validate the server-prepared shape, allowing only the expected controller-generated selector and standard labels bound to this Job's identity, alongside the existing app/attempt labels and restrictions. Preserve automatic selector generation and fail-closed enforcement. Admission acceptance must be checked before claiming this deployment works.
- Test gap: `deploy/k3s/test_manifests.py:215-232` asserts the literal `labels.size() == 2` text. `backend/worker/test_validation.py:399-412` accepts the raw manifest in `FakeKube` without server preparation or CEL evaluation. These inspected checks cannot establish admission of a real Job. No API-server dry run was performed.

### R37 — P2 — Validation Pods inherit the namespace-wide DNS egress exception

- Exposure: **latent isolation defect in deferred Kubernetes validation**. In the full supplied configuration, R36 currently prevents these Jobs from being admitted. This finding describes the policy composition for an admitted validation Pod, including after R36 is corrected; it does not assert a currently executed escape.
- Source: `deploy/k3s/00-namespace.yaml:25-46`; `deploy/k3s/50-validation.yaml:259-281`; `backend/worker/jobspec.py:103-119`; `backend/worker/validate.py:227-252`.
- Trigger: an admitted Pod with `app: aegisforge-validation` executes supplied Python tests while all namespace policies are present and the cluster has the selected DNS Pods. The test code can make its own DNS requests; the validation wrapper's lack of socket calls does not constrain imported untrusted code.
- Evidence: `allow-dns` selects every Pod in `aegisforge` using `podSelector: {}` and grants UDP/TCP 53 to kube-system DNS Pods. `validation-egress` also selects the validation Pod but contributes an empty allowance. Kubernetes combines matching policy allowances by union, so the empty policy cannot subtract the DNS grant. This is the documented [NetworkPolicy composition rule](https://kubernetes.io/docs/concepts/services-networking/network-policies/#the-two-sorts-of-pod-isolation). The runner applies resource limits and the Job uses RuntimeDefault seccomp; neither inspected layer supplies a separate deny-all networking control.
- Consequence: the retained validation profile's explicit no-DNS/no-egress promise is not enforced by its supplied policy set. Requests can reach the selected cluster DNS endpoint where its ingress permits; forwarding data to an outside DNS authority depends on the resolver and live network configuration and was not observed. No direct arbitrary-IP access, host escape or demonstrated confidential-data transfer is claimed.
- Countercheck: the separate runtime-egress policy does exclude validation Pods, and the Job has no ServiceAccount token. Those controls restrict other paths but do not cancel `allow-dns`. R36 must not be bypassed merely to demonstrate this finding. Policy enforcement and DNS forwarding were not tested on a device/cluster.
- Minimal correction recommendation: narrow the shared DNS allowance to the trusted workload identities that need it and exclude validation Pods. Preserve the validation deny-all policy. Review the union of every selecting policy, then verify denied DNS as part of authorised deployment qualification.
- Test gap: `deploy/k3s/test_manifests.py:245-261` checks the empty validation policy and exclusion from runtime policy separately. It does not combine them with the namespace-wide DNS exception, so its inspected assertions do not prove no-egress isolation.

### R38 — P2 — A long-running executor keeps using its original projected token after expiry

- Exposure: **deferred Kubernetes executor**, on a deployment using the normal rotating projected ServiceAccount token. This is independent of admission correctness; R36 can mask useful validation before the token failure becomes visible.
- Source: `backend/worker/kube.py:62-84,102-124`; `backend/worker/jobspec.py:189-201`; `backend/worker/executor.py:63-76,393-411`; `deploy/k3s/40-executor.yaml:64-73,128-145`.
- Trigger: the executor remains alive past the validity of the token initially read by its first `Kube` client, while Kubernetes rotates the token file. The cluster's expiry/extension settings determine the time to failure; no one-hour deadline is asserted.
- Evidence: `Kube.__init__` reads `root/token` into `self._token` once, and every request builds its Authorization header from that same string. `JobValidator` caches one client, and the executor retains that validator. Neither a file replacement nor a 401 response reloads the token. Kubernetes rotates projected tokens and assigns reloading to the application ([official ServiceAccount guidance](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/#launch-a-pod-using-service-account-token-projection)).
- Consequence: once the initially cached credential is no longer valid, subsequent Job API calls continue failing even though a valid replacement is mounted. Validation remains unavailable until the client/executor is recreated. The manifest's liveness probe checks Redis only, so this authentication failure alone does not trigger a restart. The caller fails closed; no false validation pass is inferred.
- Countercheck: reading the token once is adequate for an explicitly mounted fixed legacy credential, but the supplied executor enables normal automatic ServiceAccount mounting and does not declare such a fixed token Secret. No credential, real token, cluster or actual uptime was inspected. Extending token lifetime delays rather than corrects stale-client behavior.
- Minimal correction recommendation: reread the projected token at a bounded interval or before requests, preserving certificate/hostname verification and fail-closed behavior on an unreadable credential. If adding refresh-on-auth-failure, bound it and avoid blindly replaying a non-idempotent Job creation whose outcome is unknown. Do not replace rotation with a permanent credential.
- Test gap: `backend/worker/test_validation.py:571-590` checks missing token/CA and forbidden TLS bypasses; its API fake does not exercise credential headers or token replacement. Add a focused client regression that replaces the mounted-token fixture after construction and verifies use of the replacement, including missing-token failure. No such check was executed here.

### R39 — P2 — Failure to record a newly launched engine bypasses process cleanup

- Exposure: **standalone managed llama.cpp startup**, on a filesystem fault after child creation.
- Source: `backend/coordinator/engine.py:423-437,473-491,531-554,576-586,622-639`; `backend/coordinator/local_engine.py:329-347`; `desktop/lifecycle.py:456-500`.
- Trigger: spawning the engine succeeds, but writing/replacing `engine-process.json` fails, for example because of an I/O error, a changed directory permission or a disk filling between preflight and record creation.
- Evidence: `_record_process()` runs after `_spawn()` but before the `try` whose exception handler stops a failed startup. Its temporary-file write and `os.replace` can raise `OSError`, escaping that cleanup. `ensure` handles only `EngineError`, and the facade's `finally` releases its lease without stopping this child. No committed record exists on a first launch with a failed record write.
- Consequence: the initiating request fails while the engine can remain running and loading/holding model resources. The same application instance still holds its process object; a later retry or normal graceful quit can stop it. If the application instead crashes or is forcibly ended before that cleanup, the next launch sees no durable record, cannot identify this survivor through the normal reaper, and may start another engine on a different free loopback port. The fault defeats the intended one-owned-engine recovery boundary and can leave substantial memory/compute in use.
- Countercheck: failed readiness, cancellation and foreign-engine checks already execute inside the cleanup handler. Existing survivor handling correctly retains records and blocks replacements when termination cannot be confirmed. Those protections start too late for a record-write failure. Preflight free-space checks reduce some failures but do not guarantee the later write. No claim is made about killing unrelated processes, network exposure or a reproduced orphan.
- Minimal correction recommendation: put durable process recording inside the post-spawn cleanup boundary, terminate and wait for the tracked child on recording failure, and surface the storage failure. If termination cannot be confirmed, preserve in-memory ownership and block replacement; keep the existing identity checks and survivor handling rather than treating an uncertain child as stopped.
- Test gap: the inspected launch tests cover successful recording, readiness/cancel failures and known-record orphan recovery; stop tests cover a tracked survivor. Focused searches found no injected record-write/replace failure after successful spawn. Add a regression that raises at that point and verifies confirmed child termination or an explicit replacement block. No subprocess or fault-injection test was run.

### Counterchecks, verification boundary and continuation

- Local inference remains admitted through fresh model identity/locality/profile checks in the inspected transports, with loopback endpoints and explicit cancellation. The reads did not establish a new defect in those checks; they also do not prove absence of all transport flaws or qualify a runtime/device.
- Package publication stages a complete attempt tree before rename; received paths/content are validated and resource reads recheck the stored digest. The reviewed validation Job mounts only its selected package subpath read-only and a bounded temporary workspace, with no token or pairing-store mount. These positive static controls do not repair R36–R38 or prove cluster isolation.
- R36 and R37 must be considered together: fixing admission makes validation reachable, so the DNS composition must be corrected/qualified before enabling untrusted validation. An admission denial must not be removed as a shortcut. Token lifetime is configuration-dependent; no invented outage time or current cluster claim is recorded.
- Added four P2 findings, bringing the cumulative retained count to **38 (4 P1, 34 P2)**. R01 remains withdrawn/unresolved. Earlier IDs are carried forward, not claimed as freshly revalidated.
- **Local records only:** no GitHub query or write occurred in Session 08. PR #88's last verified state is the Session 07 receipt above, not a current remote-state assertion. R31–R39 have not been published by this review continuation. No commit, push, PR change, external message, source fix or protected-document edit was performed.
- Checks performed in this session are source/document reads, read-only Git state checks and official upstream browsing. No test suite, application import, generated/adversarial payload, build, installer, runtime/model call, download, API-server dry run, cluster/device/network action, new task/chat or delegation was performed.
- Existing focused offline suites, **not executed**, are `python3 -B -m unittest backend.coordinator.test_engine backend.worker.test_validation deploy.k3s.test_manifests`. Their current cases do not reproduce all four findings; proposed regression cases are described above. Real admission and network enforcement require a separately authorised disposable-cluster qualification, rather than treating string assertions as acceptance evidence.
- Next eligible review scope: remaining dependency locks/licences and acquisition provenance, Docker/base images and build steps, broader model metadata/profile handling, remaining SQLite/artifact persistence and browser/accessibility paths. Full-codebase coverage remains incomplete; no clean bill of health or coverage percentage is claimed.

Record checks observed: the new report produced no whitespace diagnostics (`git diff --no-index --check /dev/null reviews/codebase-audit.md` returns 1 because the new file differs). Read-only record inspection found R01–R39 exactly once, 38 retained findings excluding withdrawn R01, four P1 and 34 P2, final newlines and no trailing whitespace in all three records. Git state reads show only the review directory and the two existing dirty ledgers, an unchanged index, branch `aditya` and HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`; application source is preserved.

## Session 09 — 29 October 2026 — Check prior reviews and reconcile PRs

Request: check all review work so far and investigate whether many PRs were created. This pass reconciles the cumulative records and publication history. It does not expand source coverage, implement findings or treat consistency as fresh proof of all 38 defects.

### Review records checked

| Session | Finding-count change | Retained total at that checkpoint | Publication action |
| --- | --- | --- | --- |
| 01 | R01–R17 initially recorded | 17 | Local record; later included in #88 with corrections. |
| 02 | Withdrew R01 as a confirmed bug; no new ID | 16 | Local re-review; later included in #88. |
| 03 | Added R18–R23 | 22 | Inspected the already-existing #86; created no PR. |
| 04 | Rechecked the 22 retained findings; no new ID | 22 | Created #88 as the explicitly authorised report-only context PR. |
| 05 | Added R24–R28 | 27 | Updated #88 and added its first findings comment. |
| 06 | Added R29–R30 | 29 | Updated #88 and added its second findings comment. |
| 07 | Added R31–R35 | 34 | Local record only. |
| 08 | Added R36–R39 | 38 | Local record only. |

Read-only parsing found each R01–R39 heading exactly once and unique retained titles. Excluding withdrawn R01 gives 38 findings: four P1 and 34 P2. Count changes reconcile as `17 - 1 + 6 + 0 + 5 + 2 + 5 + 4 = 38`. These are stable finding IDs, not separate repair PRs or evidence of complete repository coverage. R01's original heading/recommendation is preserved as history; its explicit withdrawal takes precedence.

The published report was fetched at immutable head `c9342439ca98eb4c89626b3262665ebc72a4003a`, blob `80a0a56c9a4d88bb2b96c597b2f267c829259041`. It contains 29 retained findings through R30. Its R01–R30 finding sections match the corresponding local sections exactly; no older finding was silently changed or lost between those copies. The nine additional local sections are R31–R39. This comparison checks record fidelity, not the correctness or independence of every underlying source conclusion.

### Live PR inventory and attribution

Enumerated all 88 repository PR entries, numbers #1–#88, including closed entries. Reviewed their titles and targeted descriptions; template-only mentions of “do not merge” in #45/#57 are not additional audit PRs. The two explicit whole-codebase review vehicles are:

| PR | Role / attribution | Current observed state | Scope |
| --- | --- | --- | --- |
| [#88 — Review only: cumulative whole-codebase findings — DO NOT MERGE](https://github.com/prachi-satbhai0741/Refinix/pull/88) | Created by this cumulative audit in Session 04, as recorded in its publication receipt and request ledger. | Open; draft; `merged=false`; `mergeable=false`; `mergeable_state=dirty`; `auto_merge=null`. | One changed file, `reviews/codebase-audit.md`; three commits; two top-level findings comments. The isolated base and intentional conflict remain. |
| [#86 — Full-codebase review (do not merge)](https://github.com/prachi-satbhai0741/Refinix/pull/86) | Separate review snapshot opened by another account before this audit's context PR. | Open; draft; `merged=false`; `mergeable=true`. Draft status is distinct from an actual content conflict. | 384 changed files relative to its empty review base; a source snapshot, not this audit's repair batch. |

The connected account's history contains 62 PRs, of which 61 are merged and #88 is the sole open entry returned for that account. The other 61 predate this cumulative audit; the newest is #83 from 12 October. Account authorship does not prove that this agent created each historical PR. Several earlier implementation/release changes have separate member-to-dev and dev-to-main PRs, for example [#81](https://github.com/prachi-satbhai0741/Refinix/pull/81) and [#82](https://github.com/prachi-satbhai0741/Refinix/pull/82). Those are historical integration steps, not new PRs per audit session.

### Scope, review feedback and remaining discrepancy

- #88's current changed-file list contains only `reviews/codebase-audit.md`. A comparison from audited source `e6b9858d880c8200cce6e8a4ca2784190c662f44` to its head also contains only that report, across three commits. No application fix is present in this audit PR.
- #86's snapshot and the local source both have tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`, freshly checked through its Git commit object and local `git rev-parse`. The normal commit comparison returned no common ancestor because the snapshot uses separate history; tree identity, rather than a successful ancestry comparison, supports the content match.
- #88's returned discussion contains only the two previously published findings comments, R24–R28 and R29–R30. #86's returned discussion is empty. No published independent accept/reject/needs-evidence verdict was returned; that does not prove another agent is idle or has no unpublished draft.
- The material publication gap is **nine local findings, R31–R39**, absent from #88. The recommended publication path is to update the same existing report PR while preserving its draft/conflict block. Creating another review PR would fragment the record. This message authorises checking, not Git/GitHub writes, so no upload, PR edit, comment, closure or merge was performed.
- Earlier re-review/countercheck claims remain tied to their recorded sessions. This reconciliation does not establish that all 38 findings have independent approval, executable regressions, runtime reproductions, fixes or release acceptance. Source-review coverage remains incomplete.

Only the cumulative local report and the two append-only ledgers change. Application source, protected docs, index, branch and HEAD are preserved. No new PR, source repair, test command, application import, model/runtime/native call, build, download, installer, device/host action, external message, task/chat or delegation was performed.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 means it differs from `/dev/null`). Read-only record checks confirmed Sessions 01–09 once each, R01–R39 once each, the retained 4 P1/34 P2 counts, unique current ledger entries, final newlines and no trailing whitespace in all three records. Git state reads confirm only the review records dirty, no staged changes and unchanged branch/HEAD. Existing #88 was attached to this chat for visibility; that attachment does not create or modify a GitHub PR.

## Session 10 — 30 October 2026 — Dependency inputs, persistence and Code UI continuation

The user asked to continue the full-codebase review. Baseline remains branch `aditya`, source commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`; the existing dirty review records were preserved. Continued source inspection and local review records only. No application implementation, protected-document edit, test command, runtime call, download or Git/GitHub write is authorised by this message.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Dependency declarations and locks | Complete `backend/requirements.txt`, `desktop/requirements-desktop.txt`, runtime/render locks, the three desktop runtime locks, three desktop build locks, worker-image lock and `desktop/test_dependency_pins.py`; release lock header/requirement declarations and selected hash ranges | Read include structure, exact versions, target/interpreter notes, hashes, source-only build requirements and declaration-drift checks. No dependency was installed/imported, no test ran, and published artifact hashes, complete licence obligations, vulnerabilities and metadata freshness were not independently established. The release lock's long hash list is not declared fully reviewed. |
| Worker-image inputs | Complete `backend/worker-image/Dockerfile`, `Dockerfile.dockerignore`, `README.md` and `provenance.json`; archived build invocation at `docs/archive/c04-ubuntu-build-handoff.md:111-130`; `deploy/k3s/test_manifests.py:1-76,280-305` | Traced local context to directory COPY, pinned packages, offline build checks and historical image identity. Historical recorded builds are not a build of this source performed here. No Docker/BuildKit command, image pull or synthetic context was executed. |
| Remaining SQLite persistence ranges | `db.py:307-704,919-1243,1368-1786,1858-1917,2297-2437,2728-2900`; focused existing attachment/deletion helpers | Complements earlier source reads across schema, drafts, search/export, model preferences, Code conversations/repositories, validation/audit, model installs and artifacts. Previous coverage is carried forward at the unchanged source; these reads are not a fresh re-review of every previously covered database path. No user database was opened or changed, and crash/migration/filesystem behavior was not exercised. |
| Artifact and request completion | `server.py:2115-2235,2890-2988,3580-3656,4168-4260,4386-4411,4518-4540,4678-4715`; `code_service.py:327-376`; selected conversation-test draft/deletion assertions | Checked digest-bound export, claim timing, final-message ordering, cancellation cleanup, source/view routes and durable helper callers. Rejected candidate findings are described below. This is selected handler coverage, not complete `server.py` review. |
| Code UI state and accessibility | `app.js:1480-1530,1880-1972,2005-2158,2250-2375,2450-2635,2730-2810,2853-2885,6080-6238,6239-6310,6330-6488`; selected Code HTML and CSS/focus/media-rule searches; shell size constants | Followed project/conversation changes, Apply/Undo refresh, viewer request tokens, tree rebuilding and keyboard control creation. HTML/CSS searches are not full stylesheet/visual/accessibility coverage. No browser, DOM harness, screen reader or native WebView was run. |
| Counterexample and upstream source | `test-code-surface.cjs:1-115,378-488` and focused stale-response/focus searches; official Docker context documentation, BuildKit v0.33.0 dependency pin, patternmatcher v0.6.1 source and W3C keyboard guidance | Inspected test fakes and source semantics, not their execution. No local stand-in implementation was run to claim a reproduction. |

### R40 — P2 — Worker-image directory exceptions admit unlisted local files

- Exposure: **retained worker-image build tooling**, when built from a local repository context containing an unlisted file under a copied source directory. This is not an assertion about a published image or standalone desktop package.
- Source: `backend/worker-image/Dockerfile.dockerignore:1-20`; `backend/worker-image/Dockerfile:15-23`; build invocation at `docs/archive/c04-ubuntu-build-handoff.md:115-126`; intended exclusion claim at `backend/worker-image/README.md:25-27`.
- Trigger: build the existing Dockerfile using the documented repository-root context while an untracked or ignored local file exists under `backend/worker/` or `backend/contracts/`, for example a local text/debug file. No private fixture was created for this review, and no current private file is alleged to exist.
- Evidence: the initial `**` exclusion is followed by `!backend/`, `!backend/contracts/`, `!backend/worker-image/` and `!backend/worker/`. Directory exceptions apply to descendants; the later named-file exceptions do not narrow an already re-included directory. Docker documents slash normalization and exception precedence in its [build-context documentation](https://docs.docker.com/build/concepts/context/#dockerignore-files). The recorded BuildKit v0.33.0 [pins patternmatcher v0.6.1](https://raw.githubusercontent.com/moby/buildkit/v0.33.0/go.mod); its [parent-aware matching code](https://raw.githubusercontent.com/moby/patternmatcher/v0.6.1/patternmatcher.go) (120–152, 202–253) confirms this inference. Both source directories are then copied wholesale into `/app/backend/`.
- Consequence: an unlisted local file in either copied directory can enter image layers outside the claimed named-input allowlist. If it contains private data, a later image transfer can disclose it; this is conditional, not an observed leak. Other backend descendants are eligible context inputs but are not all copied by this Dockerfile. No claim is made that BuildKit always transfers every unused sibling file.
- Countercheck: root `.git`, frontend and other paths remain excluded by the initial rule. Package/image digests identify the resulting bytes but do not make the build context a tracked-file allowlist. `.gitignore` does not replace Docker's input selection. This resembles R29's source-provenance consequence, but concerns a distinct worker-image input mechanism and correction rather than the public desktop frontend enumerator.
- Minimal correction recommendation: build from an exact tracked input manifest, or remove broad directory re-inclusions and explicitly admit every required worker/contract input. Update that list for the executor/validation modules the current Dockerfile needs; simply retaining the old small named list would omit required source. Preserve pinned dependencies, no-network checks and non-root execution.
- Test gap: inspected manifest checks compare recorded image digests and Pod restrictions; the Dockerfile's suites exercise worker behavior after COPY. Neither inspected mechanism proves that an unlisted context file was excluded. A future authorised synthetic-context check should verify both rejection of an extra file and inclusion of all current required modules. No image build was run.

### R41 — P2 — A delayed post-write refresh can overwrite another project's same-named file view

- Exposure: **standalone Code viewer**, while switching between two connected projects during a post-Apply/Undo file refresh.
- Source: `frontend/app/app.js:2547-2587,2853-2881,2014-2025,6239-6309,6423-6448`; bounded view endpoint at `backend/coordinator/code_service.py:327-374` and `server.py:4393-4400`.
- Trigger: A's `README.md` is open. Apply or Undo starts `refreshOpenFile()` for A; delay that view response. Switch to B and finish opening B's own `README.md`, then let A's older refresh response arrive. Both reads may be properly authorised; no failed switch is required.
- Evidence: `refreshOpenFile` captures A's repo/path but, after awaiting the request, checks only whether an open file still has the same relative path. B's `README.md` passes that guard. The handler assigns A's returned record to `openFile` and calls `paintFile` while B remains the active project/conversation. It does not check repo identity, conversation, `viewerToken` or `codeGeneration`.
- Consequence: A's content replaces the file body being shown under B's current navigation/context, and the internal viewer record also points back to A. The user can reason about or prepare work against the wrong displayed source. No wrong-project filesystem write, read-policy bypass, automatic model submission or cross-workspace access is established by this finding.
- Countercheck: `openFileInViewer` already rejects stale responses with viewer and generation tokens, and project switching clears the old viewer. Those protections do not cover this separate refresh handler once B reopens the same relative path. This differs from R31's failed ordinary-Chat switch: the Code switch and B's own read can both succeed here.
- Minimal correction recommendation: bind the refresh result to the captured project, conversation and viewer request identity and discard it after navigation/close/reopen. Reuse the existing viewer-token/generation pattern and keep the disk reread after a write when its original view is still current.
- Test gap: `test-code-surface.cjs:463-474` verifies late `openFileInViewer` responses; focused searches found no `refreshOpenFile` regression. Cover a delayed refresh for A, a successful same-path open for B, then A's reply, checking both visible bytes and the retained viewer identity. No harness or timing reproduction was executed.

### R42 — P2 — Expanding an Explorer folder removes keyboard focus

- Exposure: **standalone Code Explorer**, during normal keyboard navigation.
- Source: `frontend/app/code.html:54-57`; `frontend/app/app.js:6119-6146,6198-6224`; test fake at `frontend/app/test-code-surface.cjs:23-51` and expansion assertions at `404-415`.
- Trigger: focus a folder's tree-row button using the keyboard and press Enter/Space to expand or collapse it.
- Evidence: the activation handler changes the expanded-folder set and synchronously calls `renderExplorer`. That function removes every old row with `replaceChildren` and creates new buttons; it neither preserves the focused node nor restores focus to its replacement. The [W3C keyboard-interface guidance](https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/#discernible-and-predictable-keyboard-focus) describes focus falling to the body when a focused DOM node is removed without managed restoration. The [tree pattern](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/#keyboardinteraction) expects focus to remain on a node when it is opened.
- Consequence: opening a folder loses the user's visible keyboard position in the Explorer instead of letting them continue from that folder into its children. Repeated navigation requires recovering their place. Exact subsequent Tab behavior and assistive-technology announcements remain WebView-dependent and were not observed; this is not a claim that every control is keyboard-inoperable.
- Countercheck: rows are native buttons with tree-item roles, so ordinary button activation is available. Focus-ring CSS and persisted expanded-folder state are also present. They do not preserve focus when the focused DOM element itself is removed.
- Minimal correction recommendation: retain the toggled row's DOM identity or capture its stable project/path identity and restore focus to its replacement after redraw. Only restore when focus was inside the Explorer, so unrelated refreshes do not steal focus from the composer. Keep a logical surviving target when collapsing a focused subtree.
- Test gap: the existing expansion test invokes `onclick` and checks expansion state. Its fake implements `focus()` as a no-op and `replaceChildren` as an array update; it cannot detect browser focus loss. Add a real-DOM keyboard regression or separately authorised native keyboard check. Neither was run here.

### Counterchecks, publication state and continuation

- `server.py:4231-4242` hashes the actual artifact bytes before claiming its digest-bound export approval. The inspected artifact-registration path deletes the newly written file if recording fails and removes it on cancellation. A candidate unchecked-artifact-export or unrecorded-file claim is not retained.
- Draft saves are explicitly serialized in one browser (`app.js:1486-1523`), and sending awaits the prior save before submission. The database clears only matching submitted text and refuses delayed saves to deleted chats. A candidate single-browser out-of-order-save bug is not retained. Concurrent-tab editing is explicitly not merged by that client mechanism.
- Normal local response finalization records the assistant message before marking the job complete under `db.LOCK` (`server.py:2162-2226`). The inspected delete path uses the same lock and rejects active jobs. No newly established delete-between-completion-and-final-message race is recorded.
- Pin declarations, hashes and provenance records are source evidence, not proof that a current upstream artifact is licensed, safe, available, vulnerability-free or reproducibly installed. This session makes no dependency-adoption or supply-chain-acceptance claim.
- Added three P2 findings, bringing the cumulative retained count to **41 (4 P1, 37 P2)**; R01 remains withdrawn/unresolved. Earlier findings are carried forward at their recorded dispositions. No additional P1 was inferred from conditional build inputs or UI behavior.
- Fresh GitHub reads returned #88 at unchanged head `c9342439ca98eb4c89626b3262665ebc72a4003a` and isolated base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, draft, unmerged, `mergeable=false`, with one changed file. Its discussion still contains only the two prior findings comments; #86's returned discussion is empty. No published independent verdict or duplicate of R40–R42 was returned. Absence of comments does not establish another agent's execution status.
- **Local records only:** no PR, branch, commit, comment or GitHub state was created/changed. R31–R42 remain unpublished by these continuations. The existing #88 remains the publication vehicle; no additional review PR is needed.
- Focused existing suites, **not run**, are `node --test frontend/app/test-code-surface.cjs` and `python3 -B -m unittest desktop.test_dependency_pins backend.coordinator.test_conversations backend.coordinator.test_documents`. Their inspected current cases do not reproduce all three findings. Docker context/image checks and native DOM/WebView accessibility verification need separately authorised execution and suitable new synthetic regressions.
- Next eligible scope: remaining coordinator HTTP/model/profile helpers, browser settings/updates and full HTML/CSS accessibility, model/runtime provenance and upstream dependency verification. Whole-codebase coverage, independent validation and runtime/device/release acceptance remain incomplete.

Verification boundary: static source/test reads, read-only Git/GitHub inspection, official upstream browsing and local record checks only. No application fix, protected-doc change, test command, application import, model/native/browser/DOM execution, Docker build, generated fixture/payload, download, installer, device/host change, external message, new PR/task/chat or delegation.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only checks found Sessions 01–10 and R01–R42 once each, 41 retained findings excluding R01 (4 P1, 37 P2), unique current ledger entries, final newlines and no trailing whitespace in all three records. Git state reads show only the review directory and two existing dirty ledgers, no staged changes, unchanged branch `aditya` and HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`; application source is preserved.

## Session 11 — 31 October 2026 — Model metadata and Settings/update state continuation

The user said "alright proceed", continuing the existing review-only full-codebase audit. Baseline remains branch `aditya`, source commit `e6b9858d880c8200cce6e8a4ca2784190c662f44` and tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. The pre-existing dirty report and ledger records were preserved. This message does not authorise application implementation, test execution, protected-document edits or Git/GitHub writes.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Model metadata and profiles | Complete `backend/coordinator/models.py:1-1121` and `backend/contracts/profiles.py:1-526`; focused `docs/model-catalog.md` requirements | Read catalogue provenance, recorded model reconstruction, integrity/lifecycle labels, self-test result binding and strict remote versus local-candidate profile helpers. Publisher claims and pinned model metadata were not independently refreshed upstream; no model/download/self-test ran. This is not blanket approval of every catalogue entry or profile. |
| Coordinator identity and inventory | `server.py:433-552,976-1235`; focused existing model/runtime test source | Followed origin-qualified key resolution, stored preferences, observations, current-check fingerprints, inventory, selection, disabling and removal-impact reporting. The long server remains only partially reviewed; the self-test execution handler after 1235 and remaining HTTP/status helpers need further coverage. |
| Settings and update UI | Complete `frontend/app/control.html:1-384`; `app.js:3304-3430,3463-3632,4178-4594,5596-5638,6039-6069` | Read model facts/Details rendering, update view/action guards, notices, import/download/preparation/install handlers and periodic refresh. No browser/DOM/native WebView execution or visual/assistive-technology check. Full shared HTML/CSS, other settings renderers and remaining UI state still need review. |
| Backend and native update connections | `updates.py:690-770,796-834,1086-1122,1265-1287,1372-1506`; `server.py:4595-4619`; `install_methods.py:335-383`; `desktop/shell.py:731-790`; `desktop/update_apply.py:444-468,1147-1193,1236-1268`; `docs/releases.md:381-407` | Traced checked offer versus staged download, explicit cancellation, package admission, Debian recovery-copy journaling and committed recovery reporting. Complements earlier full/helper reads, not a fresh complete updater audit. No update package was read, staged, prepared, installed or recovered. |
| Regression counterchecks and publication | Selected source in `test-update-control.cjs` including state fixtures, rapid-click, offline and method-specific cases; `test-models-card.cjs:627-660` and focused Details/update searches; `test_update_install.py:100-117,347-390`; `test_update_methods.py:125-138,150-220,268-302`; live read-only #86/#88 metadata/discussions | Inspected existing assertions and their missing state combinations. No suite, fake DOM, application import or synthetic reproduction executed. Published discussions do not substitute for independent source validation. |

### R43 — P2 — An older verified download blocks the UI action for a newer signed offer

- Exposure: **standalone Updates**, for a user who downloads one update and leaves it uninstalled until a newer update is offered.
- Source: `frontend/app/app.js:4192-4237,4259-4300,4501-4504`; `backend/coordinator/updates.py:801-834,1086-1117,1372-1402`.
- Trigger: version V1 is installed; V2 has finished downloading and remains verified. The user explicitly checks again and receives a valid newer V3 offer. No prepared install, failed download or concurrent operation is necessary.
- Evidence: `check()` changes `self.offer` without discarding `self.download`, so the backend can report offer V3 alongside verified download V2. The UI's view prioritises any verified download, and `updateActions` defines `verified` solely from its state, suppressing the download action whenever it is true. The download handler also refuses every cached `verified` state without comparing versions/targets. In contrast, the backend reuses a verified download only when its version/target match the offer, verifies size/digest for that reuse, and otherwise supports starting the newer download.
- Consequence: Settings can list V3 under Offered while showing only the older V2 preparation/install action and no Download V3 action. The normal header and Settings download controls cannot advance to V3 from this reachable state. The user's newer offer is not silently installed, and no signature/compatibility bypass is established.
- Countercheck: backend admission re-verifies staged evidence, requires a version newer than the installed app, and checks lane/channel/schema compatibility. Installing an authentic V2 can still be valid; that does not make hiding the explicit V3 download action correct. Existing import or direct API routes do not repair the normal download UI.
- Minimal correction recommendation: distinguish a retained verified package from a package matching the current offer, and use the same identity comparison in view rendering, actions and click guards. Permit an explicit newer download while retaining backend integrity checks. Handle any already-prepared older install through the existing explicit cancellation flow rather than silently replacing it.
- Test gap: `test-update-control.cjs:110-118` separates offered, verified and ready fixtures; the inspected rapid-click and method-specific cases do not combine an older verified download with a newer offer. Add that combination for both header and Settings, asserting the request targets the newer offer and stale install state is handled explicitly. No fixture or UI execution was performed.

### R44 — P2 — Settings reports no retained recovery copy after a successful Ubuntu update

- Exposure: **standalone Ubuntu `.deb` update recovery information**, after a successful update commits.
- Source: `backend/coordinator/install_methods.py:358-381`; `desktop/shell.py:775-786`; `desktop/update_apply.py:444-468,1149-1160,1236-1268`; `backend/coordinator/updates.py:747-768`; `frontend/app/app.js:4344-4347,4458-4465`; manual-recovery contract at `docs/releases.md:399-403`.
- Trigger: a Debian-package update successfully commits, leaving the previous version's recovery `.deb`, checksum and data copy present. This method uses root package installation rather than an application-directory swap, so its journal has `recovery_copy` and no `previous_app`.
- Evidence: `DebPackage.prepare` explicitly saves the recovery package/checksum under `updates/recovery-packages/` and returns `recovery_copy`; the shell carries it into the update journal. Successful cleanup accepts `previous_app` **or** `recovery_copy`. `_kept()` exposes the latter as `previous_package`, with the prior version and matching data-copy information. Settings renders Kept for going back only if `kept.previous_app` exists; it ignores `previous_package` and therefore falls through to "nothing yet", also hiding the retained data-copy information in this case. The success notice directs the user to Settings for the previous version.
- Consequence: the recovery information is false for a normal supported installation method, precisely when a user may need the retained package for manual recovery. This finding does not assert that the package/data was deleted, that automatic failed-update rollback is broken, or that a native recovery attempt failed.
- Countercheck: the Debian helper deliberately records `swapped` after root installs the admitted package, without inventing a previous app directory. Its source test `test_update_methods.py:278-285` covers successful commitment, and failed-update recovery has separate paths. This successful-update reporting defect is distinct from R22's blocked-state recovery trap. The missing app-directory field is expected; the renderer's assumption is the defect. `_kept()` currently returns the package path without checking its existence, so a correction must not equate an unchecked journal string with a freshly verified backup.
- Minimal correction recommendation: render recovery information according to the install method, showing the previous version and retained package/data copy when present, with a usable location and honest missing/unverified states. Preserve the package/checksum and existing manual-recovery policy; no new automatic downgrade mechanism is required.
- Test gap: focused searches found no `previous_package` fixture/assertion in the frontend tests. Add committed Debian recovery data with `previous_app: null`, a package path and data-copy details; assert that Settings describes it instead of "nothing yet". Cover a missing package without asserting it is verified. Native package/device recovery remains separately unverified.

### R45 — P2 — Periodic status refresh closes open model Details panels

- Exposure: **standalone Settings → Models**, while inspecting provenance, hashes, runtime facts or self-test history.
- Source: `frontend/app/app.js:3333-3364,3463-3540,3581-3619,5596-5637,6064-6067`; `frontend/app/test-models-card.cjs:645-650`.
- Trigger: open an installed model's native Details panel and leave it open to read its evidence. The next successful Settings refresh runs on the ten-second interval, or the user triggers another status refresh.
- Evidence: `loadStatus()` unconditionally calls `renderModelsCard` after the successful status/jobs reads. The renderer removes all model rows with `host.replaceChildren()`, creates new `<details>` elements and never copies their previous `open` state. Each replacement is therefore collapsed, regardless of whether the model or facts changed. Check controls inside those Details panels are removed with the old nodes too.
- Consequence: normal background polling interrupts inspection and hides the evidence/check controls the user opened; repeated refreshes repeatedly close the panel. This is an expanded-state loss independent of R42's Explorer keyboard-focus trigger. No loss of persisted check results or bypass of model admission is asserted, and native focus/assistive-technology behavior was not exercised.
- Countercheck: keeping critical model alerts outside Details is intentional and covered by the existing test. The Details element itself supplies keyboard interaction, but its native behavior cannot preserve state after the entire node is replaced. The static parent Details groups in the HTML are not the affected nodes.
- Minimal correction recommendation: reuse model rows or preserve and restore open state by stable origin-qualified model identity when refreshing facts. Keep current polling and critical alerts; do not conflate two engines' same-named models or steal focus from another control while restoring state.
- Test gap: the inspected assertion confirms that technical facts use a Details element and the alert remains visible while closed. It does not open a model's panel, refresh unchanged/changed data and assert that its state survives. Add that rerender regression, including same-named models from different origins. No DOM harness, browser or native check was run.

### Counterchecks, publication state and continuation

- `models.py:1053-1121` binds current self-test evidence to the observed digest and, when supplied, the per-scope settings fingerprint. Missing/changed fingerprints remain history. The inspected server inventory supplies current fingerprints. A generic "old self-test always remains current" finding is not retained.
- `profiles.py:397-413` keeps remote compatibility qualified/measured; `468-491` separately admits bounded local candidates. These helpers preserve distinct trust/evidence policies rather than imposing the remote measured-profile gate on every local model. Actual call-path compatibility and device acceptance are separate checks.
- `server.py:1151-1223` resolves model operations to origin-qualified keys, rejects ambiguous selection, persists disablement for new work and reports that Ollama owns its store. The inspected paths do not justify a cross-origin deletion or measurement-allowlist finding. External publisher metadata and all removal execution paths are not declared independently verified by this countercheck.
- The UI's temporary busy flag clears after the asynchronous download request returns, while backend download state supplies cancellation. A candidate claim that downloading always makes Cancel unreachable is rejected. Backend `cancel_install` is separate from cancellation of an in-progress download.
- Added three P2 findings, bringing the cumulative retained count to **44 (4 P1, 40 P2)**; R01 remains withdrawn/unresolved. Earlier findings retain their existing dispositions and were not all freshly source-reviewed this session.
- Fresh GitHub reads returned #88 at unchanged head `c9342439ca98eb4c89626b3262665ebc72a4003a` and isolated base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, open/draft/unmerged, `mergeable=false`, three commits and one changed file. #88's discussion still contains only the two earlier findings comments; #86's returned discussion is empty. No published independent verdict or duplicate of R43–R45 was returned. This does not establish another agent's private progress or validate these findings independently.
- **Local records only:** R31–R45 are fifteen findings beyond the 29 retained findings in #88's unchanged Session 06 report. No PR, comment, branch, commit or GitHub state was created/changed. The single existing review PR remains the publication vehicle; no additional PR is needed.
- Focused existing checks, **not run**, are `node --test frontend/app/test-update-control.cjs frontend/app/test-models-card.cjs` and `python3 -B -m unittest backend.coordinator.test_update_install desktop.test_update_methods`. Their current inspected assertions do not reproduce all three cases; the suggested regressions must be added under a later authorised implementation/check scope. Native UI and Ubuntu manual-recovery acceptance remain separate.
- Next eligible scope: remaining coordinator HTTP/status/self-test execution helpers, other Settings renderers and shared HTML/CSS accessibility, plus unresolved model/runtime and dependency provenance coverage. Whole-codebase coverage, independent validation and runtime/device/release acceptance remain incomplete.

Verification boundary: static source/test reads, read-only Git/GitHub inspection and local record checks only. No application fix, protected-doc change, test command, application import, model/native/browser/DOM execution, Docker build, generated fixture/payload, download, installer, device/host change, external message, new PR/task/chat or delegation.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only record checks confirmed Sessions 01–11 and R01–R45 once each, 44 retained findings excluding R01 (4 P1, 40 P2), unique current ledger entries, final newlines and no trailing whitespace in all three records. Git state reads show only the review directory and the two previously dirty ledgers, no staged changes, unchanged branch `aditya`, HEAD and source tree; application source is preserved.

## Session 12 — 31 October 2026 — Coordinator lifecycle and Settings continuation

The user said "alright continue", continuing the existing review-only audit. Baseline remains branch `aditya`, commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. The existing dirty report and two ledgers were preserved. Only these review records are changed; this message does not authorise application fixes, tests, protected-document edits or Git/GitHub writes.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Coordinator selection, self-tests and status | `server.py:557-887,969-985,1225-1360,3686-4129`; focused admission/residency and job-list callers | Read profile selection, task routing, self-test execution, current result binding, capability reporting, runtime/setup state, readiness and the complete status response. Prior helper coverage is carried forward rather than all re-reviewed. No runtime probe, device observation, inference or self-test was executed. Remaining coordinator worker/route/context helpers still need coverage reconciliation. |
| HTTP and request lifetime | `server.py:204-267,4130-4196,4330-4594,4620-4741,4742-4792`; `1504-1589`; `db.py:38-46` | Read activity counters, local origin/Host gates, body framing, static containment, selected GET/POST routes, errors, SSE stopping and listener threading; checked the submit serialization decorator. Complements prior route reads, not a fresh claim that every handler/callee is correct. No listener, HTTP request, crafted body or event stream was run. |
| Model removal and runtime leases | `server.py:269-345,378-427,3650-3684`; `provisioning.py:139-159,188-239,255-282,297-382`; `local_engine.py:165-220,285-347,408-428`; `engine.py:423-437,531-573`; `models.py:936-1052` | Traced remove confirmation to busy check, runtime unloading, registry deletion and files, against new stream admission and self-test activity. Read process-level stop guards and exact-byte checks. No process start/stop, registry write, filesystem deletion, concurrency harness or timing reproduction. |
| Setup recommendations and Settings diagnostics | `device.py:214-225`; `desktop/lifecycle.py:490-500`; `capacity.py:196-245`; `app.js:3036-3191,3430-3464,3641-4005,4674-4719,5119-5637,6062-6068` | Read Ollama/setup actions, category controls, model-check buttons, removal confirmation, capability cards, charts and Advanced readouts; traced free-space source and refresh. No browser/DOM execution or downloaded model. Diagnostics wording and other UI metadata still contain areas requiring later evidence/coverage, without a new broad correctness claim. |
| Panel styles and regression counterchecks | `app.js:5830-5927`; `app.css:538-597,1073-1143`; `overrides.css:254-274,313-337`; `refinix.css:1-105` plus selected panel/focus/hidden searches; `test_provisioning.py:359-385`; `test_model_runtime.py:636-719,1400-1458,1591-1618,2036-2067`; `test-control-centre.cjs:575-605` | Checked collapsed-panel visibility and existing single-engine/removal/category assertions. CSS searches are partial stylesheet coverage; no rendered layout, keyboard, screen-reader, native WebView, fake-engine or test execution. |

### R46 — P2 — Model removal does not exclude new streams until deletion finishes

- Exposure: **standalone Refinix-managed models**, when removal overlaps a new reply or an explicitly requested model self-test. Ollama's externally owned store is not the deletion target in this finding.
- Source: `frontend/app/app.js:4694-4708`; `backend/coordinator/server.py:332-337,378-381,1225-1282,1295-1344,1504-1589,4625-4635,4780`; `backend/coordinator/provisioning.py:319-352`; `backend/coordinator/local_engine.py:189-214,285-347,408-425`.
- Trigger: with no active work, start removing a managed model. After the removal's unload step finishes but before its install record/files are deleted, let a new request for the same model enter the runtime, acquire its stream lease and finish file verification/loading. Then let removal continue. An already-issued self-test request can supply this interleaving without requiring a persisted Chat job to exist before the initial busy check.
- Evidence: removal checks provisioning activity under its own lock, releases that lock, calls the active-job predicate, and later invokes `unload`. It then deletes the install record and directories without holding an exclusive runtime reservation. `unload` reads the current `_active` leases under `_turn` but releases that condition before stopping the engine, and never marks the model as being removed. `_enter` accepts new same-model leases without consulting removal. Thus even the valid path where unloading completed successfully does not exclude a new stream before deletion. The threaded listener and separate self-test handler allow overlapping operations; the writers activity tracker counts them but does not serialize them.
- Consequence: a new operation can start using bytes whose install record/files are being removed, or fail its load when deletion wins. If the new stream loads first, removal can finish while the runtime is again serving the model reported removed; on systems that keep open files mapped, the intended stop/resource release is no longer guaranteed. Filesystem handling differs by OS, and no particular Windows unlink result or live interruption was observed. No deletion of chats, documents or another model's files is asserted.
- Countercheck: existing active jobs cause `busy()` to refuse removal, and an already-held runtime lease causes `unload` to fail before registry deletion. Those are real protections; this is the gap for a **new** entrant after those observations. File integrity and profile identity are also checked before generation, but they do not reserve deletion ownership after a successful check. This is distinct from R39's failure to clean up a newly launched process after recording fails.
- Minimal correction recommendation: make removal an exclusive per-model lifecycle operation shared with stream admission. Prevent new/queued admissions before checking/draining current users, and retain that exclusion through unload, registry and file updates. Preserve existing refusal/cancellation policy and the failure path that keeps the install record when the engine cannot stop; do not fix this by bypassing active-stream or integrity checks.
- Test gap: `test_provisioning.py:364-379` tests ordinary deletion and a pre-existing busy flag; `test_model_runtime.py:1454-1458` tests a lease already held before unloading; `1603-1615` tests a failed stop. The inspected tests do not pause removal after unloading and attempt a new stream before deletion. Add that ordering regression, asserting either admission is refused until removal finishes or removal safely refuses/drains without deleting under the admitted stream. No concurrent operation or fake engine was executed here.

### R47 — P2 — Freeing disk space does not restore setup model-download controls

- Exposure: **standalone Settings → Overview model categories**, when disk space was insufficient at launch but is later freed on the data/model volume.
- Source: `backend/coordinator/device.py:219-224`; `desktop/lifecycle.py:499,660-665`; `backend/coordinator/server.py:582-591,4039-4045`; `backend/coordinator/capacity.py:224-243`; `frontend/app/app.js:3935-3947,3953-4005,5596-5637,6064-6067`; live planning check at `backend/coordinator/provisioning.py:188-211,222-239`.
- Trigger: launch with less free disk than a desired model plus the reserve. Free enough space, for example by removing a different managed model or another large file from the same volume, and press Refresh/Check again or wait for normal Settings polling.
- Evidence (startup-call description corrected in Session 15): `refresh_hardware` saves `device.hardware` facts, including free disk. Managed-engine configuration calls it directly; the developer/Ollama startup branch also calls it through `getattr`. Ordinary Settings status refresh and the model-removal handler do not call either path. Status repeatedly passes cached `disk_free_bytes` to `capacity.categories`, which calculates `disk_short`. The category renderer replaces the download button with "Not enough free disk space for this download now" whenever that flag is true. Refresh only reloads status; it does not obtain a new disk observation. In contrast, `Provisioner.plan` reads current filesystem free space and `start_download` applies its current-space/pending-download check.
- Consequence: the setup category keeps refusing a download after its actual storage prerequisite has been satisfied. Refreshing Settings does not clear it. The separate Browse/plan route or an application restart can obtain current planning/startup data, but those are workarounds for a misleading disabled setup control. This is not a claim that all model downloads are impossible or that the backend permits an unsafe out-of-space download.
- Countercheck: hardware guidance explicitly says its facts were read at startup; retaining stable hardware recommendations is reasonable. Startup/configuration can obtain new facts, so this is not a claim that hardware facts can never refresh in-process. Using volatile cached free space as an unconditional current blocker during ordinary Settings use is the defect. Pending download bytes are refreshed and counted, but do not repair a stale base free-space observation after unrelated space is freed. Real backend disk guards must remain.
- Minimal correction recommendation: use a current, lightweight free-space observation for the category gate, or defer that decision to the existing fresh planning check and show its reason. Keep stable hardware/tier facts cached and retain authoritative admission checks for space consumed between display and download. A full hardware/native-engine reprobe on every poll is unnecessary.
- Test gap: `test_model_runtime.py:2040-2066` tests static category inputs and pending bytes; `test-control-centre.cjs:575-605` tests rendering a supplied `disk_short` flag. Neither inspected case changes filesystem free space after startup and checks the next status/UI response. Add a small-to-sufficient free-space transition and verify that the control recovers while genuinely insufficient space remains refused. No disk filling, file removal, download or test execution was performed.

### Counterchecks, related scope and continuation

- Same-conversation submit is protected by `@db.serialized` at `server.py:1504`, covering its busy check and persisted job/message creation with `db.LOCK`. A candidate concurrent-submit claim based only on the method body, omitting that decorator, is rejected. This does not prove every multi-step lifecycle operation shares that lock.
- Self-tests use explicit workflow/decoder selection, bounded output, model locality/enabled checks, resource admission and a `finally` release. Managed generation also checks the profile's exact model/runtime identity and installed bytes. The new lifecycle race does not invalidate those independent source controls or demonstrate a sandbox/authority bypass.
- **R45 additional instance, no new ID:** `renderCategories` also discards each Show more expansion on the next successful status refresh: it replaces the category host, creates each extra list with `hidden = true` and resets `aria-expanded` to false (`app.js:3953-4005`). The existing category test only checks that the Show more button exists. The correction for R45 should preserve category expansion by category identity as well as model Details state by origin-qualified model identity. This extension is source-only and is not a separate finding-count increment.
- Collapsed navigation/rail panels apply `visibility: hidden` and disable pointer events in the inspected CSS (`app.css:579-592`); a generic claim that every collapsed panel remains visibly/tabbably active is not retained. Native focus behavior and full responsive/accessibility coverage remain unverified.
- Added two P2 findings, bringing the cumulative retained count to **46 (4 P1, 42 P2)**; R01 remains withdrawn/unresolved. Earlier findings retain their recorded dispositions; only the noted connected paths/counterchecks were revisited this session.
- **Local records only:** no Git/GitHub write, PR, branch, commit, comment or new task/chat was created. Seventeen local findings R31–R47 extend beyond the 29-finding Session 06 report last observed on #88 in Session 11. Remote metadata/discussions were not refreshed this session; no current independent verdict or remote-state change is inferred.
- Focused existing checks, **not run**, are `python3 -B -m unittest backend.coordinator.test_provisioning backend.coordinator.test_model_runtime` and `node --test frontend/app/test-control-centre.cjs frontend/app/test-models-card.cjs`. Current inspected assertions do not exercise the new interleavings/freshness transition or category expansion preservation; the described regressions need a later authorised implementation/check scope.
- Next eligible scope: remaining coordinator route/context/worker helpers and their coverage reconciliation, Code service remote helpers, shared contracts and platform filesystem boundaries, plus remaining HTML/CSS and model/runtime/dependency provenance coverage. Whole-codebase coverage, independent validation and runtime/device/package/release acceptance remain incomplete.

Verification boundary: static source/test reads, read-only Git inspection and local review-record checks only. No application fix, protected-doc change, application import, test command, model/runtime/native/browser/DOM execution, Docker build, synthetic concurrency/payload fixture, download, installer, host/device change, external message, Git/GitHub write, new PR/task/chat or delegation.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only record checks confirmed Sessions 01–12 and R01–R47 once each, 46 retained findings excluding R01 (4 P1, 42 P2), unique current ledger entries, final newlines and no trailing whitespace. Git status/diff/index/identity reads show only the review directory and the two previously dirty ledgers, no staged changes, and unchanged branch `aditya`, HEAD and source tree. Application source and protected docs are preserved.

## Session 13 — 31 October 2026 — Windows containment, shared contracts and context preview

The user said "continue", continuing the existing static full-codebase audit. Baseline remains branch `aditya`, commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. Existing dirty review records were preserved. Only the cumulative report and its two ledgers change. No test/native/runtime execution, application fix, protected-document edit or Git/GitHub write is authorised by this message.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Windows filesystem boundary | Complete `backend/coordinator/winfs.py:1-524`; `repo.py:123-143,325-393,410-438,480-508,640-708,736-859`; `code_service.py:145-167,327-375`; focused security filesystem/authority contract | Read native binding, access/share flags, reparse checks, directory traversal, descriptor adoption, reads, temp-file replacement, cleanup and root identity. No native API was called; no file, junction, rename or race was created/exercised. Historical Windows qualification is separate and does not establish this new interleaving. |
| Shared wire contract | Complete `backend/contracts/v1.py:1-717` and `backend/contracts/test_contracts.py:1-348` | Read strict parsing, profile/attempt identity, message/resource bounds, lifecycle transitions, worker/coordinator authority, approvals, evidence, framing, hashing and Redis names. These are source/test reads, not execution or proof of every caller's enforcement. General field/cross-record review does not certify dependencies or transport implementations. |
| Remaining listed Code-service ranges | `code_service.py:418-502,801-1030,1331-1357,1556-1565,1749-1759` | Complements the previously recorded ranges for output budgeting, remote generation/package dispatch, conversation binding, metrics checks, failure closure and mutation wrappers. Earlier ranges keep their prior evidence boundaries; the whole file was not freshly re-reviewed this session. No proposal, validation, remote call or canonical write was executed. |
| Coordinator routing and context | `server.py:2257-2299,3125-3258,1735-1768,1785-1828,1890-1927`; selected request-model-fit reads through 1883; `dispatch.py:527-620`; `runtime.py:71-84`; `admission.py:78-119`; `context.py:20-88` | Traced local/deferred route qualification, worker identity/contract failure, chosen profile budgets, widening, pre-execution selection and preview inputs. Worker execution is deferred for Beta; no remote health call or model execution occurred. Remaining worker/TLS/Redis and coordinator helper coverage still needs reconciliation. |
| UI/tests and external semantics | `app.js:389-590` plus focused context callers/searches; `test-composer.cjs:250-314`; `test_documents.py:1762-1797`; `test_model_runtime.py:190-214,724-768`; `test_repo_windows.py:1-22,44-164,232-249,536-602` plus focused test/qualifier searches; Microsoft's MS-FSA sharing algorithm and driver share-check documentation | Checked preview presentation, synthetic fixtures, native test boundaries and the load-bearing Windows API assumption against primary sources. No DOM harness, test, synthetic payload, native filesystem or application execution. External reading is semantic evidence, not an observed Windows result. |

### R48 — P1 — Zero-access directory handles do not pin Windows path components against replacement

- Exposure: **standalone Windows Code filesystem containment**, where a concurrent actor can rename/replace a directory inside the connected project. That actor needs mutation rights in the project; simply opening an unchanged untrusted file is not sufficient. Access remains bounded by the Refinix process's OS permissions, but must also stay within the project authorised to the tool.
- Source: `backend/coordinator/winfs.py:56-68,338-368,422-449,451-524`; `repo.py:129-139,432-438,480-495,738-818,844-859`; `code_service.py:154-167,340-358`; test assumptions at `test_repo_windows.py:75-80,238-243,539-543` and native cases at `568-602`.
- Trigger: begin an authorised read of `src/main.py`. After `pinned` opens/checks `src` but before `open_file` opens its child, rename that directory and put a junction at the original `src` name targeting a different directory accessible to Refinix. The connected root itself need not change. The subsequent full-path child open can resolve through the substituted intermediate junction while the held metadata handle still names the original directory.
- Evidence: all directory handles use `METADATA_ONLY = 0` and omit `FILE_SHARE_DELETE`. The source assumes that omission pins the directory name, then builds later opens/replaces/scans from its full path. Microsoft's [MS-FSA sharing algorithm, section 2.1.5.1.2.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fsa/8c0e3f4f-0729-49f4-a14d-7f7add593819) applies the conflicting-open checks only to existing opens granted data/execute/write/append/delete access. A zero-access existing handle does not meet that condition. The [driver sharing-check documentation](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-iochecklinkshareaccess) separately documents forcing checks for requests without read/write/delete access. **Deduction:** these user-mode zero-access directory handles do not supply the claimed rename exclusion. The downstream handle's reparse check sees the final ordinary file, not the substituted intermediate junction.
- Consequence: a selected relative project path can resolve to file contents outside that project. The same full-path directory assumption is used by the write path, so a substituted parent can also redirect an otherwise approved replacement when its existing-byte/identity checks are satisfied. The read case already breaks containment; no arbitrary unconditional overwrite or OS privilege escalation is asserted. Severity reflects the tool-authority boundary, not an observed leak or a demonstrated native exploit.
- Countercheck: reparse points already present when a directory/file is opened are correctly refused, and a final file opened with `GENERIC_READ` has a different sharing-access situation. Neither repairs an intermediate directory substituted after its zero-access check. The root-identity check examines the connected root and cannot detect this unchanged-root/subdirectory case. Keeping metadata handles alive, using extended paths and counting live fake handles do not establish effective rename exclusion. The POSIX descriptor-relative backend is not covered by this finding.
- Minimal correction recommendation: establish a Windows traversal/rename exclusion that is effective under the documented sharing rules, using a reviewed access mask that participates in those checks or a verified handle-relative design. Preserve ACL, privilege, reparse, hard-link, size and stale-content checks; fail closed when the required containment cannot be obtained. Merely removing the reparse checks or adding `FILE_SHARE_DELETE` is not a correction, and changing the access mask requires explicit review of backup/restore privilege behavior.
- Test gap: the portable fake asserts the share mask and tracks live handles but does not implement kernel sharing arbitration. One test explicitly enshrines zero desired access. The inspected native tests exercise ordinary operations and junctions present before traversal; they do not attempt to rename a directory while the purported pin is held or substitute a junction before the next child open. Add native synthetic regressions proving rename refusal for held ancestors, correct behavior after handles close, and no out-of-project read/write during substitution. No such check, junction, mutation or Windows API execution ran in this audit.

### R49 — P2 — The Chat context preview ignores the selected model's actual limits

- Exposure: **standalone Chat context indicator and its Details popover**, with a model whose profile differs from the legacy default or a request admitted with a widened window.
- Source: `backend/coordinator/server.py:2257-2299,1735-1753,1785-1821,1900-1926`; `runtime.py:71-77`; `admission.py:78-119`; `context.py:39-52`; `frontend/app/app.js:480-523,559-564`; route at `server.py:4532-4543`.
- Trigger: pin an installed compatible model with a declared 4096-token context, retain the standard 2048-token reply allowance, and type a plain draft whose estimated input fits the legacy 8192-token budget but exceeds that model's smaller input budget. For example, roughly 6000 ordinary characters is inside the HTTP draft limit and comfortably exposes that difference under the shared character estimator, without files, old history or a route race.
- Evidence: `context_estimate` always calls `context.select` with `runtime.NUM_CTX` (8192) and `runtime.NUM_PREDICT` (2048); it never resolves the selected model/profile. The request path obtains the route/profile and selects context using its `qualified_context_tokens` and `default_output_tokens`, refusing a newest message that does not fit. Candidate admission explicitly supports declared 4096-token models. The browser presents the preview budget as room for the current conversation and the popover value as Model window. Sharing the estimator does not make these different inputs agree.
- Consequence: the preview can say the draft fits and show an 8192-token model window while the pinned model refuses it, or understate history omissions under a smaller actual profile. Widening for a larger supported model can produce the opposite mismatch, with unnecessarily pessimistic omission/length guidance. Saved history is not deleted, and the runtime's actual bounds remain enforced. This finding does not claim that the browser disables Send based on this indicator or that every Auto decision can be guaranteed before resource admission.
- Countercheck: using a heuristic token estimate is intentional and labelled. This is a deterministic wrong profile/window input, not tokenizer approximation. Auto fallback and resource availability can change the eventual profile; a preview should name its model/profile assumptions and uncertainty. The existing persisted attempt selection describes what actually ran, but arrives after the user's pre-send guidance.
- Minimal correction recommendation: resolve a preview from the same model/profile/context-selection policy as the request, including its planned window and reply allowance where known. Report when routing/resource admission may change that preview; hide or qualify unavailable estimates rather than silently presenting legacy constants as the current model. Keep previews side-effect free: no model load, generation or reservation is required just to type.
- Test gap: `test_documents.py:1762-1797` explicitly asserts legacy constants and tests draft/history behavior; `test-composer.cjs:262-303` renders supplied estimates. Neither inspected case compares preview and request limits for a pinned smaller model or a widened larger one. `test_model_runtime.py:205-214,728-768` already has smaller/larger profile fixtures and routing checks that can support a focused parity regression. No preview/request, model or UI execution was performed here.

### Counterchecks, publication and continuation

- Contract objects forbid extra fields and coercion; node advertisements require profiles bound to advertised models and measured qualification; envelopes bind task/workflow and bounded resources/messages; worker events cannot declare coordinator decisions. Profile semantics, attempt errors/timestamps, approval decision times and SSE JSON framing have explicit source checks and existing assertions. No generic contract-authority bypass is retained from these reads. This is not certification of every producer/consumer or of unused future-workflow guards.
- `require_grounded_citations` has no inspected production caller; the search returned its definition and contract tests. Its documented lack of per-resource page bounds is a remaining contract limitation, not newly demonstrated acceptance of a fabricated citation by the current standalone Documents workflow. That workflow has separate source/page validation already covered in this audit.
- Remote Code generation packages bounded selected inputs, parses returned proposals against that selection on the coordinator and compares returned inference metrics to the requested profile/window/output/reasoning/decoder. Once submission is ambiguous it does not locally replay the same attempt. These retained/deferred paths are source evidence, not live worker validation or a new blanket endorsement of revocation/state handling.
- Added one P1 and one P2 finding, bringing the cumulative retained count to **48 (5 P1, 43 P2)**; R01 remains withdrawn/unresolved. Earlier finding dispositions are carried forward. The new P1 is specifically conditional Windows Code containment, not a cross-platform model, installer or sandbox escape claim.
- Fresh GitHub reads returned #88 unchanged at head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, open/draft/unmerged, `mergeable=false`, three commits and one changed file. Its discussion has only the two earlier findings comments; #86's returned discussion is empty. No independent verdict or published duplicate of R48–R49 was returned; another agent's private progress is unknown.
- **Local records only:** nineteen findings R31–R49 extend beyond #88's unchanged 29-finding Session 06 report. No Git/GitHub write, new PR, branch, commit, comment, external message, task/chat or delegation. The existing review PR remains the publication vehicle; no additional PR is needed.
- Focused existing checks, **not run**, are `python3 -B -m unittest backend.coordinator.test_repo_windows backend.contracts.test_contracts backend.coordinator.test_model_runtime` and `node --test frontend/app/test-composer.cjs`. On a non-Windows host, the real Windows cases in the first module are skipped; passing its portable fake cannot validate R48. The new directory-substitution and preview/profile regressions require later authorised checks and implementation scope; native/device evidence stays separate.
- Next eligible scope: remaining worker/Redis/TLS helpers and contract-call coverage, platform persistence/locking and native qualification assumptions, plus remaining HTML/CSS and dependency/model/runtime provenance coverage. Whole-codebase coverage, independent validation and runtime/device/package/release acceptance remain incomplete.

Verification boundary: static source/test reads, official upstream browsing, read-only Git/GitHub inspection and local review-record checks only. No application fix, protected-doc edit, test/application import, model/runtime/native/browser/DOM execution, synthetic payload/concurrency/junction fixture, build/download/installer, host/device change, Git/GitHub write, external message, new task/chat or delegation.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only record checks confirmed Sessions 01–13 and R01–R49 once each, 48 retained findings excluding R01 (5 P1, 43 P2), unique current ledger entries, final newlines and no trailing whitespace. Git status/diff/index/identity reads show only the review directory and two previously dirty ledgers, no staged changes, unchanged branch `aditya`, HEAD and source tree. Application source and protected docs are preserved.

## Session 14 — 31 October 2026 — Expanded worker, transport and persistence pass

The user said "continue" and "try performing a bit more", continuing the existing review-only audit with a larger coherent pass. Baseline remains branch `aditya`, commit `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. Existing dirty review records were preserved. Only this report and its two ledgers change; no application fix, protected-document edit, test/runtime execution or Git/GitHub write is authorised.

### Coverage added or deepened

| Area | Source inspected | Limits / remaining work |
| --- | --- | --- |
| Worker storage and execution | Complete `backend/worker/redis_client.py:1-344`, `dispatch.py:1-534`, `executor.py:1-482`, `jobspec.py:1-284`, `kube.py:1-233`, `runtime.py:1-200` | Completed or repeated full reads of command framing/parsing, receipts, replay, admission, cancellation, leases, reclaim, output, runtime streaming and Kubernetes Job construction/cleanup. No Redis, runtime, Kubernetes, network or synthetic-payload execution. Existing R09–R11 and R36–R38 are not counted again. |
| Coordinator transport and persistence | Complete `backend/coordinator/dispatch.py:1-620`, `pairing.py:1-189`, `ownership.py:1-160`, `recovery.py:1-362` | Read TLS pinning and credential order, submission ambiguity, event validation/reconnects, cancellation, workspace locks, recovery journals, copy/hash checks and resume/set-aside paths. Ten complete implementation files above total 3,408 lines; some were revisited from earlier sessions, so this is not a claim of 3,408 previously unread lines. No certificate handshake, lock race, crash or recovery was executed. |
| Connected API / Code / deployment paths | `server.py:1482-1504,3351-3526`; `code_service.py:493-523,973-1004`; `backend/worker/app.py:628-719,780-943`, selected receipt-resolution helpers; `deploy/k3s/10-redis.yaml:39-73`; lease constants in `contracts/v1.py:18-29` | Traced user cancellation through both coordinator consumers and worker Redis cancellation, and compared transport assumptions with the supplied deployment. These are focused reads, not a new whole-file claim for the large API/service modules. |
| Tests and platform persistence | Complete `backend/coordinator/test_windows_durability.py:1-62`; selected `test_ownership_admission.py:238-330`, `test_dispatch.py:130-162,460-483,618-664`, `test_remote_code.py:67-123`; worker executor fake/retention/lease cases and runtime fake/limit cases described below | Read existing assertions and fake behavior. Windows flush-handle regression, ownership exclusion and recovery checks are source evidence; no tests, application imports, filesystem mutation fixture or native call ran. |

### R50 — P2 — Approximate stream trimming hides newer admitted records from fixed-size reads

- Exposure: **deferred worker receipt lookup, active-count accounting and event replay**, with enough records retained to exceed the nominal stream cap. This can occur during normal traffic inside the retention window, without a process restart or Redis outage.
- Source: `backend/worker/dispatch.py:63-68,323-406,500-511`; `redis_client.py:216-223,267-272`; `backend/contracts/v1.py:25-27`; worker receipt resolution and polling/cancellation at `app.py:737-750,822-824,861-869,928-929`.
- Trigger: after earlier jobs finish, admit another small-envelope job when approximate dispatch trimming leaves more than 128 entries. The new entry is beyond the oldest 128 records. Similarly, approximate event trimming can retain more than 2048 entries and leave a new terminal record beyond the oldest 2048.
- Evidence: the enqueue Lua script and event writer use `XADD MAXLEN ~`, but `find_attempt`, `active_attempts` and `_stored_events` issue one forward `XRANGE ... COUNT` equal to the nominal cap. The default range begins at the oldest entry; sorting the returned subset cannot recover records omitted by that read. [Redis documents approximate XADD trimming](https://redis.io/docs/latest/commands/xadd/) as permitting a stream longer than the threshold. Whether a particular append leaves excess entries depends on stream-node boundaries; this is not a claim that every 129th append fails.
- Consequence: an accepted newest attempt can return 404 to poll, stream or cancel while its receipt/envelope still exists and its executor can run. The active count can omit it. A stored terminal event can also be missed, leaving an apparently active attempt and incomplete replay. The separate coordinator event-count guard still applies; this finding does not certify all long-stream behavior once trimming is corrected.
- Countercheck: Redis growth remains approximately bounded. R09 concerns terminal-log expiry and stale capacity; R10 concerns reused execution sequence numbers; R11 concerns capacity before receipt replay. This is a different read/write bound mismatch while records still exist. The fake in `test_executor.py:101-109` trims exactly, and its retention assertion at `570-576` therefore cannot expose it.
- Minimal correction recommendation: make persisted-record lookup and retention guarantees agree. Use exact trimming only if it preserves admitted active work and the required replay window; otherwise use a coherent bounded index/pagination policy that can find every retained admitted attempt and its latest state. A missing lookup must not justify local replay of ambiguously accepted work. Add cases with more retained entries than the nominal cap and a newest accepted/terminal record outside the first page.

### R51 — P2 — Remote Code cancellation never sends the worker cancellation request

- Exposure: **deferred remote Code generation and validation** after the worker accepts a job. This is separate from R06's quit/update shutdown path: it concerns the explicit Code Cancel action.
- Source: `backend/coordinator/code_service.py:503-509,980-1004`; `dispatch.py:437-445,531-541`; worker cancel route `backend/worker/app.py:913-943`; executor cancellation polling at `backend/worker/executor.py:249-272`.
- Trigger: start remote Code work, press Cancel, and let the worker stream produce another record so the local cancellation callback is evaluated. No transport silence is required for this finding.
- Evidence: Code cancellation sets its local event; `_remote_step` passes only a boolean callback to `dispatch.consume`. The consumer returns a local cancelled outcome but does not call `WorkerClient.cancel`. There is no worker-cancel call in the inspected Code service. The worker API's authenticated DELETE is the path that sets the Redis cancellation key and purges the attempt's staged input package. Chat supplies an explicit DELETE callback at `server.py:3468-3480`; Code does not.
- Consequence: the coordinator can record the Code attempt as cancelled while worker inference or validation continues until its own bound, occupying capacity and retaining staged inputs beyond the user's cancellation. This does not authorize a canonical write, imply unlimited execution or establish that the worker has stopped.
- Countercheck: closing or ceasing consumption of an event stream does not set the worker's cancellation key. The remote endpoint and executor polling already exist; the gap is the Code caller's wiring. The quiet-read issue in R52 can further delay detection but is unnecessary to trigger this missing request.
- Minimal correction recommendation: bind Code cancellation to the authenticated job/attempt cancellation request as well as its local flag, including defined failure handling and package cleanup semantics. Distinguish requesting cancellation from confirmation that remote execution stopped; preserve identity failures and no-replay behavior after acceptance.
- Test gap: the remote Code fake's `cancel` at `test_remote_code.py:120-121` merely returns true; the inspected cases do not assert a DELETE for explicit cancellation. Add generation and validation cases checking the exact job/attempt request and worker-side flag/cleanup without requiring a live model or cluster.

### R52 — P2 — Quiet worker streams delay Chat cancellation and can report it as worker loss

- Exposure: **deferred remote Chat cancellation**, with a connected worker that has emitted queued/running events and then produces no event data for a while. The shared consumer also affects Code's local cancellation timing, independently of R51's missing DELETE.
- Source: `backend/coordinator/server.py:1485-1497,3468-3480`; `dispatch.py:42-43,411-435,531-541,579-603`; `backend/worker/app.py:63-65,874-906`.
- Trigger: cancel during a quiet generation interval, such as model loading or prompt processing. If the stream closes cleanly before its next data record, the consumer reaches its post-stream cancellation check instead of the per-record branch.
- Evidence: the UI cancellation request sets local state. The callback that sends `client.cancel` is invoked only after `client.stream` yields a data record or at a clean stream boundary; iteration blocks waiting for a complete HTTP line. The supplied worker waits without heartbeat frames and has a 90-second source-defined idle limit. At clean EOF the callback can send DELETE and return true, but the consumer merely breaks; it does not set a cancelled outcome. Queued/running then becomes interrupted with `worker_lost`. A read exception can likewise pass through reconnect handling without checking cancellation first.
- Consequence: a user cancellation waits on data/EOF before reaching the worker, and a clean quiet-stream close can show the wrong failure reason. Actual execution remains subject to its own deadlines and lease checks; neither an infinite hang nor an observed 90-second delay is asserted. A next record arriving promptly avoids the EOF misclassification but still makes cancellation depend on output.
- Countercheck: the Chat callback does contain a real worker DELETE, unlike Code. The callback's existence does not make it run during a blocked read. Transport timeouts are failure bounds, not periodic cancellation checks. A cancellation delay shorter than lease expiry already demonstrates this gap; R55 is not a prerequisite.
- Minimal correction recommendation: allow cancellation/control progress independently of event production, with bounded transport reads and a way to close/abort the outstanding read. Preserve cancellation state consistently across data, EOF and transport-error races; preserve receipt ambiguity and never silently rerun accepted work locally.
- Test gap: `test_dispatch.py:130-162` yields immediate in-memory records; the cancellation case at `477-482` starts with cancellation already true and asserts the local outcome rather than delayed DELETE delivery. Add quiet-reader and cancel-at-EOF cases with a bounded fake transport, verifying both worker request and final reason. No quiet-stream experiment ran here.

### R53 — P2 — Worker SSE size validation happens after an unbounded line read

- Exposure: **coordinator memory handling of a paired worker's HTTP event stream**. A malformed or compromised authenticated peer is required; this is not unpaired network access or a TLS bypass.
- Source: `backend/coordinator/dispatch.py:42-43,411-435`, especially `427-431`; payload validation at `605-620`. Related bounded-after-read patterns occur in `backend/worker/runtime.py:141-154` and are not counted as an additional finding.
- Trigger: the paired worker sends one very large HTTP body line, or a growing body without a newline, instead of a bounded SSE record. It need not send valid event JSON or a `data:` prefix.
- Evidence: `for line in response` obtains the entire line before `len(line) > MAX_SSE_LINE` is checked. HTTP response iteration uses a line reader without the application's 16,384-byte cap. [CPython's HTTPResponse implementation](https://raw.githubusercontent.com/python/cpython/v3.12.12/Lib/http/client.py) and [the documented readline size parameter](https://docs.python.org/3/library/io.html#io.IOBase.readline) support that distinction. The cited Python revision is an upstream reference, not a claim that the repository pins Python 3.12.12. JSON validation and the later accepted-event count occur after this allocation.
- Consequence: a peer can make the coordinator retain substantially more memory than the advertised per-line/event cap before rejecting it, potentially interrupting desktop work. The source socket timeout is not an aggregate byte budget. No oversized response, memory exhaustion or exploit was executed.
- Countercheck: certificate pinning, relationship authentication, event identity/state checks and normal short-response bounds remain useful. They do not replace bounding reads of authenticated but untrusted response bodies. The same issue applies before distinguishing SSE comments or payload records.
- Minimal correction recommendation: cap each read before allocation, using a bounded line/chunk reader and explicit overflow handling, plus appropriate overall time/byte limits. Account separately for framing and payload bytes; retain identity/schema validation and close the connection on overflow. For the related runtime HTTP error path, request only the bounded diagnostic bytes rather than slicing after a whole-body read.
- Test gap: inspected transport fakes return prepared records and do not exercise a fragmented oversized or unterminated HTTP line. A focused bounded-reader regression should verify early refusal and closure without first constructing/reading an unlimited response.

### R54 — P2 — Redis reply limits do not bound the complete parsed reply

- Exposure: **deferred worker's custom RESP2 client**, including queue and executor processes. The immediate peer is configured Redis; a crafted/malformed reply or sufficiently large legitimate aggregate response is the trigger, not arbitrary unauthenticated Internet input.
- Source: `backend/worker/redis_client.py:16-20,27-29,116-171`, including the explicit complete-reply bound in the module contract, consumed buffer at `140-143` and recursive array construction at `164-171`.
- Trigger: receive an array containing multiple bulk strings whose total exceeds 8 MiB while each item and each unread-buffer fill remains below 8 MiB. An analytical example is sixteen 1 MiB bulk strings delivered in normal socket-sized fragments; it stays below the item-count and depth caps. No such reply was created or executed here.
- Evidence: `MAX_REPLY_BYTES` bounds the currently unread `_buffer` and each individual bulk-string length. Consumed bytes are removed from that buffer, but the array comprehension keeps each parsed child in memory. No cumulative byte budget follows the recursive parse of one top-level reply. The 100,000-item cap and depth cap are separate finite limits and can still permit a vastly larger retained reply than 8 MiB.
- Consequence: a complete parsed reply can exceed the intended memory boundary before higher-level XRANGE/field validation, with potential worker/API memory exhaustion. Large legitimate stream reads can encounter this aggregate gap too. This is a resource-bound failure, not an OS escape or evidence of data exfiltration.
- Countercheck: Redis authentication, deployment network policy and single-bulk/depth/item caps reduce exposure. They do not enforce the stated complete-reply byte bound. R53 concerns a different HTTP reader/process boundary and is not a duplicate of this recursive RESP accounting issue.
- Minimal correction recommendation: maintain a cumulative encoded/retained-byte budget across one top-level reply, including nested children, and refuse/drop the connection before exceeding it. Reset the budget per command, retain error semantics and the rule against silently retrying potentially committed writes, and choose an intentional policy for legitimate aggregate responses.
- Test gap: the inspected executor/dispatch tests use a high-level FakeRedis surface rather than the RESP reader. Add fragmented, in-memory parser cases for aggregate overflow, nesting, a valid bounded reply and connection cleanup. These are recommendations for later authorised checks; no parser fixture or test ran in this audit.

### R55 — P2 — Silent model startup lets a healthy executor's own lease expire

- Exposure: **deferred worker Chat and Code generation** using the local model runtime. The Kubernetes validation loop has different polling and is not the trigger asserted here.
- Source: `backend/contracts/v1.py:22-24`; `backend/worker/dispatch.py:448-475`; `executor.py:245-272,345-364`; `runtime.py:117-141,153-166`.
- Trigger: a qualified healthy model takes longer than the 30-second lease to return its next complete runtime JSON line, while remaining within the admitted job/runtime deadline. A cold load or long prompt evaluation can satisfy that condition even with only one executor and no actual competing takeover.
- Evidence: the executor renews its owner-checked lease inside `should_cancel`; its generation path delegates that callback to `runtime.stream_chat`. The runtime resolves/probes the profile, opens the request and blocks iterating response lines before invoking the callback. There is no independent lease-renewal loop during that wait. When output eventually arrives after the key expires, `heartbeat` finds no matching owner and returns false; the callback treats that as cancellation. A longer job deadline does not extend the shorter Redis lease.
- Consequence: valid work can cancel itself on its first delayed output despite a still-valid runtime budget. A second executor may also reclaim an expired pending attempt; R10 separately covers the unsafe event sequencing of a recovered generation, and is not needed for this single-executor failure.
- Countercheck: atomic owner verification and stopping on a genuinely lost lease are correct protections and must stay. Existing expiry/replaced-owner tests at `test_executor.py:675-725` and manual-heartbeat cases do not establish renewal while a runtime read is quiet. In particular, `test_executor.py:941-965` manually renews each ten-second fake-clock step; its comment asserting that a real executor heartbeats periodically is not evidence of a production timer. `test_worker_runtime.py:37-41` yields immediate prepared lines.
- Minimal correction recommendation: maintain lease/deadline/cancellation control independently of runtime output, with bounded abortable I/O and prompt shutdown on owner loss. Reuse suitable existing cancellation-watch patterns without importing coordinator ownership into the worker. Merely increasing the TTL or accepting a missing lease weakens the protection and does not establish progress for longer valid jobs.
- Test gap: use a controlled silent runtime reader and clock to verify renewal beyond one lease period, successful continuation when still owner, and prompt cancellation after owner loss or a deadline. No clock advancement, lease expiry, model loading or runtime call was executed here.

### Counterchecks, publication and continuation

- Read source retains pinned TLS identity checks before sending bearer credentials, owner-checked lease renewal/release, conservative submission ambiguity handling and coordinator validation of event authority/attempt identity. These do not repair the specific timing/read-bound gaps above; they also do not amount to an observed TLS/network qualification.
- Workspace ownership uses a canonical path and held lock. Recovery copies/hash-checks the database and related files, validates the journal on resume and blocks inconsistent recovery state. The Windows durability regression specifically models why flush handles need write access; it does not establish native crash durability or revalidate R48. No additional generic workspace corruption finding was promoted from these reads.
- Added **six P2 findings**, bringing the cumulative retained total to **54 (5 P1, 49 P2)**; R01 remains withdrawn/unresolved. Every new finding is in deferred mesh functionality disabled in packaged Beta. Prior dispositions remain as recorded; neither the larger source pass nor upstream documentation is an executed reproduction.
- Fresh GitHub reads returned #88 unchanged at head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, open/draft/unmerged, `mergeable=false`, three commits and one changed file. Its two returned discussion comments are the earlier Session 05/06 findings posts; #86's returned discussion is empty. No independent verdict was returned, and private reviewer progress remains unknown.
- **Local records only:** twenty-five findings R31–R55 extend beyond the 29-finding Session 06 report published on #88. This audit has one review PR; no new PR, commit, branch, comment, task/chat, external message or Git/GitHub write was made. Updating the published report requires explicit current-message Git/GitHub permission.
- Focused existing checks, **not run**, are `python3 -B -m unittest backend.worker.test_executor backend.worker.test_worker_runtime backend.coordinator.test_dispatch backend.coordinator.test_remote_code backend.coordinator.test_ownership_admission backend.coordinator.test_windows_durability`. Existing fakes do not cover all six new triggers; future focused regressions need authorised implementation/check scope. Passing existing tests alone would not disprove these findings or establish native/device acceptance.
- Next eligible scope: reconcile remaining source/test coverage in worker API/packaging and coordinator helpers, complete remaining HTML/CSS review, and inspect model/runtime/dependency provenance and release-boundary callers. Whole-codebase coverage, independent finding validation and runtime/device/package/release acceptance remain incomplete.

Verification boundary: static source/test reads, primary upstream documentation/source browsing, read-only Git/GitHub inspection and local review-record checks only. No source fix, protected-doc edit, test/application import, model/runtime/native/browser/DOM execution, Redis/Kubernetes interaction, synthetic payload/stream/concurrency/crash fixture, build/download/installer, host/device change, Git/GitHub write, external message, new task/chat or delegation.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only record checks confirmed Sessions 01–14 and R01–R55 once each, 54 retained findings excluding R01 (5 P1, 49 P2), unique new ledger entries, final newlines and no trailing whitespace. Git status/diff/index/identity reads show only the review directory and two previously dirty ledgers, no staged changes, unchanged branch `aditya`, HEAD and source tree. Application source and protected docs are preserved.

## Session 15 — 31 October 2026 — Re-review all findings recorded today

The user requested "re review all your reviews you did today". The date boundary is the workspace's 31 October 2026 local date: Sessions 11–14, R43–R55, including R45's category-expansion extension. This pass challenges every one of those thirteen findings against source, connected callers, counterchecks, priority and duplicate boundaries. It does not freshly revalidate older R02–R42, repeat every earlier coverage read, or turn same-agent re-review into an independent verdict. Baseline remains `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`.

### Finding-by-finding disposition

| Finding | Disposition | Re-review evidence and strongest countercheck |
| --- | --- | --- |
| R43 — older staged update hides newer download | Retain P2 | Re-read `app.js:4192-4237,4259-4300,4501-4527` and `updates.py:801-834,1086-1117,1372-1402`. A successful new check replaces the offer but preserves the verified old download; both UI actions and click guard treat any verified download as matching. Backend reuse checks version/target and allows replacement. An older authentic install remains valid; this is an inaccessible newer-download action, not an authenticity bypass. |
| R44 — Ubuntu recovery copy omitted | Retain P2 | Re-read `install_methods.py:358-381`, `shell.py:775-786`, `update_apply.py:444-468,1236-1268`, `updates.py:747-768`, `app.js:4344-4347,4458-4465` and the manual recovery contract. Successful cleanup accepts a recovery package without a previous app directory; `_kept` returns it, but Settings gates all retained-copy information on `previous_app`. Missing UI reporting does not establish lost backup bytes or failed automatic rollback. |
| R45 — model/category expansion reset | Retain P2; one ID | Re-read model row construction/replacement, `renderCategories`, `loadStatus`, the Overview call and the ten-second Settings timer (`app.js:3463-3540,3581-3619,3838,3953-4005,5596-5637,6064-6067`). New model Details have no restored open state; new category extra lists start hidden. Both are the recorded Settings expansion-loss issue, not two count increments. Existing critical-alert and Show more tests do not preserve expansion across a refresh. |
| R46 — removal admits a new stream before deletion | Retain P2 | Re-read `provisioning.py:319-352`, `local_engine.py:189-214,285-347,408-425`, self-test admission/generation and threaded API dispatch. Busy checks and an already-held lease correctly refuse removal. They do not fence a new self-test/stream entering after successful unload and before registry/file deletion; the writers tracker counts activity without serialising it. No particular Windows deletion/mapping result is assumed. |
| R47 — stale free-space download gate | Retain P2; correct wording | A focused refresh-call search found the developer/Ollama startup hook at `lifecycle.py:660-665` in addition to managed configuration at `499`. The finding now acknowledges both. Re-read `server.py:582-591,4039-4045`, `capacity.py:224-243`, `provisioning.py:188-211` and category/removal/refresh UI callers: ordinary polling/removal still supplies cached free space, while planning obtains current disk facts. A configuration/startup refresh can repair the cache; ordinary Refresh does not. |
| R48 — ineffective Windows directory-name pin | Retain P1; native result unverified | Re-read zero-access/share flags, `_directory`, pinned traversal and full-path child reads/replacement (`winfs.py:56-68,338-368,410-524`; `repo.py:480-495,738-780`) plus fake/native test boundaries. Rechecked Microsoft's sharing algorithm and force-check documentation. Holding checked metadata handles does not provide the assumed share exclusion; no final resolved-path check repairs a substituted intermediate component. An attacker needs concurrent directory-mutation rights; this is not a static-junction-only, POSIX or privilege-escalation claim. |
| R49 — context preview uses legacy profile limits | Retain P2 | Re-read `server.py:2257-2299,1735-1753,1785-1821,1890-1927`, `context.py:20-88`, candidate admission and frontend context rendering. A 4096-token profile with 2048 reply tokens has a smaller input budget than the fixed 8192/2048 preview, under the very same estimator. Widening can reverse the error. The existing preview test explicitly asserts constants, so it is not a profile-parity counterexample. No actual tokenizer accuracy or routing certainty is inferred. |
| R50 — approximate trim versus first-page reads | Retain P2 | Re-read enqueue/event XADD and lookup/state XRANGE (`worker/dispatch.py:63-68,323-406,500-511`; `redis_client.py:216-223,267-272`) and Redis's documented `~` semantics. The trigger requires actual retention above the nominal cap; no claim that every 129th append fails. Exact trimming in the fake masks the mismatch. This concerns still-present records, unlike R09 expiry, R10 repeated execution sequences or R11 receipt admission order. |
| R51 — Code cancel omits remote DELETE | Retain P2 | Re-read the UI/API cancel route, `code_service.py:503-509,952-1004`, `dispatch.consume` and worker DELETE/Redis flag/package cleanup. Code's callback only returns a boolean; Chat explicitly invokes the worker client. Returning a local cancelled outcome or closing event consumption does not signal the worker. This path is defective even if events arrive promptly; R52 is not needed. |
| R52 — cancellation waits for stream data / wrong EOF reason | Retain P2 | Re-read `request_cancel`, Chat's cancellation callback, `WorkerClient.stream`, the complete consumer and worker stream loop. No independent control path runs while reading a quiet line. With reconnects remaining, cancellation at clean EOF can send DELETE but merely breaks, leaving queued/running to become interrupted/worker_lost; `_run_remote` persists that outcome without overriding it from the local flag. The existing test checks cancellation already true on immediate data, not an actual DELETE during silence. |
| R53 — SSE cap after line allocation | Retain P2; authenticated-peer condition | Re-read the HTTP reader and rechecked upstream `HTTPResponse.readline(limit=-1)`. Body Content-Length can bound the response's own remaining length but does not impose Refinix's 16,384-byte line bound; chunked/no-newline bodies are also relevant. Schema/event-count checks occur later. Pinning/authentication still apply, so no unpaired attack or observed memory exhaustion is claimed. |
| R54 — RESP aggregate reply not bounded | Retain P2; internal-Redis condition | Re-read the module's explicit complete-reply bound and parser (`redis_client.py:16-20,27-29,116-171`). Array children leave the unread buffer but remain in the returned list; per-bulk, count and depth checks do not compose into the declared 8 MiB reply cap. The supplied Redis deployment's 256 MB no-eviction limit limits the server, not one client's reply to 8 MiB. No credential bypass, infinite allocation or executed payload is claimed. |
| R55 — quiet generation loses its lease | Retain P2 | Re-read the 30-second lease, owner-checked heartbeat, executor callback and runtime's blocking request/JSON-line loop. There is no independent per-attempt heartbeat during silent generation. First output after expiry can therefore cancel valid work with one executor; no takeover is required. The recovery test manually renews the lease every fake-clock step and assumes production progress in a comment; it does not exercise that progress. Genuine owner-loss refusal must stay. |

### Corrections, duplicate review and evidence limits

- **One wording correction:** R47 previously described only the directly inspected startup call. The live source also has a dynamic developer/Ollama startup call. Its source references, evidence and countercheck now include that path and explicitly allow startup/configuration refresh. The blocked Settings transition remains reachable after startup, so this does not withdraw the finding or change its P2 priority.
- **Two evidence clarifications:** R54 now cites the module's explicit promise to reject an over-limit complete reply, rather than relying only on the constant's name. R55 now points out the manual heartbeat in the recovery test and separates its production-behavior comment from observed source behavior. Neither changes the trigger, priority or count.
- **No duplicate inflation:** R45's model Details and category expansion remain one finding. R51 is a missing remote cancellation action; R52 is output-dependent delivery/state handling even where that action exists. R55 concerns worker lease maintenance and remains after fixing coordinator cancellation. R53 and R54 are independent HTTP and RESP readers/process boundaries. Existing R06/R09–R11/R17/R22/R39/R42 were considered only for overlap, not freshly re-reviewed in full.
- **Primary semantics refreshed:** Microsoft's [sharing-check algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fsa/8c0e3f4f-0729-49f4-a14d-7f7add593819) and [driver force-check flag](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-iochecklinkshareaccess), [Redis approximate XADD trimming](https://redis.io/docs/latest/commands/xadd/) and [CPython HTTPResponse source](https://raw.githubusercontent.com/python/cpython/v3.12.12/Lib/http/client.py) still support the deductions attributed to them. They do not establish native Windows behavior on the target device, actual Redis stream-node boundaries, production delay frequency or measured memory exhaustion.
- Re-read the existing update state fixtures, Ubuntu commitment test, Settings Details/category assertions, model removal/busy/stop-failure cases, context-preview constants, executor trimming/lease tests and immediate-response fakes. None of the inspected assertions exercises the specific missing combination/interleaving/blocked-read boundary needed to contradict the retained findings. This is a source assessment of those assertions, not a claim that tests passed or that every repository test was freshly read.
- **Disposition:** all thirteen findings from today remain, **one P1 and twelve P2**, comprising seven standalone findings and six deferred-mesh findings. No new IDs, withdrawals, merges or priority changes. Cumulative count remains **54 retained (5 P1, 49 P2)**; R01 stays withdrawn/unresolved. The findings have varying evidence strength: R48 remains a conditional semantic/native-boundary deduction, and the concurrency, silent-I/O and resource findings still need authorised targeted reproductions. Same-agent re-review does not replace independent review or acceptance evidence.
- Only this report and the two ledgers are changed. Existing dirty records are preserved; application source, protected docs and the index remain untouched. No GitHub reads were needed in this pass; Session 14 remains the last recorded remote observation, not a new Session 15 freshness claim. No PR, comment, external message, branch, commit or Git/GitHub write was made.
- Whole-codebase coverage and independent/runtime/device/package/release acceptance remain incomplete. The next coherent audit continuation is the previously recorded remaining coverage; implementation and focused regression execution need their own authorised scope.

Verification boundary: source/test inspection, official upstream semantic reading, allowed read-only Git operations and review-record checks only. No application import, test command, native/browser/DOM/model/runtime call, Redis/Kubernetes interaction, synthetic payload/concurrency/clock/junction/crash fixture, build/download/installer, device/host change, protected-doc edit, Git/GitHub write, new task/chat or delegation.

Record verification observed: tracked-record `git diff --check` passed; the untracked report produced no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only record checks confirmed thirteen unique re-review rows R43–R55 (1 P1, 12 P2), Sessions 01–15 and R01–R55 once each, 54 retained findings excluding R01 (5 P1, 49 P2), unique new ledger entries, final newlines and no trailing whitespace. Git status/diff/index/identity reads show only the review directory and two previously dirty ledgers, no staged changes and unchanged branch/HEAD/source tree. Application source and protected docs remain preserved.

## Session 16 — 3–4 November 2026 — Delegated remaining coverage, validation and PR consolidation

The user requested a long, accurate continuation of the remaining codebase review, explicitly requested subagents reviewing chunks under parent orchestration and asked the parent to handle the PR. The user then approved focused offline tests, with models, downloads, installers, native/device actions and host changes excluded, and said "continue" on 4 November. This changes the earlier no-delegation/no-test boundary for this session only; review remains separate from fixes. No new user-owned chat, source patch, protected-doc edit, branch, commit, push or merge is part of this work. Baseline remains branch `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`, source tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`; pre-existing dirty review records are preserved.

### Review allocation and coverage

| Chunk | Coverage completed or reconciled | Evidence limits |
| --- | --- | --- |
| Frontend production surfaces | Complete `frontend/app/index.html:1-287`, `code.html:1-289`, `markdown.js:1-333`; all CSS rules/declarations in `app.css:1-1523`, `overrides.css:1-522`, `refinix.css:1-2379`; remaining `app.js:256-365,646-716,759-1189,1400-1479,1681-1734,2159-2249,2376-2414,2711-2729,2916-3035,3192-3303,3633-3640,4722-5118,6076-6079,6311-6329,6516-6556`, plus connected search/viewer/refresh paths | Original line numbers were preserved; long CSS comments were selectively suppressed, so this is complete rule/declaration coverage rather than a claim every comment was freshly read. Fixture JS and shipping-status references were inspected; fixture HTML/JS are excluded by packaging and `frontend/design` is reference material. No real browser, WebView or assistive-technology check. |
| Coordinator helper and PDF/OCR paths | Complete `observer.py:1-197`, `device.py:1-253`, `identity.py:1-168`, `proof.py:1-332`, `policy.py:1-197`, `paths.py:1-486`, `build_info.py:1-58`, `sandbox_probe.py:1-120`, `check_runtime_context.py:1-65`, coordinator `__main__.py:1-28`, `ocr.py:1-593`, `pdfrender.py:1-660`, `release.py:1-204`, contracts `__main__.py:1-7`; connected `server.py:4168-4476,4490-4564,4740-4842` and document/job callers | Fourteen complete implementation modules total 3,368 lines, including rereads/reconciliation. Earlier sessions already covered selected routes and closed the `db.py` gaps; they are not relabelled previously unread. Library metadata/bindings were read as text. No native PDFium/Quartz execution or OCR/model call. |
| Worker/API and host boundary | Complete `backend/worker/app.py:1-943`, `codegen.py:1-120`, `pairing_cli.py:1-115`, `deploy/k3s/host/aegisforge-guard.sh:1-276`, eight related host units/drop-ins (131 lines) and deferred `scripts/qualify-ocr-worker.ps1:1-45`; package/executor/route/deployment callers | 1,630 implementation/configuration lines, including rereads. Source confirms retained/deferred trust boundaries; no deployment, iptables/systemd operation, real Redis/Kubernetes call or remote-device check. |
| Runtime/evidence and release connections | Complete `scripts/engine_parity.py:1-512`, `od03_runtime_comparison.py:1-437`, `image-digests.py:1-129`; `measure_performance.py:1-116,143-264` with middle document-measurement ranges partial; remaining `qualify_update_journey.py:1-173,213-242,324-328`; full `.github/actions/refinix-python/action.yml`, `refinix-apt/action.yml` and `install.sh`, `dependabot.yml`, workflows `package.yml`, `pr-flow-guard.yml`, `verify-public.yml`, and the three distribution workflow templates | These are source reads, not execution of a benchmark, publisher, native package journey or workflow. Selected `build-site.sh`, hook/protection scripts and brand generation were also read; interrupted/truncated output is not counted as full coverage. Distribution templates require owner-supplied setup, not assumed deployed state. |
| Desktop startup bridge and upstream pins | Connected `desktop/lifecycle.py:337-411,478-499,632-665`, `server.py:3884-3905`, shell import/native-bridge ranges and desktop fake tests; five engine-lane pins compared with upstream release metadata, release commit/date and tagged licence | The frontend agent's desktop follow-up ended at a usage limit before its final coverage inventory; only identifiable completed ranges/results are claimed here. The new Ollama launch path was independently read and characterized by the parent. Native shell/lifecycle whole-file coverage is not inferred from that interrupted report. Engine metadata matched on 3 November; no archive was downloaded or binary qualified. |

### R56 — P2 — Concurrent document jobs enter PDFium without its required global exclusion

- Exposure: **standalone PDF text extraction/rendering** through the preferred bundled PDFium backend, with jobs in different conversations.
- Source: `backend/coordinator/pdfrender.py:250-305,308-349,610-658`; `documents.py:525-536,584-620`; `docflow.py:150-178`; `server.py:1504-1514,1588-1594,1639-1650,1681-1682,1987-2002,2635-2641`; pin `backend/requirements-render.lock:24`.
- Trigger: start Search Documents on text-layer PDFs in two different conversations. Submission excludes concurrent jobs only within one conversation; both jobs can then execute PDF extraction on background threads. Search is model-free, so an inference reservation is not required before those reads.
- Evidence: document open/page/text/render/close operations have no common PDFium lock. `db.serialized` covers admission and database operations, not the subsequent extraction; `Activity.hold` counts active work without serialising its body. [pypdfium2's threading contract](https://pypdfium2.readthedocs.io/en/stable/python_api.html#incompatibility-with-threading) prohibits simultaneous native calls even for different documents. Existing local 5.13.0 METADATA repeats that warning; its raw `bindings.py:65-72` uses `ctypes.CDLL`, whose [foreign calls release the GIL](https://docs.python.org/3/library/ctypes.html#ctypes.CDLL). The interpreter lock therefore does not supply the missing exclusion.
- Consequence: legitimate overlapping PDF jobs can enter an unsupported native concurrency state with process-crash/memory-corruption risk. No native crash, canonical-store corruption, exploit or escape was reproduced. The retained Quartz path is a separate backend.
- Countercheck/priority: two reviewers independently traced the same missing exclusion and challenged the SQLite/model locks; they differed on priority. Final disposition is P2 because the demonstrated condition is concurrent entry, while the actual native failure depends on timing/work and no particular corruption outcome is established. This is a real process-safety defect, not evidence that every pair of PDFs crashes.
- Minimal correction recommendation: establish one shared serialization boundary for all PDFium native access, including open/use/close/finalization and text/count/render helpers. Per-document locks are insufficient. Keep OCR inference outside the native-operation lock and handle generator lifetimes deliberately; use process isolation only if parallel native work is actually needed.
- Verification/test gap: a parent-run offline fake-native characterization observed two `_pdfium_page_count` document opens active together. It invokes no PDFium library and proves only the wrapper exclusion gap. Existing sequential native/fake tests and pure PNG checks do not establish concurrency safety; add a different-document/cross-operation fake exclusion regression and qualify safe native behavior separately.

### R57 — P2 — Code's HTTP path validator can open a different file from the selected filename

- Exposure: **standalone Code Explorer/viewer**, especially valid POSIX filenames with leading or trailing whitespace.
- Source: `backend/coordinator/server.py:4191-4196,4393-4400`; `repo.py:246-279,528-580`; `code_service.py:327-353`; `frontend/app/app.js:6217-6222,6263-6277,6302-6327`.
- Trigger: a project contains both ` notes.md` and `notes.md`; select the first in Explorer. Listing and the browser preserve/encode the original path, but the generic HTTP `_text` helper strips it before passing it to CodeService.
- Evidence/consequence: `repo.normalise_relative` deliberately preserves valid whitespace, whereas `_text` returns `value.strip()`. The service reads the trimmed twin while the tab/crumb were set from the original request. The returned trimmed path can also become the remembered open-file context. Without a trimmed twin, an offered valid file cannot be opened.
- Countercheck: containment and the Code permission policy still apply to the actual rewritten target; no outside-project read, model disclosure or approval bypass is asserted. This is distinct from R41's asynchronous project/viewer race.
- Minimal correction recommendation: validate path type, length and nonblank content without changing the exact value, then use the existing relative-path validator. Audit other path-shaped callers of the generic prose helper without weakening traversal checks.
- Verification/test gap: a parent-run temporary-project characterization preserved the spaced path in `normalise_relative`, observed the handler helper change it, read the twin's different contents, then observed refusal when only the original spaced file remained. It used no HTTP listener or real project. Existing service-direct tests bypass this handler transformation; add full handler-level twin/missing-twin cases.

### R58 — P2 — Manual Documents selection refuses models supported by the limited Chat-backed route

- Exposure: **standalone ordinary limited Documents work**, with a healthy installed Chat-capable model that lacks a structured Documents profile.
- Source: `backend/coordinator/server.py:674-695,786-818,1018-1040,1158-1184`; `frontend/app/app.js:763-768,830-835,1078-1157`; existing `test_documents.py:1269-1317`, `test-composer.cjs:582-603`.
- Trigger: Documents Auto uses an eligible plain-Chat model through the explicitly labelled limited route; the user then tries to pin that model, or another compatible Chat-only model, for the same work.
- Evidence: Auto and `_document_execution` explicitly admit Chat-backed document processing. Inventory exposes only each profile's native `eligible_scopes`; the chooser disables rows without literal `documents.generate`, and `select_model` rejects the same row. The pill tooltip already considers `model_scope: chat`, but the chooser/reasoning controls do not consistently use that distinction.
- Consequence: a model that can serve the supported limited route cannot be selected manually for it. The user loses control over which compatible installed model performs that work; the UI's reasoning control can also be disabled for the limited route.
- Countercheck: this is not permission to treat Chat as structured output or to admit inspection approval notes that require a structured workflow. Preserve those strict refusals, exact model identity, locality and enabled-state checks.
- Minimal correction recommendation: represent/admit limited Documents compatibility consistently across Auto, inventory, manual selection and UI labels, while retaining the requested workflow's actual capability requirements.
- Verification/test gap: using the existing temporary-data Chat-backed fixture with all runtime/worker observations faked, a parent-run case observed Auto return a non-refused limited choice and the real manual selector reject that exact key with 409. No model call ran. The existing composer case checks the pill tooltip, not this chooser/API parity.

### R59 — P2 — Conversation-list refreshes ignore the active search query and request generation

- Exposure: **standalone conversation navigation/search** during ordinary navigation, refresh or overlapping searches.
- Source: `frontend/app/app.js:1681-1750,1886,5805-5824,5945-5952`; connected completed-job refresh at `386-391`.
- Trigger: search A, then search B or clear/close the search before A returns. A stale success or error can still replace the list. A deterministic instance also exists: opening a search result ends by calling `loadChats()`, which paints all conversations while the search field/match state still describes the query.
- Evidence/consequence: debounce cancels timers but not in-flight responses. Neither `runSearch` nor `loadChats` fences its commit against current query/list mode. Old filtered rows can reappear under an empty/hidden field, the wrong query's results can appear, or a normal list reload can erase an active filter. A user can no longer rely on the visible navigation state to explain the rows shown.
- Countercheck: `openGeneration` protects transcript switching, not the conversation list. This finding does not repeat R31's failed transcript/send-target switch, delete history or assert a cross-workspace search leak.
- Minimal correction recommendation: make query/list mode authoritative and fence both search and ordinary-list responses. Relevant navigation/job refreshes should rerun the active query or explicitly clear its visible state; do not count races and normal-refresh resets as separate findings.
- Test gap: inspected conversation/rendering assertions and the 248-test frontend family do not exercise overlapping search/clear, or opening a result while the query remains active. No real browser or new search harness was run for this trigger.

### R60 — P2 — An oversized model popover has no viewport height or internal scrolling bound

- Exposure: **standalone model selection/settings popover**, when enough installed-model rows or Documents controls make it taller than the available window.
- Source: `frontend/app/app.js:814-900,1020-1172`; `frontend/app/refinix.css:704-711,1157-1162`; contrasting file/history bounds at `964-965,2190-2195`.
- Trigger: open model settings with enough installed models, or Documents' additional OCR/Save as/Workflow groups, in a window shorter than the complete popover.
- Evidence: the panel is fixed-position with bounded width but no maximum height or overflow rule. JavaScript measures its full height and clamps the top to at least 8 pixels; that cannot fit a taller-than-viewport panel. All inspected stylesheet rules leave its height unbounded.
- Consequence: later choices or reasoning controls can extend below the visible viewport without a panel-scroll mechanism. This is a conditional source/layout deduction, not an observed native/WebView accessibility failure or a claim that keyboard access is universally impossible.
- Countercheck: narrow-width handling and scrolling in file/history menus are real, but apply to other elements. The composer fake returns fixed geometry and does not establish overflow accessibility.
- Minimal correction recommendation: cap the panel to available viewport height, provide internal scrolling and preserve focus/resize behavior. Keep the complete compatible-model choice available rather than truncating the catalogue.
- Test gap: add an overflowing-menu/resize case with meaningful geometry; qualify real WebView scrolling/focus separately. The existing frontend suite passed but does not cover this condition.

### R61 — P2 — Fresh worker package uploads have no aggregate storage admission

- Exposure: **deferred authenticated worker package staging**, before a job is submitted. An authenticated paired requester is required; there is no unpaired upload claim.
- Source: `backend/worker/app.py:547-624,923-940`; `packages.py:49-58,266-327,416-436`; `executor.py:50,80-100,155-180`; `deploy/k3s/50-validation.yaml:23-38`.
- Trigger: upload many individually valid packages with fresh attempt UUIDs, never submit those jobs, and keep doing so within the one-hour unused-package retention period. Pairing/Redis/body/scope/digest checks pass without an active-job or aggregate-byte reservation.
- Evidence/consequence: 32 files/2 MiB is a per-package limit, not a number-of-packages limit. Distinct attempts publish distinct directories; API and executor sweeps skip fresh directories. The package filesystem can fill and block later uploads/validation. The PVC's 256 MiB request/comment is not an application package-count admission policy; actual external quota enforcement depends on storage configuration. No host-wide exhaustion or user-document deletion was demonstrated.
- Countercheck: identical-attempt replay and conflict checks are correct; they do not limit fresh identities. Completed admitted work purges its own package, while job Cancel first requires an admitted receipt and cannot clear arbitrary never-submitted uploads. Expiry bounds age, not fresh aggregate size. The already documented per-relationship `MAX_ACTIVE` gap is not counted again.
- Minimal correction recommendation: reserve receiver-wide and relationship package count/bytes before publication, with defined capacity refusal and coherent release on every failure/purge. Preserve replay/conflict semantics and inputs still needed by admitted work; retain filesystem safety and external containment.
- Test gap: 39 existing package tests passed in the delegated check, covering one-package limits, replay/conflict and age expiry. They do not cover aggregate fresh-package admission. No disk-fill or resource-exhaustion experiment ran.

### R62 — P2 — Model-free worker validation is advertised as unavailable when inference is unavailable

- Exposure: **deferred remote Code validation**, with valid pairing/Redis and otherwise usable validation infrastructure but no reachable/qualified generation runtime.
- Source: `backend/worker/app.py:291-317,457-459`; `backend/coordinator/dispatch.py:151-165`; `code_service.py:1044-1059`; `backend/worker/executor.py:393-422`.
- Trigger: stop Ollama or have no exact qualified generation profile while tool-only validation prerequisites otherwise remain satisfied. The coordinator asks for `code.validate` with `require_model=False`.
- Evidence: the worker initializes `code.validate` but clears all advertised capabilities unless generation profiles are present; overall health also depends on the Ollama probe. The coordinator rejects unhealthy/missing-capability advertisements before reaching its model-free route branch. Direct validation admission and `_validate` intentionally run no model.
- Consequence: a supported tool-only workflow is refused for an unrelated inference condition. This is a latent readiness defect, not a claim that the supplied full deployment currently passes a Job: R36's independent Kubernetes admission failure remains.
- Countercheck: validation must still require its own actually qualified sandbox, package, Redis and Kubernetes prerequisites. Separating readiness does not justify advertising unavailable containment or making a local host-execution fallback. Inference should remain unavailable when its own checks fail.
- Minimal correction recommendation: observe and advertise validation readiness independently from model generation, and route each capability using its own prerequisites rather than a blanket inference health gate.
- Test gap: current API fixtures use a reachable qualified model and miss the tool-ready/model-down combination. The delegated API test could not import because FastAPI is absent in the prepared environment; no dependency was installed and no real Job or worker request ran.

### R63 — P2 — A Refinix-started Ollama inherits a wildcard listening address

- Exposure: **standalone optional Ollama reuse/start**, and the developer startup path, when the parent environment sets `OLLAMA_HOST=0.0.0.0:11434` and Ollama is initially stopped.
- Source: `desktop/lifecycle.py:365-411,478-488`; `backend/coordinator/server.py:3884-3905`; runtime's loopback endpoint; upstream [Ollama Host parsing](https://github.com/ollama/ollama/blob/main/envconfig/config.go).
- Trigger: request Start Ollama from Refinix under that inherited environment. The supervisor launches `[binary, serve]` with `env=dict(os.environ)` and no child bind-address override.
- Evidence/consequence: Ollama's host setting controls its listener; a wildcard listener still answers the supervisor's loopback probe. Refinix can therefore mark its newly owned process ready while it listens beyond loopback, contrary to the local-runtime boundary. Actual reachability depends on host firewall/network state; no real listener, connection from another device or data exposure was observed.
- Countercheck: an already running external Ollama is adopted without restart or ownership. That preservation is correct and is not permission to silently reconfigure somebody else's service. This finding concerns the environment of a process Refinix itself starts; a successful localhost probe is not proof of loopback-only binding.
- Minimal correction recommendation: give newly started child processes an explicit approved loopback host/port consistent with the client endpoint, preserving other necessary environment and existing model storage. Do not rewrite the user's environment or external service settings; retain user-initiated start and truthful ownership/stop behavior.
- Verification/test gap: parent-run fake-Popen checks observed the wildcard setting passed to a newly owned child while `runtime.HOST` stayed `http://127.0.0.1:11434`; an existing healthy-server countercase observed no locate/spawn/ownership. No process was started. The delegated lifecycle family also passed under the prepared interpreter; existing cases did not assert the inherited bind value.

### Executed checks, counterchecks and coverage limits

The parent observed these focused offline checks directly:

| Check | Observed result | What it establishes |
| --- | --- | --- |
| `.venv/bin/python -B -m unittest scripts.test_od03_parser desktop.test_dependency_pins scripts.test_ci_apt` | 28 tests, exit 0, on 3 November | Existing pure stream parsing, declaration/lock consistency and fake-command APT retry checks. No benchmark, native runtime, dependency installation or real APT invocation. |
| In-memory five-case `unittest` characterization on 4 November, using the real Handler/path helpers, a temporary project, existing Chat-backed fixture, fake PDF document and fake supervisor process | 5 tests, exit 0 | R57's changed-name/twin/missing-twin behavior; R58 Auto/manual mismatch; R56 simultaneous fake native entry; R63 inherited environment and existing-service countercase. No source test file was added, no HTTP listener/native library/model was invoked. Passing characterizations confirm present behavior, not fixes. |

The delegated reviewers reported the following actual commands/results. These were not all rerun by the parent and are recorded as delegated execution evidence rather than independent parent observations:

| Delegated check | Reported result | Limits |
| --- | --- | --- |
| `node --test frontend/app/test-composer.cjs frontend/app/test-rendering.cjs frontend/app/test-code-surface.cjs frontend/app/test-control-centre.cjs frontend/app/test-proof-card.cjs frontend/app/test-models-card.cjs frontend/app/test-update-control.cjs frontend/app/test-conversations.cjs` | 248 passed, exit 0; none failed/skipped/cancelled | Fake DOM/VM regressions; no browser/native layout. New search/height/manual-chooser triggers were not covered by those assertions. |
| `.venv/bin/python -B -m unittest backend.coordinator.test_paths backend.coordinator.test_identity.IdentityBlock backend.coordinator.test_identity.LinkedModels backend.coordinator.test_observer.TestClassify backend.coordinator.test_observer.TestProofNetwork` | 79 passed, exit 0 | Temp-data/pure/fake cases; real loopback socket observer case excluded. |
| `.venv/bin/python -B -m unittest backend.coordinator.test_pdfrender.PngEncoding backend.coordinator.test_ocr.TestReadPage backend.coordinator.test_release.TestLabels backend.coordinator.test_release.TestWhoIsOffered backend.coordinator.test_release.TestBetaIdentityAndNames backend.coordinator.test_release.TestOrder.test_numeric_version_first_then_maturity_then_number backend.coordinator.test_release.TestOrder.test_internal_labels_keep_their_existing_order backend.coordinator.test_release.TestOrder.test_debian_versions_carry_the_rank_as_a_number` | 27 passed, exit 0 | Pure/fake tests; native PDFium/Quartz, scan/model calls and the `dpkg` comparison excluded. |
| Isolated `.venv/bin/python -B -m unittest backend.worker.test_worker_app backend.worker.test_packages` with temporary state/package roots | Exit 1: package suite 39 passed; API module import failed because FastAPI is absent | The loader failure is not a passing API suite. No dependency installation or real Redis/worker interaction. |
| `AEGIS_IPTABLES=iptables AEGIS_IP6TABLES=ip6tables AEGIS_MAC_ADDRESS= .venv/bin/python -B -m unittest deploy.k3s.host.test_guard` | 44 passed, exit 0 | Test harness supplied fake network/firewall executables; no real firewall/systemd action. |
| `python3 -B -m unittest desktop.test_lifecycle.TestEngine desktop.test_lifecycle.TestOllamaBesideTheRefinixEngine desktop.test_qualify_control.TestGate`, then the same family under `.venv/bin/python` | Default interpreter exit 1: Pydantic import missing for lifecycle targets, 2 gate tests passed. Prepared-interpreter retry: 9 passed, exit 0 | No installation. Repeated gate tests are not additional unique cases. Agent also reported 2 in-memory fake supervisor cases; parent independently ran the relevant behavior/countercase above. |

- Native PDF calling was independently challenged by another reviewer: submission/SQLite locks and model admission do not cover the model-free two-chat extraction path. Priority disagreement was resolved as recorded in R56; no synthetic native race was provoked.
- No extra finding was created for receiver-wide `MAX_ACTIVE`: the retained worker README/evaluation explicitly documents that missing device-wide admission as deferred work. Observer ring eviction needs a demonstrated relevant event-pressure workload before promotion. A growing/replaced file between shell stat/read was left as a conditional lead rather than inflating this batch.
- Read source retains strict OCR schemas, page numbering/uncertainty, unavailable evidence states, path/root refusals, pinned deployment image identities, bounded fake APT retry and staged-update authenticity checks. None of these source counterchecks establishes current live service/deployment state or repairs the specific findings above.
- On 3 November the GitHub release API for [llama.cpp b11390](https://github.com/ggml-org/llama.cpp/releases/tag/b11390) matched all five local lane URLs, sizes and SHA-256 digests, the commit `dd266785c2595775001c1c714bd9d92b3ef34cde` and publication time. The [licence at that commit](https://github.com/ggml-org/llama.cpp/blob/dd266785c2595775001c1c714bd9d92b3ef34cde/LICENSE) was MIT. This is metadata/licence-source corroboration only: no downloaded archive hash, dependency vulnerability clearance, full transitive licence audit, native fit or release qualification is claimed.
- New IDs R56–R63 add **eight P2 findings**: six standalone, two deferred mesh. Cumulative total is **62 retained (5 P1, 57 P2)**; R01 stays withdrawn/unresolved. Existing findings are carried forward, with Session 15's corrections/dispositions preserved; this continuation does not freshly revalidate all previous findings.
- Coverage is substantially expanded, not falsely declared exhaustive. Remaining explicit limits include interrupted desktop whole-file coverage inventory, selected utility/test ranges, reference/design/archived material and full upstream dependency/model licence/vulnerability evidence. Runtime/native/browser/device/package/release acceptance remains separate from source coverage and these focused offline checks.

PR handling and final record verification are recorded after publication/consistency checks below. Review remains source-preserving: only the existing report and two ledgers change; no protected docs, application source, Git index, branch, commit, push, merge, installer, model/runtime/service, real network worker or host configuration changes.

### PR publication observed — 4 November 2026

- Updated the existing [PR #88](https://github.com/prachi-satbhai0741/Refinix/pull/88) title to `docs(review): consolidate codebase findings (DO NOT MERGE)` and its description to the current Request/Why/Executed/deviations/Testing/Risks/Next/reviewer context.
- Published the 33 findings beyond the old 29-finding snapshot: [part 1, R31–R42](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6616321462), [part 2, R43–R55](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6616327969), and [part 3, Session 16/R56–R63/coverage/checks](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6616329287). Existing dispositions and Session 15 corrections were carried forward honestly; publishing old findings is not fresh reproduction of them.
- The connector's write returned 403 (`Resource not accessible by integration`) without publishing. The existing GitHub CLI connection, verified as the PR's author account, completed the requested comments/description after sandbox network access was approved. No login, key request, dependency installation, new PR, source commit/push or merge was needed.
- Fresh connector reads compared all three comment bodies and the PR description/title exactly with the prepared payloads. Returned discussion has the two older findings posts plus these three continuation comments. Head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed report file are unchanged; PR remains open/draft/unmerged, `mergeable=false`.
- The file diff remains the Session 06 report snapshot. **Read the continuation comments for the current 62-finding record.** No new independent review verdict was returned; private reviewer progress is not inferred.

Record verification observed: tracked-record `git diff --check` passed; the untracked report had no whitespace diagnostics (no-index exit 1 indicates an added file). Read-only checks confirmed Sessions 01–16 and R01–R63 exactly once, 62 retained findings excluding R01 (5 P1, 57 P2), unique current prompt/changelog entries and anchors, final newlines and no trailing whitespace. Fresh Git reads show only `reviews/codebase-audit.md` and the two previously dirty ledgers, no staged changes, branch `aditya`, unchanged HEAD and source tree. Application source and protected docs remain preserved. Remote title/description and all three continuation bodies were read back and matched their prepared content; no source commit/push or new PR occurred.

## Session 17 — 4 November 2026 — Desktop coverage, operator tooling and dependency metadata

Requested continuation: "alright continue". The existing delegated review and focused offline-test scope continue. Application source and protected documentation remain unchanged. The supplied AGENTS.md expressly requires current-message permission for Git/GitHub writes; Session 16's publication is historical, and this session prepares its additional PR material without posting it. No new PR, branch, implementation task or user-owned chat is created.

### Coverage added or reconciled

| Area | Source read | Evidence boundary |
| --- | --- | --- |
| Desktop lifecycle and native bridge, parent | Complete `desktop/shell.py:1-1040`, `lifecycle.py:1-802`, `install_check.py:1-85`, `qualify_control.py:1-80`, `__main__.py:1-142`, `refinix.py:1-127` | Six modules, 2,276 lines including rereads. This closes the interrupted desktop whole-file inventory identified in Session 16, not every repository coverage gap. Native picker/window/runtime/service paths were read, not launched. |
| Operator scripts, delegated | Complete `scripts/build-site.sh:1-181`, `setup-branch-protection.sh:1-322`, `install-hooks.sh:1-38`, `measure_performance.py:1-264`, `build-brand-assets.py:1-136`, `refinix:1-66` | Six scripts, 1,007 lines including rereads. Additional complete `.githooks/pre-push:1-66`, `.github/workflows/pr-flow-guard.yml:1-47`, deployment site workflow and selected release-assembler/CI connections. No hook installation, branch-protection mutation, deployment, real benchmark or asset generation. |
| Intake and regression connections, parent and independent counterreview | `frontend/app/app.js:1304-1311,1347-1388,5655-5658,5678-5683`; `backend/coordinator/db.py:1182-1204,1245-1274`; selected desktop lifecycle/review/gate tests and attachment-count assertions | Parent traced both client paths and backend admission. A second reviewer independently challenged the count-limit defense and overlap with R15/R33. Fake native selections exercise real intake helpers, with coordinator posts stubbed. No native dialog or real browser/FileReader. |
| Dependency pins/provenance, delegated | Complete `backend/requirements-runtime.lock:1-29`, `requirements-render.lock:1-28`, `worker-image/requirements.lock:1-16`, `requirements.txt:1-22`; desktop `requirements-desktop.txt:1-7`, macOS lock `1-101`, Linux lock `1-18`, Windows lock `1-32`, `test_dependency_pins.py:1-135`; all thirteen package records parsed in `backend/worker-image/provenance.json:1-260` (text read `1-55`); integration in `desktop/packaging_plan.py:348-372,426-452`, worker `Dockerfile:12-24`, qualification workflow `126-140`, CI `42-64` | All declared package records in this scoped set were compared against fresh public PyPI JSON. Provenance image/build sections received no complete semantic review. GUI/build dependencies, downloaded binary contents, vulnerability clearance, models and release acceptance are outside this result. |

### R64 — P2 — Both file-selection paths silently omit selected files beyond ten

- Product exposure: standalone attachment intake through native selection, browser selection or drop.
- Source: `desktop/shell.py:333-347,574-606` (slice at 581); `frontend/app/app.js:1304-1311,1347-1388,5655-5658,5678-5683`; `backend/coordinator/db.py:1185-1186,1253-1259`.
- Trigger: select eleven or more files in one action. An especially confusing case selects ten rejected file types before an eleventh supported file.
- Evidence: the native picker enables multiple selection and passes every chosen path into `take_files`, which iterates only the first ten. Browser/drop intake similarly uses `Array.from(files).slice(0, 10)`. Neither path creates a rejected record or count warning for the remainder. The staged display only renders admitted records; native notices depend on returned rejections. In the second trigger, rejected early choices consume the slice even though no supported file is admitted.
- Consequence: supported user-selected inputs disappear before admission, without explaining which files were omitted or why. No stored-file deletion, false extraction result or later hidden submission is asserted.
- Countercheck: ten is a legitimate request limit. The backend correctly rejects an eleventh upload if reached, and `test_desktop_surface.py:108-113` covers that guard. Neither client sends the omitted choices to it. Native bridge documentation explicitly promises readable per-file rejections. This precedes staging and is distinct from R33's send/intake race and R15's admitted-file read status.
- Minimal correction recommendation: preserve the admission limit and report every excess selected filename explicitly through the existing rejected-file flow, without reading excess file contents or weakening backend bounds.
- Verification/test gap: three parent-run, in-memory unittest cases passed with temporary ASCII files, a fake native window and stubbed posts: ten supported files all returned; eleven supported files returned only ten with zero rejections; ten unsupported files followed by a supported file returned ten rejections and no record for the supported file. These characterize the omission, not a fix. Browser parity was source-checked and independently counterreviewed, not executed in a WebView.

### R65 — P2 — The release-flow guard checks the source branch name but not its repository

- Product exposure: repository release-flow tooling, not installed desktop runtime.
- Source: `.github/workflows/pr-flow-guard.yml:9-17,24-47`; `scripts/setup-branch-protection.sh:63,254`; policy in `CONTRIBUTING.md:235-240`.
- Trigger: open a PR targeting the canonical repository's `main` from a fork branch named `dev`.
- Evidence: the workflow receives `github.head_ref`, checks only whether it equals `dev`, then reports success. It does not compare the PR head repository with the canonical/base repository. [GitHub's context reference](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) defines `head_ref` as the source branch name; it does not identify its owning repository.
- Consequence: a required check advertised as enforcing the canonical `dev -> main` release route accepts a fork's identically named branch, so it cannot establish that the change passed through canonical `dev`.
- Countercheck: ordinary canonical topic branches are rejected and canonical `dev` remains accepted. The workflow has a read-only token. Actual merge authority, approvals and other checks still apply; this is not an unauthorised merge or privilege-escalation demonstration. The optional `ci` required-check setting is documented as opt-in and is not promoted as another defect.
- Minimal correction recommendation: require both the intended head branch and the intended head repository identity, retaining the existing valid release route and read-only permissions.
- Verification/test gap: parent and delegated characterizations separately executed the exact extracted pure Bash guard under synthetic environments. Canonical `dev` and fork `dev` both exited 0; canonical `topic` exited 1. No real PR, Actions run, branch-protection mutation or merge was performed. The synthetic repository field demonstrates its absence from the guard; it is not a live GitHub event.

### R66 — P2 — Benchmark startup timeout reads a live child's stderr to EOF before cleanup

- Product exposure: `scripts/measure_performance.py` operator measurement, not normal desktop startup.
- Source: `scripts/measure_performance.py:67-87,107-113`.
- Trigger: the spawned headless coordinator remains alive but never answers status before the 120-second startup deadline, with its stderr pipe still open.
- Evidence: the timeout branch constructs a `SystemExit` message using unbounded `process.stderr.read()` before entering the `finally` cleanup. Reading to EOF waits for the live child to close its pipe; `terminate()` is only reached after that read returns. Applying `[-800:]` after the read does not bound its duration or amount. A child that has already exited is a different, working case.
- Consequence: the nominal timeout can hang indefinitely and leave the benchmark-owned child running rather than returning a failure/report. No real stalled child or full benchmark was launched in this review.
- Countercheck: the `finally` termination/wait/kill sequence handles failures that actually unwind into it; it cannot interrupt evaluation of the diagnostic read preceding that unwind. [Python's subprocess guidance](https://docs.python.org/3/library/subprocess.html#subprocess.Popen.communicate) describes bounded communication and explicit child cleanup after timeout; using a pipe does not itself provide that timeout.
- Minimal correction recommendation: terminate/reap the owned child with bounded diagnostic collection before building the failure message. Bound retained diagnostics and preserve own-child-only cleanup, including timeout/error paths.
- Verification/test gap: two parent fake-child cases passed. The live-child case intercepted the read with a sentinel before it could block and observed `read-while-alive -> terminate -> wait`; the already-exited countercase returned its diagnostic and completed cleanup. The sentinel deliberately allows the test to finish; the real EOF read has no equivalent interruption. The delegated independent fake observed the same ordering. No process, port listener or runtime was started for these cases.

### Executed checks and positive evidence

| Executor and command/check actually run | Observed result | Limits |
| --- | --- | --- |
| Parent: `.venv/bin/python -B -m unittest desktop.test_review_fixes.TestDesktopReviewFixes desktop.test_lifecycle.TestDataRoot desktop.test_qualify_control.TestGate` | 18 passed, exit 0 | Pure/fake/temporary state; expected packaged-argument refusal messages. Real loopback-port test, native window and install-flow HTTP server tests were excluded. |
| Parent: three in-memory native-intake unittest cases, `.venv/bin/python -B -` | 3 passed, exit 0 | Fake window/stubbed coordinator, temporary small files; observations described in R64. No persistent test/source additions. |
| Parent: two fake benchmark cases plus one exact extracted-guard case with three source/branch combinations, `.venv/bin/python -B -` | 3 passed, exit 0 | Popen, psutil, network and clock replaced for benchmark; guard executes only its pure Bash condition/output. No real benchmark/GitHub action. |
| Delegated: `.venv/bin/python -B -m unittest scripts.test_build_site scripts.test_refinix_launcher` | 13 passed, exit 0 | Temporary exports and fake host commands; no real hooks, Git/GitHub operations or service changes. |
| Delegated: `python3 -B -m unittest discover -s desktop -p test_dependency_pins.py -q` | 4 passed, exit 0 | Standard-library pin consistency check, not dependency installation, binary validation or CVE analysis. |
| Delegated: public PyPI JSON versus local artifact/provenance declarations | 18 exact package versions / 29 distinct artifact hashes matched; none of those artifacts yanked | Read-only metadata. An initial sandbox DNS failure was resolved by approved narrowly scoped metadata access; no wheel/archive fetched, installed or executed. |

The delegated metadata comparison covered:

- `pypdfium2==5.13.0`: four OS artifacts. `psutil==7.2.2`, `urllib3==2.8.0`, `securesystemslib==1.5.1`, `tuf==7.0.1`: seven artifacts. Shared `pydantic==2.13.5`, `pydantic-core==2.46.5`, `annotated-types==0.7.0`, `typing-extensions==4.15.0`, `typing-inspection==0.4.2`: ten artifacts. The remaining eight worker artifacts were `annotated-doc==0.0.5`, `anyio==4.12.1`, `click==8.5.0`, `fastapi==0.141.1`, `h11==0.16.0`, `idna==3.19`, `starlette==1.6.0`, `uvicorn==0.52.4`.
- Four PDFium, four psutil and six CPython 3.12/3.13 pydantic-core artifacts account for fourteen native artifacts. The [PDFium](https://pypi.org/pypi/pypdfium2/5.13.0/json), [psutil](https://pypi.org/pypi/psutil/7.2.2/json) and [pydantic-core](https://pypi.org/pypi/pydantic-core/2.46.5/json) records corroborated declared filenames, sizes and hashes. Each other exact release was checked through its corresponding PyPI JSON endpoint.
- All thirteen worker package-provenance records matched filenames, hashes, sizes, Requires-Python and effective Linux/CPython 3.13 dependency constraints; summed wheel bytes were 3,250,094. Fifteen active worker dependency edges were satisfied. Coordinator core's ten packages/eight base dependency edges were consistent for Linux 3.12 and macOS/Windows 3.12–3.13, excluding GUI bindings. Both target Python versions satisfied the five distinct Requires-Python ranges encountered.
- Package-level licence metadata agreed with the scoped declarations, including TUF's alternative licences and PDFium's composite licence/notice label. This is not a complete bundled-notice/legal audit. Hash-enforced installation and worker `--no-deps` followed by `pip check` remain source-present. An initial analysis helper compared package versions with Requires-Python; those false alerts were discarded and the actual Python-target comparison corrected before drawing conclusions.

No dependency finding was manufactured from the positive result. Upstream metadata agreement does not verify downloaded wheel bytes, signatures/attestations, native ABI behavior, embedded licences, GUI/build dependencies, vulnerability status, OCI layers, model/engine provenance or release acceptance. Delegated results are identified as such; the parent did not rerun the upstream comparison.

### Rejected leads, disposition and remaining scope

- No native bridge escape was established: public methods do not take arbitrary page-supplied filesystem paths/commands; native selections and backend checks retain their boundaries. Private qualification controls require an explicitly non-publishable build and token. These counterchecks do not establish complete native security.
- Manually cloned workspace-store identity/port reuse lacked a supported normal trigger and settled clone semantics; it was not promoted. The install-check listing did not establish a reachable untrusted path bypass. The conditional growing/replaced selected-file lead from Session 16 remains unpromoted. Startup cancellation/ownership and existing R06 quit/update work were checked without creating duplicate findings.
- New IDs R64–R66 are three P2 findings: one standalone intake, two operator/repository-tooling paths. Cumulative retained total is **65 (5 P1, 60 P2)**. R01 remains withdrawn/unresolved. All earlier findings retain their recorded dispositions; this pass does not freshly validate them all.
- The top-level reviewer synopsis now correctly distinguishes source-only earlier sessions from executed Session 16–17 tests. Historical session records are preserved. The desktop inventory gap is closed; selected utility/test ranges, reference/design/archive material, full GUI/build/model/dependency evidence and native/device/package/release acceptance remain open. Full-codebase clearance is not claimed.

### Publication preparation and record verification — 4 November 2026 checkpoint

Fresh read-only GitHub metadata still shows the single existing [PR #88](https://github.com/prachi-satbhai0741/Refinix/pull/88) open/draft/unmerged, `mergeable=false`, with the Session 16 description/62 findings. Head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed report file remain unchanged. Its file diff is still the older Session 06 snapshot. Session 17's proposed continuation and updated description are prepared locally for review; they have not been published. No independent acceptance verdict is inferred from PR state.

Prepared payloads are `/private/tmp/refinix-review-session17-b7x1b5/continuation.md` with exact `comment.json`, and `pr-description.md` with exact `pr-update.json`. The proposed continuation is 14,984 characters; description 5,005. JSON/Markdown equality checks passed. The metadata payload contains only title/body, preserving draft, refs and state. Publication awaits explicit current-message permission; no GitHub write was attempted in this session.

Observed record checks: `git diff --check` passed. A read-only Python consistency check, accepting the historical level-four/bracketed finding headings, confirmed Sessions 01–17 and R01–R66 exactly once, 65 retained findings excluding R01 (5 P1, 60 P2), unique current ledger entries/anchors, final newlines and no trailing whitespace. Fresh Git reads show only the existing report and two previously dirty ledgers, no staged changes, branch `aditya`, unchanged HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44` and tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. Application source and protected documentation remain unchanged.

### Session 17 publication observed — 5 November 2026

- The user explicitly answered "yes publish" for the prepared Session 17 continuation and PR description. The approved payloads were checked against their Markdown previews before publication; neither content nor scope was expanded.
- Published the [Session 17 continuation, R64–R66/coverage/checks](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6638860448), 14,984 characters, and the prepared 5,005-character PR description reporting 65 retained findings (5 P1, 60 P2). The existing title remains `docs(review): consolidate codebase findings (DO NOT MERGE)`.
- The connector's previously established write-access limitation was handled through the existing GitHub CLI authentication after approved network access. The account was verified as the PR author before posting. No connector write retry, login/key request, dependency installation, source commit/push or new PR was needed.
- Fresh connector reads matched the posted comment, description and title exactly against their approved local JSON payloads. There are now six discussion entries, including exactly one new Session 17 comment. PR #88 remains open/draft/unmerged, `mergeable=false`, with head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed report file unchanged.
- The report-file diff remains the Session 06 snapshot; current findings are in the linked continuation discussion. Publication does not implement a finding, supply an independent verdict or establish native/device/package/release acceptance. No test suite was rerun for this publication-only action.
- Publication record checks passed: `git diff --check`; read-only counts/uniqueness/newline/whitespace checks for Sessions 01–17, R01–R66 and the two new publication ledger entries/anchors; 65 retained findings (5 P1, 60 P2). Exact dirty-path and Git checks confirmed only the existing report/two ledgers changed, no staged changes and unchanged `aditya`/HEAD/source tree.

## Session 18 — 5 November 2026 — Measured-gap chunks, Code freshness and public verification

Requested: "proceed with the review chunk / spawn subagents assign them tasks / and update the pr accordingly". The user explicitly authorises delegated review and updating existing PR #88; focused offline checks continue within the previously defined permission. Review only: no application fixes, protected-document edits, source commit/push, merge, new PR or user-owned chat. Parent integration preserves the existing dirty records and source baseline.

### Coverage completed or deepened

| Chunk | Source coverage completed or reconciled | Evidence limits |
| --- | --- | --- |
| Desktop packaging and authority, delegated | Complete `desktop/setup_py2app.py:1-190`, `desktop/setup-macos.command:1-38`, `desktop/linux/AppRun:1-5`, `desktop/linux/com.refinix.desktop.policy:1-64`, `desktop/linux/control.in:1-11`, `desktop/linux/refinix.desktop:1-9`, `desktop/macos/entitlements.plist:1-15`, `desktop/packaging-tools.json:1-72`, `desktop/python-version-windows.txt:1`, `desktop/test_packaging.py:1-391`, `desktop/test_update_methods.py:1-363`; connections `desktop/packaging_plan.py:275-311`, `desktop/build.py:784-819,853-875,1035-1092`, `backend/coordinator/install_methods.py:313-337`, `desktop/test_update_apply.py:1-237`, `desktop/test_build.py:681-688` | Assigned files total 1,159 lines including rereads. Native prerequisite probe excluded. No installer, elevation, signing, external tool or upstream binary verification. Additional focused desktop README/security/release reads inform interpretation, not native acceptance. |
| Workflow/probe and verifier gaps, delegated | Complete `.github/workflows/ci.yml:1-81`, `.github/workflows/qualify.yml:1-321`, `scripts/verify_public.py:1-144`, `scripts/requirements-release.lock:1-180`, `deploy/k3s/checks/inference-in-pod.sh:1-80`, `deploy/k3s/checks/netpolicy-allowed.yaml:1-91`, `deploy/k3s/checks/netpolicy-denied.yaml:1-106`, `deploy/k3s/checks/pod-network-check.yaml:1-65`, `deploy/k3s/checks/pod_inference_check.py:1-161`, `deploy/k3s/checks/test_inference_check.py:1-227`; tests `scripts/test_workflows.py:1-48,168-250`, `scripts/test_verify_public.py:1-30,150-193` | Assigned files total 1,456 lines including rereads. The release lock's three pins/markers and all 161 per-package unique hashes were parsed; some opaque hash-list displays were truncated. No upstream digest/licence/CVE clearance, download, installation, real cluster or hosted workflow execution. |
| Code authority/sandbox regressions, delegated | Complete `backend/coordinator/test_sandbox_local.py:1-577`, `backend/coordinator/test_code_access.py:1-1428`, `backend/coordinator/test_remote_code.py:1-449`; connected `backend/coordinator/code_service.py:115-417,503-841,887-1329,1451-2052`, `backend/coordinator/sandbox_local.py:118-512`, `backend/coordinator/sandbox_launcher.py:200-325`, `backend/coordinator/repo.py:632-737`, `backend/coordinator/db.py:438-487,985-1027,1644-1697,1740-1805,1830-1905,2090-2158,2262-2345`, `backend/coordinator/server.py:268-327,3652-3678,4622-4699`, `frontend/app/app.js:2420-2510,2853-2877,6330-6366`, fixture helpers `backend/coordinator/test_execution4c.py:1-135` | Three complete assigned test modules total 2,454 lines. Production connections are selected rereads, not whole-file rereviews. Two real child-process launcher tests were excluded from execution; network, hardware/probe and host-process calls were guarded/faked. |
| Small source/configuration inventory gaps, parent | `backend/coordinator/codeflow.py:296-365`, `backend/coordinator/server.py:553-556,2254-2256,2994-2996,3549-3579`, `frontend/app/app.js:591-607,4176-4177`, `scripts/update_repository.py:365-367,1184-1189`; complete `.gitattributes:1-5`, `.gitignore:1-120`, `backend/contracts/examples.json:1-171`, `backend/contracts/__init__.py:1`, `backend/coordinator/__init__.py:1`, `backend/worker/__init__.py:1-5`, `desktop/__init__.py:1-9`, `desktop/engine/engine-pins.json:1-43`, `desktop/packaging-tools.json:1-72`, `desktop/updates/beta-feed.json:1-6`, `desktop/updates/beta-root.json:1-71`, `desktop/updates/internal-feed.json:1-3`, `desktop/updates/internal-root.json:1` | Complements earlier ranges; several gaps are comments/separators. Read public root/feed/pin declarations only; no key/private value, model, engine, installer or upstream artifact was fetched. Structural fixture validation is separate from runtime compatibility or custody evidence. |
| Frontend test and stylesheet inventory, parent | Complete `frontend/app/test-code-surface.cjs:1-866`, `frontend/app/test-composer.cjs:1-1008`; completed physical-source coverage of `frontend/app/app.css:1-1523`, `frontend/app/overrides.css:1-522`, `frontend/app/refinix.css:1-2379` by reading all previously omitted comment bodies, combined with Session 16's rule/declaration coverage | Two test modules total 1,874 lines including rereads. CSS comment bodies omitted from Session 16 have now all been read. This completes their recorded physical-source inventory, without a fresh whole-stylesheet rule review or any visual/native/assistive-technology acceptance. |

Parent retained-path checks include the distributed/local Apply gates, approval claim, per-edit replacement loop, validation persistence and the public verifier/builder/hosted-caller path. They independently challenge the delegated conclusions. Existing R07/R08/R12/R13/R16/R27/R29/R30/R36–R38/R48/R50–R55/R65 remain under their existing IDs; no duplicate or generic missing-test finding was added.

### R67 — P2 — Remote sandbox Apply accepts a pass after an unedited selected input changes

- Product exposure: deferred distributed Code validation/Apply; mesh is disabled in packaged Beta. The standalone local sandbox path has the relevant freshness refusal.
- Source: `backend/coordinator/code_service.py:1031-1083,1160-1181,1207-1218,1485-1492,1518-1555,1803-1860,1981-2001`; edited-target replacement `backend/coordinator/repo.py:632-737`; approval digest `backend/coordinator/codeflow.py:240-251`; relevant local/remote test modules listed above.
- Trigger: generate a distributed proposal selecting source plus an unedited test/context file; obtain a valid remote validation pass and the exact canonical-write approval. Before Apply, change or remove that unedited selected file while leaving the edited target untouched.
- Evidence: remote validation originally checks every selected input against the recorded bytes. Remote Apply subsequently checks only observed/pass/patch digest. `_changed_inputs` covers the complete selected set, but its Apply invocation is confined to the local path. The shared write loop and `replace_text_file` compare only files being edited; the approval digest binds edited paths/base/replacement hashes, not the unedited inputs. No later shared guard repairs the missing selected-input check.
- Consequence: the patch is applied into a project different from the one the sandbox tested, while its validation remains reported as passed. This is evidence freshness, not an approval bypass, host escape, test-count spoofing or demonstrated live worker result.
- Strongest counterchecks: edited-target mutation is rejected as stale and its external bytes are preserved; unchanged inputs apply successfully; the local sandbox path refuses changed unedited inputs with `validation_stale`. Repository containment, one-shot approval and backups retain their separate protection. This resolves Session 01's explicitly unpromoted distributed-freshness lead rather than repeating an existing finding.
- Minimal correction recommendation: check all selected input identities immediately before creating a remote write record and invalidate/refuse the stale pass, reusing the existing freshness logic while preserving per-edit checks, partial-apply recovery and approval ownership. Do not silently refresh the selected hashes or relabel an unvalidated write as validated.
- Executed evidence: the delegated five-case temporary-fixture characterization and independent parent rerun both passed. Changed and deleted unedited-test cases applied the patch and kept the pass; edited-target mutation failed/rejected stale; unchanged remote input applied; changed local unedited input was refused. Runtime/worker transport and sandbox execution were fake; network and host subprocesses were blocked. Passing these assertions characterizes the defect and countercases, not a repair.

### R68 — P2 — The public verifier passes a nonempty release page without its minimum-OS label

- Product exposure: operator/public-release assurance; no faulty current public site or installed-client authenticity bypass is asserted.
- Source: `scripts/verify_public.py:13-14,98-125`; hosted caller `.github/workflows/verify-public.yml:42`; builder `scripts/build-site.sh:70-100`, especially `80-81,94-95`; minimum-OS publication contract `docs/releases.md:15-21,278-286`.
- Trigger: a declared nonempty release has the correct version, warning, first-install link, package bytes and checksum, but its live download card loses the minimum OS stated in the file metadata. Run the ordinary hosted/default check without `--expect-site`.
- Evidence: the verifier promises minimum-OS visibility but only records warning/link/hash/size checks and a no-stray-links check; it never checks `minimum_os`. The hosted invocation supplies version/report, not an expected website checkout. A nonempty verified download workload still returns overall pass after only the OS-requirement element is removed.
- Consequence: successful public verification does not establish that a visitor sees the supported OS requirement before downloading. This can conceal a compatibility-label deployment regression. It is distinct from R13's empty verification workload and R12's destination-path trust issue.
- Strongest counterchecks: the current builder does render the requirement correctly. Supplying the correct approved checkout with `--expect-site` catches the missing element through exact page comparison. Package-byte/hash checks continue to pass and provide their stated protection; no actual live card or package was changed or downloaded here.
- Minimal correction recommendation: verify each first-install card's required minimum-OS metadata/display before its download link, preserving nonempty-workload, checksum/link and exact-checkout protections. An optional exact-site comparison should not silently replace the documented default label check.
- Executed evidence: three unique pure/fake cases passed in both delegated execution and the parent rerun. The actual extracted pure `download_cards` function produced `Needs Windows 11 · x64`; removing only that element still passed default verification. The normal page passed, and the exact-checkout countercase correctly failed its page comparison. Fake transport wrote and hashed real temporary `b'abc'` bytes for one declared file. No public-network fetch, installer execution or live deployment was involved. The strengthened rerun is not counted as additional unique cases.

### Checks actually executed

| Executor / command or exact selection | Observed result | Scope and exclusions |
| --- | --- | --- |
| Parent: `node --test frontend/app/test-code-surface.cjs frontend/app/test-composer.cjs` | 115 passed, exit 0; zero failures/skips | Existing synthetic VM/DOM/fetch harnesses; no real browser, request or native bridge. Output retained in `/private/tmp/refinix-session18-frontend.tap`. |
| Parent: `.venv/bin/python -B -m unittest backend.contracts.test_contracts.ContractChecks.test_examples_and_export` | 1 passed, exit 0 | All example record roundtrips/export structure checked as subtests; no model/hardware/profile observation. |
| Parent: `PYTHONPATH=. .venv/bin/python -B /private/tmp/refinix-session18-remote-freshness-20261105.py` | 5 passed, exit 0 | Readable delegated artifact inspected before independent execution; real temporary repositories/databases, existing fake worker/local-sandbox fixtures, blocked network/host subprocesses. |
| Parent: `.venv/bin/python -B /private/tmp/refinix-session18-public-minimum-characterization.py` | 3 passed, exit 0 | Actual verifier and extracted pure builder; fake fetch/download, real three-byte temporary output/hash. |
| Delegated: inspected `desktop.test_packaging` + `desktop.test_update_methods` loaded/flattened through `.venv/bin/python -B -`; excluded exactly `TestTheSharedBoundary.test_prerequisites_are_probed_rather_than_named_from_the_platform` | 50 executed: 49 passed, 1 environment failure, exit 1 | All 13 updater-method cases passed; packaging36 passed/1 failed. Failure: `test_the_build_path_imports_the_third_party_packaging_package`, `ModuleNotFoundError: No module named 'packaging'`. Native prerequisite case excluded. No install or stub to force a pass. |
| Delegated: `.venv/bin/python -B -m unittest deploy.k3s.checks.test_inference_check scripts.test_workflows.TestQualificationAndPublicChecks` | 19 passed, exit 0 | Stub runtime, fake kubectl/child deadlines, temporary reports. No real model, Kubernetes, service or Actions run. |
| Delegated: `.venv/bin/python -B -` guarded unittest loader selecting all `test_code_access`, all `test_remote_code`, `test_sandbox_local.TestRunner`, `TestCodeWorkflow`, and `TestLauncherTimeLimit.test_capped_output_does_not_hide_the_closing_record_from_the_parent` | 143 passed, exit 0: 99 Code-access,22 remote-Code,22 sandbox | Device/profile/OS/probe faked, socket connections and `subprocess.Popen` blocked. Excluded launcher cases `test_a_silent_test_run_is_reported_at_the_time_limit` and `test_a_noisy_run_is_capped_and_finishes`. |

The delegated reviewer also ran the same five freshness and three public-minimum characterization cases before parent reruns; they are corroborating executions, not extra unique tests. No aggregate unique-test total across sessions is claimed. Existing tests passing alongside a characterized defect demonstrate their current assertion boundary. The missing build dependency is a local verification limitation, not evidence a published package omits it.

### Coverage measurement, counterchecks and remaining scope

The pre-chunk conservative measurement was 68,982/118,208 documented source/configuration/fixture-text lines (58.36%) overall, and 64,834/67,691 (95.78%) in active implementation/configuration. It unions inclusive recorded ranges, counts repeated reads once, excludes documentation/media/vendor/untracked records, and leaves vague searches/test execution without full-read credit. Tests/fixtures and reference UI source are in the overall denominator. CSS comment bodies omitted earlier were explicitly left uncredited. The frozen pre-chunk result is `/private/tmp/refinix-review-coverage-session17.json`. The reproducer `/private/tmp/refinix-review-coverage.py --through-session17` reproduced all four group totals exactly from the historical coverage portion, and its default run computed the updated totals below.

| Measured group | Recorded reviewed lines / total | Reviewed | Remaining or unrecorded |
| --- | --- | --- | --- |
| Active implementation/configuration, 182 files | 67,691 / 67,691 | 100.00% | 0 lines in this reading inventory |
| Tests/fixtures, 98 files | 9,520 / 41,011 | 23.21% | 31,491 lines |
| Reference source, 21 files | 0 / 9,506 | 0.00% | 9,506 lines |
| Overall, 301 files | 77,211 / 118,208 | **65.32%** | **40,997 lines / 34.68%** |

This chunk adds **8,229 deduplicated documented lines**: 2,857 active and 5,372 test/fixture lines. The active source/configuration reading inventory is closed for this fixed snapshot. This includes comments, declarative locks and parsed opaque hash entries; it measures physical-source inspection, not elapsed work, defect detection completeness, behavior combinations or security assurance. The overall test/reference remainder and explicit unpromoted leads remain real review work. Per-file ranges/evidence are in `/private/tmp/refinix-review-coverage.json`; installed dependencies, binaries, upstream licensing/vulnerability evidence and native/device/release acceptance have separate boundaries.

- Polkit still restricts fixed install paths/arguments, local active authorisation and allowed operation modes. Builder root ownership and py2app staged/isolated source boundaries remain source-present; no new privilege or packaging finding was established. The legacy Python setup command and managed public packaging path were distinguished.
- Runtime/engine/tool pins and public trust roots were read as declarations. Release lock parsing covers three pins and 161 unique per-package SHA-256 values (cffi100,cryptography59,pycparser2); opaque list parsing does not establish upstream authenticity, full licences, current vulnerabilities or installed ABI behavior. Session 17's upstream comparison is historical evidence, not repeated here.
- Conditional UDisks allocation/receipt lead remains unpromoted: `sandbox_local.py:328-336` records the device after loop setup returns; cleanup at `289-312` cannot identify an attachment without that receipt. Native timeout/allocation and owner-recovery semantics remain unverified. No ambiguity payload/native allocation was executed. Existing R07 concurrency and other sandbox findings retain their IDs.
- The earlier proposal-busy-marker/persistence interleaving and newline-diff lead remain unpromoted; this chunk does not fabricate a concrete failure. All older retained findings keep their recorded dispositions; no claim is made that every finding was freshly rerun.
- New retained findings: R67 and R68, both P2. Cumulative total **67 (5 P1, 62 P2)**, R01 withdrawn/unresolved. Remaining test/reference inspection, upstream dependency/model evidence and native/device/package/release acceptance stay open. Physical source-reading coverage is an inventory measure; correctness, repair and security acceptance require their own evidence.

### PR continuation and final verification

The current request authorises updating the single existing PR #88 with this source-preserving Session 18 record and refreshed description. Fresh prepublication reads confirmed no duplicate Session 18 comment and no intervening title/body/ref change since inspection.

- Published [Session 18 continuation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6639711142), 18,138 characters, and the 5,734-character updated description reporting 67 findings, current source-reading coverage, actual checks and the missing-build-dependency failure. Prepared Markdown/JSON equality checks passed; metadata payload contained title/body only.
- Used the existing authenticated GitHub CLI after approved network access because the connector's write access had previously returned 403. No repeated connector write, login/key request, dependency installation, new PR or source commit/push was required.
- Fresh connector reads matched the posted comment, description and title exactly against the prepared payloads. Discussion has seven entries with exactly one Session 18 continuation. PR remains open/draft/unmerged, `mergeable=false`, with unchanged head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed report file. Its diff remains Session 06; the current 67-finding record is in continuation discussion. No independent verdict is inferred from publication.
- Prepublication record checks passed: Sessions 01–18/R01–R68 once, 67 retained (5 P1, 62 P2), unique ledger entries/anchors and clean whitespace/newlines. Historical coverage totals reproduced exactly; 8,229 additional deduplicated lines and per-file range/arithmetic checks passed. Git reads retained only the existing report/two dirty ledgers, no staged changes and unchanged `aditya`/HEAD/source tree. Final publication-record verification follows the same read-only checks; no additional test suite was required for metadata publication.
- Final publication-record checks passed after recording the remote outcome: `git diff --check`, current finding/session/ledger/whitespace checks, recomputed 77,211 reviewed/40,997 remaining source-line totals, exact dirty-path/index checks and unchanged branch/HEAD/tree. The per-file measurement remains conservative; unresolved range references were excluded Markdown authorities only. Native/device/release evidence remains open.

## Session 19 — 5 November 2026 — Efficient remaining-test review and bounded proofs

Requested: continue the remaining review efficiently; the user reports 36% of a five-hour limit remaining, then says "continue" during execution. That is a prioritisation constraint, not a measured account-quota observation by the agent. Three fresh subagents receive independent test-domain chunks; two extend their completed domain review while the parent validates findings. Previously covered application source is revisited only for concrete leads. No broad suite is rerun. Review only; application source, protected documents, source commits/branches/index and existing dirty records are preserved. GitHub writes require explicit current-message permission under AGENTS.md; this continuation is recorded locally.

### Exact coverage completed or deepened

| Chunk | Source inspected | Evidence boundary |
| --- | --- | --- |
| Documents and OCR tests, delegated | Complete `backend/coordinator/test_documents.py:1-1830`, `backend/coordinator/test_approval_note.py:1-1350`, `backend/coordinator/test_document_generation.py:1-836`, `backend/coordinator/test_document_intent.py:1-394`, `backend/coordinator/test_ocr.py:1-1146`, `backend/coordinator/test_pdfrender.py:1-560`; fixture helpers `backend/coordinator/test_execution4a.py:1-170`; selected `backend/coordinator/docflow.py:1-85,126-181,319-714,1280-1314,1341-1465`, `backend/coordinator/server.py:2185-2248,2740-2885` | 6,116 complete assigned test lines, including rereads. Native Quartz/PDFium/OCR/model cases were read, not run. Citation resolution proves supplied identity/page linkage, separate from semantic truth. Sequential renderer tests do not counter R56. |
| Model/runtime admission tests, delegated | Complete `backend/coordinator/test_model_runtime.py:1-2081`, `backend/coordinator/test_models.py:1-843`, `backend/coordinator/test_engine.py:1-1038`, `backend/coordinator/test_provisioning.py:1-413`, `backend/coordinator/test_readiness.py:1-137`, `backend/coordinator/test_reasoning.py:1-400`, `backend/coordinator/test_context.py:1-124`; connected `backend/coordinator/provisioning.py:1-309,345-652`, `backend/coordinator/admission.py:1-205,207-245`, `backend/coordinator/models.py:770-865,1053-1121`, `backend/coordinator/server.py:730-775,969-999,1365-1442`, `backend/coordinator/local_engine.py:140-226,285-428` | 5,036 complete assigned test lines. No suite/live runtime/model/download/host process. Identity/profile fingerprint checks counter the tentative self-test-version-staleness lead. |
| Update/recovery tests, delegated | Complete `desktop/test_deb_root.py:1-625`, `desktop/test_update_apply.py:1-752`, `desktop/test_lifecycle.py:1-643`, `desktop/test_review_fixes.py:1-325`, `desktop/test_install_flow.py:1-200`, `desktop/test_update_windows_native.py:1-178`, `backend/coordinator/test_update_install.py:1-417`, `backend/coordinator/test_update_quiesce.py:1-116`, `backend/coordinator/test_recovery.py:1-338`, `backend/coordinator/test_ownership_admission.py:1-425`; complete production rereads `backend/coordinator/recovery.py:1-362`, `backend/coordinator/ownership.py:1-160`; selected `desktop/update_apply.py:1-244,313-364,444-615,653-833,836-985`, `backend/coordinator/db.py:75-215,704-748`, `desktop/shell.py:747-859`, `desktop/refinix.py:1-127` | 4,019 complete assigned test lines. Native/HTTP/installer test definitions are source evidence only. One temporary-state fake-helper proof ran; no actual helper process or database was created. |
| Retained worker/dispatch tests, same delegated reviewer | Complete `backend/worker/test_executor.py:1-1307`, `backend/worker/test_packages.py:1-345`, `backend/worker/test_validation.py:1-594`, `backend/worker/test_worker_app.py:1-614`, `backend/worker/test_worker_runtime.py:1-155`, `backend/coordinator/test_dispatch.py:1-1050`; selected `backend/worker/jobspec.py:145-284`, `backend/worker/packages.py:200-444`, `backend/worker/executor.py:66-220` | 4,065 complete assigned test lines; no imports, suites, Redis/Kubernetes/runtime or host operation. Immediate output, manual heartbeat advancement and simplified deletion interfaces preserve earlier test-evidence limits. API-reported image identity alone did not establish another authenticity defect. |
| Remaining frontend tests and support fixtures, parent | Complete `frontend/app/test-models-card.cjs:1-686`, `frontend/app/test-control-centre.cjs:1-615`, `frontend/app/test-update-control.cjs:1-376`, `frontend/app/test-proof-card.cjs:1-302`, `frontend/app/test-rendering.cjs:1-360`, `frontend/app/fixture.js:1-240`, `frontend/app/fixture.html:1-120`, `backend/coordinator/fake_ollama.py:1-47`, `backend/coordinator/fake_llama_server.py:1-127`; actual pairing cleanup `frontend/app/app.js:4896-4928` | 2,873 complete test/support lines including rereads. No Node suite, fixture page, test server, browser or model execution. Pair-form tests do not actually submit the form, but the production finally block clears both fields; that assertion gap was not promoted as a product defect. |

Complete assigned reads total 22,109 lines including previously reviewed spans; this is not added as 22,109 unique lines. Partial production/citation/helper reads retain their stated limits. The existing R03–R05/R06/R08–R11/R15/R17–R23/R34–R39/R43–R49/R50–R58/R61–R63/R67 were checked for overlap without relabelling all old findings freshly validated.

### R69 — P2 — An interrupted helper copy is reused until update recovery blocks

- Exposure: standalone update handoff/recovery; the `copytree` fallback exists on supported Windows/Linux and where native cloning is unavailable.
- Source: `desktop/update_apply.py:322-332,475-489,565-591`; shell failure handling `desktop/shell.py:828-835`; packaged launch refusal handling `desktop/refinix.py:37-48,106-123`.
- Trigger: copying the known-good application to the helper directory fails or is interrupted after creating that directory but before its executable/dependencies are complete. The transient copy problem is removed and the user launches the intact old application again.
- Evidence: `hand_off` checks only `clone.exists()` before deciding to skip cloning. `_helper_source` can select the intact original installation, but `hand_off` still reuses the incomplete destination. Launch recovery increments `resume_count` on each retry; two failed helper launches reach the existing blocked-state guard on the third launch. The shell explicitly states that the next launch resumes after a failed handoff.
- Consequence: an otherwise intact installation cannot open the workspace through its normal startup path and needs manual recovery, even though replacement never started. No installation corruption, user-data loss, native reproduction or privilege expansion is claimed.
- Counterchecks: absent destinations take the clone branch and complete existing helpers can be spawned; these are source counterchecks, not additional executed cases. Existing crash fixtures generally begin after successful handoff or supply a complete helper. R22's privileged Debian state trap and R39's engine-process ownership issue have different triggers and guards.
- Minimal correction recommendation: publish a complete helper atomically from a temporary sibling, and validate/repair an incomplete unpublished helper from the known-good source before consuming another resume. Preserve fail-closed handling when installation/data state is actually uncertain.
- Executed evidence: a delegated temporary-directory fake-clone/fake-spawn scenario and independent parent rerun observed one initial interrupted clone, two failed helper starts without recloning, then `proceed=False/state=blocked`. Clone calls=1, fake spawn calls=2; original fixture executable unchanged and no database created. No real process, installer or native cloning ran.

### R70 — P2 — Reference-conflict validation rejects explicitly cautious statements as settled judgments

- Exposure: standalone inspection approval-note parsing when report/reference identities conflict.
- Source: `backend/coordinator/docflow.py:616-636,1439-1452`; refusal propagation `backend/coordinator/server.py:2232-2238,2784-2789`.
- Trigger: an otherwise structurally valid, cited note says that the governing document is not established, or that no compliance conclusion can be drawn until the identity is confirmed.
- Evidence: `_APPLICABILITY_CLAIM` matches bare `governing`/`compliance` as well as actual limit judgments. The conflict guard treats every match as a settled outcome. It rejects "The governing document is not established; confirm the procedure before judging the inspection" and "No conclusion on compliance can be drawn until reference identity is confirmed" with `unresolved_reference`. That code is a refusal, not one of the format-repair opportunities.
- Consequence: compliant uncertainty wording can fail the workflow without an artifact, while the error incorrectly says the note states the outcome as settled. This is a false-positive refusal, not evidence that unsafe applicability claims are accepted.
- Counterchecks: a statement quoting what the supplied procedure says remains accepted; a genuinely settled compliance statement remains refused. Citation structure/page resolution is valid in all controls. The correction must also continue to reject text that acknowledges uncertainty and then makes a contradictory conclusion; a blanket negation exemption would be unsafe.
- Minimal correction recommendation: distinguish explicit unresolved-identity/no-conclusion language from an actual applicability judgment, with narrow positive/negative controls, preserving strict citation/refusal and contradictory-claim checks.
- Executed evidence: delegated and parent standard-library characterizations compile the exact production parser/helper AST bodies and actual citation resolver. Four cases consistently observe one safe quotation accepted, two safe uncertainty statements refused, and an unsafe settled statement refused. Conflict detection itself is supplied as an already established fixture; no model, extraction, native PDF/OCR or end-to-end artifact generation was executed.

### R71 — P2 — A model download follows an HTTPS redirect after Cancel was accepted

- Exposure: standalone model setup/provisioning, initiated by the user.
- Source: `backend/coordinator/provisioning.py:97-108,282-295,388-431,519-551`; existing cancellation fixture `backend/coordinator/test_provisioning.py:244-262`.
- Trigger: Cancel is accepted while a model-file request returns redirect headers. The worker then decides whether to drain/follow that response. A related case cancels while a response iterator is waiting for its next body chunk.
- Evidence: Cancel sets an event. The redirect loop drains/releases and follows another HTTPS target without a cancellation checkpoint. The body loop checks the event only after `response.stream(CHUNK)` returns a chunk. The single provisioning worker does not advance queued operations until the current work exits. The default pool has connect/read timeouts, not an application-level cancellation mechanism.
- Consequence: a subsequent model-file GET starts after cancellation was acknowledged; a pending body read can keep the operation active and delay queued setup work. The latter timing is a source inference plus bounded fake observation, not a reproduced real-network delay or violation of a promised numerical deadline.
- Counterchecks: a queued operation is removed before starting; once the scripted body iterator yields, cancellation finishes and installs nothing. Redirect count, HTTPS admission, pinned-byte verification and staged retention retain their own protection. The fresh default pool counterchecked/rejected an earlier unread-connection-reuse corruption theory. This differs from R34's Browse UI visibility and R55's worker lease renewal.
- Minimal correction recommendation: check cancellation before further response/redirect work and before starting another request, and make pending transport waits cancellation-aware with bounded cleanup. Preserve resume hashing, staged bytes, integrity and serial admission; do not silently treat cancellation as successful installation.
- Executed evidence: two unique scripted-transport cases passed in the delegated saved proof and parent rerun. The first acknowledged Cancel while a bounded fake iterator stayed running, then finished cancelled after the test released it. The second recorded a new GET to the redirect after the acknowledged cancellation. Neither installed a model. The initial one-case in-memory run repeats a saved case and is not an extra unique test. No real network, asset, runtime or queue latency was exercised.

### Executed checks, efficiency and counterchecks

| Executor / command | Observed result | Boundary |
| --- | --- | --- |
| Parent: `PYTHONPATH=/Users/adityatadge/Documents/GitHub/AegisForge python3 -B /private/tmp/refinix-session19-helper-clone-characterization.py` | Expected interrupted-copy/two-retry/blocked outcome; all assertions completed | Temporary owned lock/journal and fake clone/spawn; no database, helper process or installer. |
| Parent: `python3 -B /private/tmp/refinix_s19_reference_uncertainty.py` | Four expected parser/control outcomes; assertions completed | Exact extracted pure production bodies, constants and resolver; no application/native/model import. |
| Parent: `PYTHONPATH=. .venv/bin/python -B /private/tmp/refinix-session19-provisioning-cancel.py` | 2 passed, exit 0 | Existing synthetic catalogue/transport/temp-data fixtures; bounded thread/event waits, no real connection or model. |
| Delegated | Same helper/parser scenarios and saved two-case cancellation proof observed before parent reruns | Corroborating executions, not extra unique cases. No existing broad suite was run by any reviewer in this session. |

The parent independently read the local urllib3 **2.8.0** `HTTPResponse.stream` implementation/documentation, matching the runtime pin: requested-byte reads can block until content/closure. The delegated reviewer additionally read local `response.py:810-832,1031-1081,1262-1294,1309-1319` and `connectionpool.py:262-298`. The default interpreter's package is under `/Users/adityatadge/.local/share/agent-reach/venv/lib/python3.14/site-packages/urllib3`; `.venv` lacked urllib3 for that inspection, so no install was attempted. This is library-source semantics, not live transport reproduction.

- No suite was rerun solely to accumulate passing counts. Native/model/HTTP/installer/server definitions were read as code and never treated as execution. Broad earlier results retain their existing sessions and environment failures.
- Test names that overstate their assertions were treated as evidence limits. The pairing-field tests only inspect wiring/fields, while real code has a clearing finally block. Profile/runtime fingerprints invalidate obsolete self-tests. Renderer and proof-card fixtures distinguish unavailable from zero and observed from enforced. No generic missing-test or semantics-of-citation finding was added.
- UI fixture HTML contains an obsolete literal tail after its external module element. It is development-only and excluded with `fixture.js` by `desktop/packaging_plan.py:94`; this source observation was not promoted into a packaged-app script-injection finding. Fake runtime modules are test support and were not launched.
- UDisks allocation/receipt, proposal busy-marker/persistence and missing-newline diff leads remain unpromoted with their earlier evidence limits. No dependency/license/native/device acceptance was inferred from these test reads.

### Coverage and publication preparation — initial 5 November checkpoint

Session 18's fixed 118,208-line/301-file denominator and 67,691-line active inventory are preserved. The reproducer's `--through-session18` mode exactly reproduced the frozen Session 18 group totals before recomputing this session. Current documented coverage is **97,034/118,208 lines (82.09%)**, with **21,174 lines (17.91%) remaining/unrecorded**. That adds **19,823 deduplicated recorded lines**, without counting repeated source reads or characterization reruns twice. Tests/fixtures are now 29,343/41,011 (71.55%), leaving 11,668 lines; reference code remains 9,506 unread/unrecorded lines. The active source/configuration inventory remains covered for the fixed snapshot. Source-only test inspection is not test execution, and physical reading coverage does not establish correctness/security/native/device/release acceptance. Per-file evidence remains in `/private/tmp/refinix-review-coverage.json`; the prior result is preserved as `/private/tmp/refinix-review-coverage-session18.json`.

New retained IDs R69–R71 are three P2 findings. Cumulative total **70 (5 P1, 65 P2)**; R01 remains withdrawn/unresolved. Application source and protected docs remain unchanged. Session 19 is local: last published continuation from this audit is Session 18. The current user asks to continue the review but supplies no new explicit GitHub-write instruction under AGENTS.md section 4.

Prepared reviewable publication payloads are `/private/tmp/refinix-review-session19-VC0LNd/continuation.md` with exact `comment.json` (16,474 characters), and `pr-description.md` with exact `pr-update.json` (5,184 characters). JSON/Markdown equality passed; metadata fields are title/body only. Public-comment preparation omits the user's private rate-window statement. No GitHub write was attempted; current-message publication permission is the remaining checkpoint for these payloads. Local record/coverage/source-preservation checks are recorded after execution below.

Observed final checks passed: `git diff --check`; Sessions 01–19/R01–R71 once; 70 retained findings (5 P1,65 P2); unique new ledger headings/anchors; clean whitespace/final newlines; exact prepared payloads; prior coverage groups reproduced and 19,823 new deduplicated lines/per-file complementary ranges verified. Git reads show only the existing report/two ledgers dirty, no staged changes, unchanged `aditya`/HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`/tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. The post-chunk measurement is preserved as `/private/tmp/refinix-review-coverage-session19.json`. Review and native/device/upstream acceptance remain open within the recorded boundaries.

### Session 19 publication and requested memory handoff — 5 November 2026

- The user explicitly answered "yes and add that to memory i'll continue with the review in next chat". Published the prepared [Session 19 continuation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6665565931), 16,474 characters, and the prepared 5,184-character PR description. Title remains `docs(review): consolidate codebase findings (DO NOT MERGE)`; no content/scope expansion or source commit/push.
- Existing authenticated CLI completed the authorised writes because the connector's write access had previously been denied. Fresh connector reads matched comment/description/title exactly against the approved local payloads. There are eight discussion entries and exactly one Session 19 continuation. PR remains open/draft/unmerged, `mergeable=false`, head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one report-file diff unchanged.
- At the user's request, added exactly one new memory update note: `/Users/adityatadge/.codex/memories/extensions/ad_hoc/notes/20261105T181043Z-refinix-review-session19.md`. It records the dated baseline, cumulative IDs/counts, publication URL/state, coverage denominator/method/remaining categories, scratch-artifact fallback, review/permission boundaries and next-chat resume point. Exclusive creation and byte-for-byte readback against the prepared note passed. Existing global memory files were not edited.
- No review suite or native/model/runtime/device/host check was rerun for this publication/memory action. File diff remains Session 06; current findings are in continuation discussion. Publication/memory persistence supplies no implementation or acceptance evidence. Final local-record checks follow the same read-only consistency boundaries.
- Final publication/handoff checks passed: tracked-record whitespace, Sessions 01–19/R01–R71 uniqueness, 70 retained (5 P1,65 P2), publication ledger anchors/newlines, exact saved-note bytes and coverage checkpoint. Exact dirty-path/index/branch/HEAD/tree checks show source preserved and only the existing report/two ledgers dirty. Next-chat continuation starts from this dated checkpoint and refreshes source/PR state.

## Session 20 — 5 November 2026 — Remaining coordinator, tooling and fixture tests

Requested: “Continue the Refinix review from Session 19.” The user then explicitly allowed focused offline checks using pure functions, fakes and temporary data. This continuation follows the cumulative report and frozen remaining-range inventory; one agent performs the review under the current no-delegation rule. Review only: no application fixes, protected-document edits, source commits/pushes, installations, downloads or live model/runtime/device/worker/host changes. Prior findings and dirty records are preserved. GitHub publication needs explicit current-message permission under AGENTS.md section 4.

### Baseline and publication state

Fresh Git reads retain branch `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44` and tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. Only the pre-existing cumulative report and two ledgers are dirty; the index is unchanged. Fresh connector metadata for [PR #88](https://github.com/prachi-satbhai0741/Refinix/pull/88) reports open/draft/unmerged, `mergeable=false`, head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed report file. Its description still records Session 19/70 findings; this metadata read is not a new exact-comment-content verification or an independent finding verdict. No remote write was attempted.

### Exact source coverage completed or deepened

The following completes all 45 test/fixture files with gaps at Session 19. Ranges identify this session's reads; previously recorded spans are unioned rather than counted twice. Truncated output was followed by targeted reads before full coverage was credited.

| Area | Source inspected | Evidence boundary |
| --- | --- | --- |
| Coordinator authority, conversations and local state | Complete `backend/coordinator/test_approvals.py:1-425`, `backend/coordinator/test_conversations.py:1-227`, `backend/coordinator/test_coordinator.py:1-552`, `backend/coordinator/test_credentials.py:1-443`, `backend/coordinator/test_identity.py:1-355`, `backend/coordinator/test_paths.py:1-439`, `backend/coordinator/test_c10.py:1-365`, `backend/coordinator/test_reliability.py:1-127`, `backend/coordinator/test_observer.py:1-148`, `backend/coordinator/test_sandbox_probe.py:1-64` | Tests were inspected as code. Only the 28 conversation tests were run here. Credential APIs, actual process/socket observation and host prerequisite probes were not executed. The C10 concurrency fixture changes database attempts directly; it is not execution of two real model/worker workflows. |
| Desktop surface and Code/document integration tests | Complete `backend/coordinator/test_desktop_surface.py:1-644`, `backend/coordinator/test_execution4b.py:1-342`; remaining `backend/coordinator/test_execution4a.py:171-935`, `backend/coordinator/test_execution4c.py:136-833`; Windows gaps `backend/coordinator/test_repo_windows.py:23-43,165-231,250-535,603-606` | Native PDF, loopback HTTP, filesystem race and fake-Windows definitions were read, not run. Existing Windows fake sharing semantics do not supply native evidence against R48. Local unvalidated Apply remains explicitly labelled and distinct from sandbox-tested Apply. |
| Update, release and qualification contracts | Complete `backend/coordinator/test_app_archive.py:1-240`, `backend/coordinator/test_updates.py:1-304`, `backend/coordinator/test_updates_beta.py:1-530`, `backend/coordinator/test_release.py:1-149`, `backend/contracts/test_qualification.py:1-147` | Read throwaway-feed, archive, rollback, maturity and qualification assertions. No suite, keys, package, installer, native seal, old-source subprocess or TUF/network journey was executed here. A test fixture's claimed outcome is not a current observed result. |
| Desktop build controls | Gaps `desktop/test_build.py:1-149,235-452,496-576,603-619,651-680,689-781`; complete `desktop/test_engine_fetch.py:1-60`, `desktop/test_qualify_control.py:1-77` | No build, interpreter/tool probe, download, native signature, qualification control server or fixture Git operation. The checkout tests contain isolated Git writes and were not included in execution permission. |
| Retained deployment controls | Complete `deploy/k3s/host/test_guard.py:1-486`; manifest-test gaps `deploy/k3s/test_manifests.py:77-169,306-847`; complete production reread `deploy/k3s/host/aegisforge-guard.sh:1-276` | Read rule ordering, paired-address admission, removal, network-policy composition and probe assertions. No firewall/systemd/Kubernetes/probe command or guard subprocess was run. Text/regex checks do not establish API admission or combined NetworkPolicy behavior; earlier R36/R37 remain distinct. |
| Synthetic C07 fixture and generator | Complete `fixtures/c07/code/expected.json:1-50`, `fixtures/c07/code/pumpcheck/pumpcheck/__init__.py:1-1`, `fixtures/c07/code/pumpcheck/pumpcheck/limits.py:1-27`, `fixtures/c07/code/pumpcheck/tests/test_limits.py:1-38`, `fixtures/c07/documents/expected.json:1-271`, `fixtures/c07/documents/inspection-report.txt:1-55`, `fixtures/c07/documents/sop-mech-014.txt:1-55`, `fixtures/c07/make_scan.py:1-209`, `fixtures/c07/provenance.json:1-67`, `fixtures/c07/rehash.py:1-46`, `fixtures/c07/test_fixtures.py:1-382` | The fixture comparison is deliberately wrong and must remain broken. The synthetic scan/repair/provenance apparatus was inspected, not generated, rehashed or executed. No PDF image/pixel/OCR quality or fixture hash equality was freshly established. |
| Operator/CI tooling tests | Complete `scripts/test_build_site.py:1-212`, `scripts/test_ci_apt.py:1-68`, `scripts/test_od03_parser.py:1-240`, `scripts/test_qualify_execution.py:1-123`, `scripts/test_qualify_sandbox.py:1-43`, `scripts/test_refinix_launcher.py:1-99`; gaps `scripts/test_release_assemble.py:1-178,214-250`, `scripts/test_verify_public.py:31-149,194-195`, `scripts/test_workflows.py:49-167,251-361` | No APT, service launcher, website export, public download, native journey, sandbox, feed-signing or workflow operation. Fakes and source-string checks are narrower than the real commands their test names describe. |
| Connected production counterchecks | `backend/coordinator/db.py:1-100,985-1118,1470-1640`; `backend/coordinator/code_service.py:1750-1915`; `backend/coordinator/server.py:3586-3605,4418-4432`; `frontend/app/app.js:1110-1240,1560-1753,1840-1955`; `scripts/od03_runtime_comparison.py:1-85,112-280,328-435` | Revisited only connected behavior and candidate controls. Existing draft-write serialization was located through a focused source search; the report does not claim an additional complete frontend read. These active-file lines were already in the fixed coverage union. |

### R72 — P2 — Saved-conversation search misses non-ASCII case variants

- Exposure: standalone conversation search over saved titles and message bodies, on the ordinary coordinator database path. No model or worker is needed.
- Source: `backend/coordinator/db.py:1033-1058,1060-1066`; coordinator/HTTP wiring `backend/coordinator/server.py:3597-3599,4426-4427`; displayed empty result `frontend/app/app.js:1720-1731`. Existing test split: `backend/coordinator/test_conversations.py:75-81`.
- Trigger: save a conversation titled “Équipement de pompe” and search for “équipement”, or save a message containing “Δοκιμή βαλβίδας” and search for “δοκιμή”. Matching with the original capital letters works; changing just the initial non-ASCII letter's case yields no result. ASCII “Valve” / “valve” works.
- Evidence: both SQL predicates delegate case matching to plain SQLite `LIKE`; the Python `.lower()` happens only after SQL has selected rows, while constructing snippets. It cannot recover a row already filtered out. The function's stated behavior is literal, case-insensitive search, and the product contract retains literal-Unicode search. This finding concerns case equivalence, not accent removal, transliteration or a new search/ranking feature.
- Consequence: an ordinary case-insensitive search can incorrectly report that no saved conversation matches. Saved content remains intact and can still be reopened through history or found using its original letter case. No data loss, cross-workspace disclosure or native browser failure is claimed.
- Counterchecks: the actual existing 28-test conversation module passed. It checks exact Marathi substrings and ASCII case changes separately, so it does not contradict the two Unicode case misses. Separate temporary-state controls found same-case accented/Greek text, ASCII case changes, Marathi substrings and literal `%`/`_`, while unsent drafts remained excluded. R59 is request/list-state ordering and remains a separate finding.
- Minimal correction recommendation: use consistent Unicode-aware case matching for both saved fields and the query, preserving literal wildcard treatment, Chat-only scope, result limits and original-text snippet locations. Reuse the existing database/search path; no external search service is needed. Add regression cases combining non-ASCII letters with case changes in both titles and message bodies.
- Executed evidence: the saved characterization `/private/tmp/refinix-session20-unicode-search.py` invokes the real `db.connect`, `create_chat`, `add_message`, `search` and draft functions against an isolated temporary SQLite database. Eight query cases plus one draft-exclusion control observed the expected current outcomes; assertions completed with exit 0. Socket connects and subprocess creation were guarded to fail. Production application source and canonical user data were untouched. These assertions characterize a current defect and controls; they do not verify a repair or an actual browser/native journey.

### Executed checks and rejected or conditional leads

| Command | Observed result | Boundary |
| --- | --- | --- |
| `.venv/bin/python -B -m unittest backend.coordinator.test_conversations -q` | 28 passed, exit 0 | Real database functions with synthetic temporary state. No coordinator server, runtime, worker, host change or network. |
| `PYTHONPATH=. .venv/bin/python -B /private/tmp/refinix-session20-unicode-search.py` | Eight query cases and one draft-exclusion control matched current expected outcomes; exit 0 | Two non-ASCII case misses, six positive query controls, saved-state assertions, guarded socket/process operations. This is defect characterization, not a fix. |

- Approval binding/recovery and local Code tests cover important controls: exact target/digest, durable authority, rechecking edited targets, backups before writes, refusing missing/corrupt backups, partial-write reporting and refusing to overwrite later human edits during Undo. Source definitions are evidence about what is asserted, not fresh successful executions of those suites.
- The apparent stale-draft ordering lead was not retained: the frontend chains draft writes through `draftWrites`, waits before loading/submitting and uses exact submitted-value clearing; the database also refuses to recreate deleted chats. Current authorization covers no multi-window requirement expansion. Chat deletion explicitly removes document sources/pages and, when roots are supplied, attachment/artifact files; no generic orphan-file finding was added.
- The misleading macOS credential test name does not refute R14: its own assertion requires the reversible hex secret in argv. The Windows containment tests use fake kernel behavior; they do not resolve R48's native sharing premise.
- Guard rule replacement is not atomic and reconstructs removal specs from current settings. This remains a conditional operator lead: no active-listener failure or network exposure was reproduced, and the units order protection before listener startup. No additional network-boundary finding is promoted from source/test gaps alone.
- OD-03's Ollama parser checks metric truthiness rather than the stronger type/finite validation used by its OpenAI-compatible parser. That asymmetry was inspected but not promoted as another P2 without a realistic invalid-metric trigger or demonstrated impact on supported benchmark evidence. No live benchmark was run.
- Earlier UDisks allocation/receipt, busy-marker/persistence and missing-newline-diff leads remain unpromoted. Existing findings were checked for overlap where relevant, not all revalidated or relabelled freshly reproduced. Upstream licensing/vulnerability/model, native/device/package/release evidence remains open.

### Coverage checkpoint and next scope

The fixed Session 18/19 denominator remains **118,208 lines across 301 files**. This session completes **11,668 additional deduplicated test/fixture lines**: all 98 files in that group now have recorded reading coverage, **41,011/41,011 lines**. Active source/configuration remains **67,691/67,691 lines across 182 files**. Overall recorded coverage is **108,702/118,208 (91.96%)**, with **9,506 lines (8.04%) remaining/unrecorded** across 21 website/design/reference files. This is physical source-reading coverage, not test coverage, a correctness/security verdict, an estimate of remaining effort or release acceptance.

The remaining group includes the website's actual export inputs (`frontend/design/site.html`, `site.css`, `docs.html`, `docs.css`) as well as design mockups and `docs/workflow-diagram.html`. Its inventory label does not mean every file is unused or irrelevant. Continue through those inputs, reconciling their public claims with current product/release truth; then challenge retained findings and define a coherent repair/verification scope before implementation. Binary/media files, Markdown documents/templates and upstream assurance are excluded from this numerical denominator and have not thereby passed review.

Cumulative total: **71 retained findings (5 P1, 66 P2)**; R01 remains withdrawn/unresolved. Session 20 is local, with latest published discussion still Session 19. No global memory update was requested or made. Final record/coverage/source-preservation checks are appended after execution below.

Observed final checks passed: `git diff --check`; Sessions 01–20 and R01–R72 uniqueness; 71 retained findings (5 P1,66 P2); ledger headings/anchors, whitespace and final newlines; exact frozen Session 19 group reproduction; all 301 per-file complementary ranges and 11,668 newly recorded lines. The Session 20 coverage snapshot is `/private/tmp/refinix-review-coverage-session20.json`; the temporary reproducer now supports `--through-session19`. Exact Git status/index/branch/HEAD/tree checks confirm only the existing report/two ledgers dirty and unchanged application source. No further application suite or live check ran for these record-only updates.

## Session 21 — 6 November 2026 — Website export, design/reference inventory completion

Requested: “alright continue.” This continues the existing review-only scope and the focused offline pure/fake/temporary-data permission granted in Session 20. One agent completed the remaining fixed-inventory reads and challenged concrete leads against the production path. No application fix, protected-document edit, Git/GitHub write, publication, global-memory update, installer, download or live model/runtime/native/browser/device/worker/host operation occurred. Fresh allowed Git reads retain `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46` and the pre-existing dirty report/two ledgers only. PR metadata was not refreshed this session; the latest remote observation remains Session 20.

### Exact source coverage completed or deepened

All 21 files with unrecorded ranges at Session 20 were read in full, including CSS comments and inline scripts. Larger files were read in bounded spans; no truncated output, index, search hit or execution result was substituted for reading their bodies.

| Area | Source inspected | Evidence boundary |
| --- | --- | --- |
| Actual website/manual export inputs | Complete `frontend/design/site.html:1-1289`, `frontend/design/site.css:1-2166`, `frontend/design/docs.html:1-832`, `frontend/design/docs.css:1-555` | These four are public-site inputs, not merely discarded mockups. Interaction, responsive/reduced-motion rules, visible sample/future labels, release links and setup/model claims were inspected. No live site, browser rendering, media playback or accessibility journey was run. |
| Shared design reference | Complete `frontend/design/tokens.css:1-349`, `frontend/design/app.css:1-734`, `frontend/design/shell.js:1-126` | Theme/layout tokens and static navigation reference. Application styles are a separately owned derived copy; this is not evidence that the app imports the design folder at runtime. |
| Chat and Code design surfaces | Complete `frontend/design/chat.html:1-283`, `frontend/design/chat.css:1-212`, `frontend/design/code.html:1-282`, `frontend/design/code.css:1-109` | Static reference content/interaction only. Source labels and packaging/export boundaries were checked before considering sample data as a product claim. No model, terminal, sandbox or code write executed. |
| Control and Documents design surfaces | Complete `frontend/design/control.html:1-420`, `frontend/design/control.css:1-145`, `frontend/design/documents.html:1-321`, `frontend/design/documents.css:1-162` | Static/sample cards, advanced controls, proof and layout. Actual production Settings and model selection were counterchecked separately. Sample profiles/measurements are not newly observed results. |
| Onboarding and pairing design surfaces | Complete `frontend/design/onboarding.html:1-252`, `frontend/design/onboarding-install.html:1-179`, `frontend/design/onboarding.css:1-257`, `frontend/design/pairing.html:1-175`, `frontend/design/pairing.css:1-156` | Sample setup/pairing screens, not packaged first-run evidence or current peer acceptance. No host installer, code pairing, network or device action. |
| Target workflow diagram | Complete `docs/workflow-diagram.html:1-502` | Explicitly labelled target workflow, not a completed-run record; its target/distributed infrastructure does not prove current Beta execution or contradict standalone Beta by itself. Protected document read only. |
| Export and production counterchecks | Complete reread `scripts/build-site.sh:1-181`; `scripts/test_build_site.py:1-110`; `desktop/packaging_plan.py:230-247`; `backend/coordinator/admission.py:1-220`, `backend/contracts/profiles.py:470-534`, `backend/coordinator/router.py:1-65,145-180,200-245,285-375`, `backend/coordinator/server.py:571-623,781-875`; `frontend/app/app.js:1088-1116,3657-3690`, `frontend/app/control.html:134-158`, `frontend/app/app.css:1-15` | Connected active/test lines were already in the union and add no new denominator credit. Pure functions and temporary site export are the only executed product/tool paths here; coordinator startup, engine launch, HTTP and browser behavior remain source-only. |

Current authorities were consulted for the setup/model and release boundary, including `docs/PROJECT.md:200-254`, focused current model-catalog principles and release first-install guidance. Requirements are distinguished from implemented behavior; the finding below is also supported by production source and bounded execution.

### R73 — P2 — The exported model guide still describes the retired setup and selection policy

- Exposure: public website/manual generated by the repository's actual website exporter, including export with Beta release metadata. This is ordinary first-install/model guidance, not an unused design mockup. No claim is made about the contents of a currently deployed website.
- Source: `frontend/design/docs.html:125-127,212-223,252-262,588-595`; landing page `frontend/design/site.html:357-361`; publication path `scripts/build-site.sh:124-132,153-176`.
- Trigger: generate the website with current Beta `release.json` metadata, then follow the manual's “What you need” or “Which models can I use?” guidance. The page describes itself as the current pre-release manual, rather than an explicitly version-pinned archive.
- Evidence: the manual says the current build uses Ollama with separately pulled models and managed setup is future Beta behavior; a model runs only for workflows tested end to end on named hardware; Auto is not enabled. The landing page similarly says Auto is on the way. The exporter replaces only the download section, copies the manual with a `site.html` link rewrite and does not version-gate these instructions. Thus the obsolete model guidance remains beside newly rendered Beta downloads.
- Implemented counterevidence: `backend/coordinator/server.py:571-580,593-623,820-869` derives compatible local candidates, supports fitted managed-engine settings without a measured preset and defaults selection to Auto. `backend/coordinator/admission.py:88-162`, `backend/contracts/profiles.py:477-508` and `backend/coordinator/router.py:300-374` permit compatible unmeasured local candidates and automatic task selection. `frontend/app/control.html:139-155`, `frontend/app/app.js:1088-1115,3673-3680` expose existing Ollama reuse, managed setup and Auto to users. The current product contract also explicitly requires these paths; it is not the sole implementation evidence.
- Consequence: users following the exported first-run guide are directed toward separately arranging Ollama and treating missing team measurements as a refusal; they are told to choose manually despite an available Auto control. This can prevent discovery/use of the intended managed setup and compatible local models and makes the manual disagree with the UI. No runtime admission bypass, forced download, model quality/fit claim, observed user abandonment or device failure is asserted.
- Counterchecks: the manual's pre-release warning limits maturity claims but does not explain the obsolete present-tense model rules. Preview/Beta/device-testing labels still render correctly; they do not select another manual. Other static mock pages are excluded by the exporter and normal application packaging, so their sample content is not promoted into additional packaged-product defects. Existing R58 is an actual manual-selection refusal, R49 is a context-preview mismatch and R68 concerns public minimum-OS verification; this is a separate exported-guidance failure.
- Minimal correction recommendation: refresh the two actual HTML inputs to describe existing Ollama reuse and managed setup, automatic assignment with optional manual pinning, and capability/locality/resource admission distinct from team-measured evidence. Keep honest limits and device/release status. Verify the exported visible guidance against the current UI/source; do not invent a broader compatibility or release guarantee. No source or protected documentation was changed by this review.
- Executed evidence: `/private/tmp/refinix-session21-site-characterization.py` copies the actual builder and four HTML/CSS inputs to temporary state, supplies 15 tiny synthetic referenced assets and synthetic Beta metadata, and runs the real builder there. Exported visible text retains all four obsolete guidance statements; download cards, pending-device label, exact non-download page content and asset bytes remain preserved. No other mock page is exported. The same script runs pure production admission/compatibility/router functions for fabricated unmeasured Ollama and llama.cpp observations: both admit local Chat and select it through Auto; incompatible decoder, remote locality, missing-vision and disabled-model controls refuse. These are source-path characterizations, not an installed runtime, real download, browser or live-website test.

### Executed checks and bounded counterchecks

| Command | Observed result | Boundary |
| --- | --- | --- |
| `.venv/bin/python -B -m unittest scripts.test_build_site -q` | 10 passed, exit 0 | Existing exporter tests use temporary source/assets/release fixtures and standard-library subprocesses. No site publication, downloaded package, model, browser or service. |
| `PYTHONPATH=. .venv/bin/python -B /private/tmp/refinix-session21-site-characterization.py` | Actual-input export assertions and both runtime-origin pure admission/Auto/control groups passed, exit 0 | The initial scratch attempt stopped before export on a fixture assertion comparing resolved `/private/var` paths with their `/var` alias; normalising that temporary containment check fixed the harness. Production files were not edited. Successful run used synthetic media/release data; process/network operations were forbidden during the pure model-function phase. |

- The public website's external-font references are separate from offline application loading. The application owns its copied styles and normal packaging roots at `frontend/app`; no silent application networking finding follows from a website font URL.
- Sample screenshots/proof/model cards and future capability descriptions were read in their presentation context. Packaging and export code counter the theory that arbitrary static design pages automatically ship as current application evidence. No false self-test-success finding was added from those samples alone.
- Website source has guarded theme persistence, intro load/error fallback, inert content behind the intro, reduced-motion handling, visibility/offscreen video pausing, manual Pause controls and keyboard tab behavior. These controls were inspected; visual/accessibility/media effectiveness is unverified without browser/device observation.
- The workflow diagram explicitly describes a target, not a run record. Its older phase/distributed details are not proof of a current release defect. Protected authorities remain unchanged.
- Prior UDisks allocation/receipt, busy-marker/persistence, newline-diff, guard-reapplication and invalid-benchmark-metric leads remain unpromoted. Reading all inventory lines does not turn those conditional leads into findings, rerun all retained findings or resolve their native/external assumptions.

### Reading inventory closure and next eligible scope

The fixed denominator remains **118,208 lines / 301 files**. This session adds exactly **9,506 deduplicated documented lines**, closing the website/design/reference group at **9,506/9,506 across 21 files**.

| Measured group | Recorded reviewed lines / total | Reviewed | Remaining or unrecorded |
| --- | --- | --- | --- |
| Active implementation/configuration, 182 files | 67,691 / 67,691 | 100.00% | 0 lines in this reading inventory |
| Tests/fixtures, 98 files | 41,011 / 41,011 | 100.00% | 0 lines in this reading inventory |
| Website/design/reference source, 21 files | 9,506 / 9,506 | 100.00% | 0 lines in this reading inventory |
| Overall, 301 files | 118,208 / 118,208 | **100.00%** | **0 lines / 0.00%** |

This is completion of the recorded physical-source reading inventory, not a claim that every reachable behavior or the whole repository has passed review. The denominator excludes Markdown/document templates, binary/media files, qualification artifacts, untracked files and installed/vendor/upstream dependencies. Historical partial reads of those excluded categories are not silently upgraded. Static review, focused fake checks, native/device observation, repair verification, independent re-review and release acceptance remain distinct.

Cumulative total: **72 retained findings (5 P1, 67 P2)**, R01 withdrawn/unresolved. Sessions 20–21 remain local; the last published checkpoint at the latest remote observation is Session 19. Application source, protected documents and earlier dispositions are preserved. The next coherent review scope is to challenge and prioritise retained findings into a bounded repair/verification proposal, distinguishing standalone Beta blockers, deferred worker/operator issues and human/native evidence prerequisites. No implementation, publication or blanket release clearance is implied by inventory closure. Final record, arithmetic and source-preservation checks are recorded after execution below.

Observed final checks passed: `git diff --check`; Sessions 01–21/R01–R73 once; 72 retained (5 P1,67 P2); new ledger headings/anchors and all three records' whitespace/final newlines. Existing historical duplicate ledger anchors match `HEAD` and were preserved. The frozen Session 20 groups and every per-file reviewed/remaining range reproduced exactly. All 301 current file complements are empty, with 9,506 additional deduplicated lines and 118,208 total reviewed; the 15 unresolved range references are unchanged excluded Markdown authorities. Snapshot: `/private/tmp/refinix-review-coverage-session21.json`; reproducer now supports `--through-session20`. Exact dirty paths, empty staged index, branch/HEAD/tree checks preserve application source and retain only the existing report/two ledgers. No additional product suite or live check ran for record-only completion.

## Session 22 — 6 November 2026 — Prioritised implementation handoff, planning only

Requested: “alright continue / do not fix only plan and priortize / claude is the one to understand and fix the issues.” The agent prepares the local review-to-implementation handoff; the implementing agent independently understands and confirms each issue before fixing it. This session performs no application fix, application-test execution, live/native/model/runtime/device action, protected-document edit, Git/GitHub write or external message. Only this cumulative report and the two append-only repository ledgers change. No new per-session handoff file, PR, chat or delegated task is created.

### Baseline, confidence and use of this handoff

- Audited application baseline remains `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`, current branch `aditya`. Source/test reading is complete for the fixed 301-file/118,208-line inventory. The denominator still excludes Markdown/templates, binaries/media, qualification artifacts, untracked files and installed/vendor/upstream dependencies; those categories have not received a comprehensive clearance.
- **72 retained findings, 5 P1 and 67 P2. No new finding, severity change, withdrawal reversal, independent acceptance or repair is recorded here.** This is planning from the accumulated source/countercheck evidence. Only selected high-impact ownership/containment/tool paths and current Beta authorities were revisited in production source this session; every finding was not freshly reproduced.
- In the tables, **S** means retained source/call-path evidence with no finding-specific execution establishing the trigger. **B** means a bounded characterization was previously observed in the report: pure functions, fakes or temporary data, sometimes accompanied by existing tests. It is historical evidence at this baseline, not a fresh Session 22 run, native acceptance or a passing repair. R61's passing existing package tests do not characterize aggregate fresh-package exhaustion, so its finding remains S.
- **R48 needs native Windows evidence before the traversal repair is selected/accepted.** Its P1 is a retained conditional boundary deduction requiring concurrent project-directory mutation rights; do not describe it as an executed leak or unconditional overwrite. R56's fake proves overlapping wrapper entry, not a native crash. R12 requires a hostile/compromised release record and affects the operator's writable files, not the in-app TUF path. R09/R10 affect deferred workers.
- Read the **local current report**, starting here and then each ID's original section plus later corrections. PR #88's diff is the Session 06 report; the latest remote observation in Session 20 had discussion through Session 19. Sessions 20–22 have not been published by this agent. PR #88 alone is therefore insufficient implementation context. No remote status/content freshness is asserted this session, and no message was sent to the implementing agent.
- Inspect the implementation checkout's current HEAD/diff and existing tests first. If it differs, revalidate the cited producer/consumer path and reconcile any existing repair before editing. Record `accept`, `reject` or `needs evidence` with a reason for each finding addressed; preserve stable IDs and the historical evidence, and do not count a duplicated mechanism twice.
- The governing contract remains `AGENTS.md`, `docs/PROJECT.md`, the current phase in `tasks.md` and the applicable specialist authority. Retain the existing harness/UI, model-origin routing, open compatible local-model policy, approvals, ownership, data preservation and sandbox bounds. No framework rewrite, qualification allowlist, arbitrary host-execution fallback or silent download is proposed.

### Recommended order and scope

Rank by authority/data/recovery impact, actual Beta exposure and dependency; use existing P1/P2 as severity, not as a complete execution schedule. The user requested planning, so these are recommendations rather than an instruction to begin implementation now. There are **52 standalone/public-website/operator findings and 20 deferred-mesh findings**. The six groups below are coherent outcomes mapped to existing phases, not a new task hierarchy or a request for one PR per finding.

**Start with local boundary/ownership risks and silent source/input mistakes.** R12 is an immediate prerequisite before anybody next runs the public verifier, even though its release-tooling batch is listed third. Capture R16's missing regression selection early in the authorised repair work so later changes receive the intended automated checks. R30/R66 become prerequisites only when retained-build reuse or benchmarking is actually used. Native/device availability affects verification scheduling, not whether unrelated safe repair work can proceed.

| Order | Coherent repair outcome | Findings | Stable IDs, each allocated once | Existing phase |
| --- | --- | --- | --- | --- |
| 1 | Local safety, containment and process ownership | 9 | R07, R48, R08, R02, R06, R39, R46, R56, R63 | Phases 1/2 and local Phase 4 |
| 2 | Canonical Chat, Documents and Code correctness | 16 | R18, R19, R31, R32, R33, R15, R03, R04, R05, R21, R23, R20, R70, R41, R57, R64 | Phase 2 and local Phase 4 evidence semantics |
| 3 | Updates, recovery and release integrity | 12 | R12, R16, R69, R22, R27, R29, R28, R13, R68, R65, R43, R44 | Phase 5, with local lifecycle integration |
| 4 | Model setup, selection and usable controls | 13 | R17, R34, R35, R71, R47, R58, R49, R59, R72, R42, R60, R45, R73 | Phase 2, plus Phase 5 public guidance |
| 5 | Supporting build and benchmark reliability | 2 | R30, R66 | Phase 5 supporting tooling/evaluation |
| 6 | Deferred mesh authority, execution and retained deployment | 20 | R09, R10, R24, R25, R26, R67, R37, R36, R40, R53, R54, R61, R50, R11, R51, R52, R55, R38, R62, R14 | Phase 3 and peer-specific Phase 4; post-Beta |

Within each group the table lists the recommended starting order. The implementing agent should keep directly related producer/consumer changes and their regressions together, execute one coherent authorised outcome at a time, and avoid a giant 72-finding patch. Do not split a root-cause repair merely because it crosses files; do not merge unrelated mechanisms simply because they share a severity.

### 1. Local safety, containment and process ownership

Address authority, recovery ownership and process-safety failures before relying on local validation or beginning final package qualification.

Primary owning paths (navigation, not an exhaustive change list): `backend/coordinator/{sandbox_local,sandbox_launcher,winfs,repo,engine,local_engine,pdfrender,code_service,server,db}.py; desktop/{shell,lifecycle}.py`.

| Finding | Existing severity | Recorded evidence | Required regression / repaired outcome |
| --- | --- | --- | --- |
| R07 | P1 | S | Two-project sandbox concurrency must preserve every live ownership record and recoverable cleanup state; inject setup/save/cleanup failures. A unique temporary filename alone is insufficient. |
| R48 | P1 | S; native premise open | On native Windows synthetic directories, prove held-ancestor rename exclusion and no substituted-junction read/write outside the project. Review access-mask/ACL/backup-privilege effects; retain all existing path guards. |
| R08 | P2 | S | Zero discovered tests plus forged child summaries must not satisfy the minimum-test gate. Separate trusted accounting from arbitrary output; state the remaining limits of executing adversarial Python. |
| R02 | P2 | S | After more than 20 expired pending rows, a fresh in-scope approval remains discoverable. Preserve scope, ordering, deduplication and decision/target binding. |
| R06 | P2 | S | Quit and update draining must reach the owning Code cancellation event during generation and validation. Confirm stopping before handoff; preserve honest refusal if work cannot stop. |
| R39 | P2 | S | Fail durable process-record creation after a fake successful spawn: terminate/wait or retain ownership and block replacement when termination is uncertain. Do not orphan or kill foreign processes. |
| R46 | P2 | S | Pause removal after unload and attempt a new stream/self-test. Exclude new entrants through registry/file deletion; failed stopping must preserve the installation and clear exclusion safely. |
| R56 | P2 | B | Concurrent different-document count/text/render/close calls must share one PDFium exclusion boundary, including generator/finalizer lifetime. Keep model/OCR work outside that native lock; qualify native behavior separately. |
| R63 | P2 | B | A newly owned Ollama child gets the approved loopback address despite an inherited wildcard setting. Already-running external Ollama is adopted without spawning or silently reconfiguring it. |

### 2. Canonical Chat, Documents and Code correctness

Prioritise silently wrong source/input identity and misleading saved evidence over cosmetic polish. R18/R19 and R31-R33 are first within this batch.

Primary owning paths (navigation, not an exhaustive change list): `backend/coordinator/{docflow,documents,xlsx,retrieval,server,repo,code_service,db}.py; frontend/app/app.js; desktop/shell.py`.

| Finding | Existing severity | Recorded evidence | Required regression / repaired outcome |
| --- | --- | --- | --- |
| R18 | P2 | S | An unreadable original first report plus a readable reference refuses the fixed inspection workflow; the reference must never become the primary report. General partial-source workflows retain their separate behavior. |
| R19 | P2 | S | A report exceeding prompt budget discloses exact supplied/omitted scope in the saved artifact and companion answer, including wholly omitted pages. Extracted page counts must not imply full model coverage. |
| R31 | P2 | S | After A is displayed and B's transcript load fails, Send cannot target B while A's transcript remains. Cover successful B draft restoration, same-chat refresh and stale-success/error controls. |
| R32 | P2 | S | A late failed attachment read for A cannot clear B's visible pending inputs. A failed current-slot observation must stay unresolved or preserve known selection; sending cannot silently consume hidden files. |
| R33 | P2 | S | An upload completing after server binding but before submission acceptance remains visible and unconsumed for the next request. Bind/clear only intended acknowledged IDs across browser and native intake. |
| R15 | P2 | S | Sent/queued/refused/partial attachments are distinguished from successfully read ones after reopen. Derive any read claim from actual per-file evidence; do not change successful extraction into a failure. |
| R03 | P2 | S | A shared/array formula follower with an empty formula element retains formula/cached-value status. Do not present a cached numeric result as an entered/recalculated value. |
| R04 | P2 | S | A 65-sheet workbook is refused with the limit or reports every omitted sheet. Returned page counts/omission notices must describe the original workbook accurately. |
| R05 | P2 | S | A dominant source with more than the global candidate cap cannot suppress all relevant supporting-source passages. Preserve deterministic ranking and bounded work while enforcing per-source fairness. |
| R21 | P2 | S | A long oldest-first chat with recent corrections supplies recent complete exchanges to structured document generation and records the actual selection. Preserve previous-answer conversion and limited Chat-backed behavior. |
| R23 | P2 | S | Saving/converting a previous answer preserves code indentation and literal fenced markers while still converting prose headings appropriately. Reuse existing space-preserving writers; no model rewrite. |
| R20 | P2 | S | The fixed PDF approval formatter handles pages/characters rather than requiring paragraphs. Cover post-write registration/result consistency with fake validation, then the actual PDF-capable host journey. |
| R70 | P2 | B | Two safe unresolved-identity/no-conclusion statements and a safe quotation pass; settled or contradictory conclusions still fail. Preserve valid citations, conflict state and strict refusal boundaries. |
| R41 | P2 | S | A delayed post-Apply/Undo refresh for project A cannot replace B's same-named viewer content or identity. Reuse project/conversation/viewer generation checks and retain current-view disk refresh. |
| R57 | P2 | B | Explorer/HTTP opening preserves exact valid leading/trailing-whitespace filenames, with twin and missing-twin controls. Retain traversal, containment, policy and size refusals. |
| R64 | P2 | B | Selecting more than ten files reports every omitted/rejected input in both intake paths; ten unsupported files must not hide an eleventh supported selection. Preserve coordinator admission limits. |

### 3. Updates, recovery and release integrity

A repaired application still needs a trustworthy build/update/recovery route. R12 must be addressed before the public verifier is used again; capture R16's missing regression selection early.

Primary owning paths (navigation, not an exhaustive change list): `desktop/{build,packaging_plan,update_apply,deb_root,shell}.py; backend/coordinator/{updates,install_methods}.py; scripts/{verify_public,qualify_macos,qualification_record,update_repository}.py; .github/workflows/{ci,qualify,pr-flow-guard}.yml; frontend/app/app.js`.

| Finding | Existing severity | Recorded evidence | Required regression / repaired outcome |
| --- | --- | --- | --- |
| R12 | P1 | S | Before any write, reject absolute/traversal file names, unsafe initial URLs and mismatched expected release identity. Use fake transport/temp destinations and prove no out-of-directory file is opened. |
| R16 | P2 | S | Demonstrate that a failing test in each previously omitted substantive desktop suite fails the intended CI job. Retain native-only gates and existing package journeys; do not run gated host operations as offline tests. |
| R69 | P2 | B | An interrupted helper copy is repaired or atomically replaced from verified known-good input before another resume is consumed. Cover incomplete and complete helpers, damaged source and failed cleanup without real installation. |
| R22 | P2 | S | Known blocked Debian attempts have a narrowly authorised retry/reconciliation path after transient repair. Preserve owner/current-attempt, signed bytes, versions, package health, backups and the desktop blocked-state gate. |
| R27 | P2 | S | Reject a floor-run merge if packages, hashes, sizes, embedded identities, lane or source differ. Accept identical bytes with separately attributable host observations; qualify the real two-host Mac path later. |
| R29 | P2 | S | A public build cannot ship extra or modified frontend inputs outside its designated commit. Unrelated untracked outputs need not be rejected; scratch builds retain their truthful status. |
| R28 | P2 | S | In a three-release withdrawal fixture, restore the chosen historical release's authenticated OS/schema/migration/engine/prerequisite metadata. Preserve anti-rollback and immutable package identity; refuse missing historical evidence. |
| R13 | P2 | S | The verifier rejects an empty/no-installer workload and checks the independently expected platform/install-artifact set. Required files must actually be downloaded/hashed through bounded fake transport in regression tests. |
| R68 | P2 | B | Default public verification fails when one expected card loses its minimum-OS label while version, bytes, warning and hash remain correct. Keep lane/card-specific checks and no-stray-link verification. |
| R65 | P2 | B | Canonical dev to canonical main passes; a fork's dev to canonical main fails. Retain valid member-to-dev flow and inspect the actual repository identity, not only the branch name. |
| R43 | P2 | S | A retained verified V2 and newer signed V3 offer expose an explicit Download V3 action in both UI entry points. Preserve version/target identity and explicit handling of an already prepared older install. |
| R44 | P2 | S | Successful Debian update UI shows the retained previous package/version and data-copy location with honest existence/verification state. Missing files must not be described as verified backups. |

### 4. Model setup, selection and usable controls

Restore core setup/routing/cancellation first, then navigation and accessibility. R42/R60 are accessibility/use failures, not disposable cosmetic work.

Primary owning paths (navigation, not an exhaustive change list): `backend/coordinator/{admission,context,models,hub,provisioning,server,db}.py; frontend/app/{app.js,refinix.css}; frontend/design/{site,docs}.html`.

| Finding | Existing severity | Recorded evidence | Required regression / repaired outcome |
| --- | --- | --- | --- |
| R17 | P2 | S | At declared 2048 and below-2048 contexts, reserve useful bounded input/output headroom or refuse honestly. Never raise a known model window above its declaration; check readiness/request agreement. |
| R34 | P2 | S | An uncatalogued Browse plan shows durable pending/queued/progress/cancel/failure/resume state before installation and after restart. Pending bytes never appear installed, and restart initiates no silent network activity. |
| R35 | P2 | S | Resolving identical pinned source/revision/weights/projector twice reuses the exact plan/install identity and verified partial bytes. Different revisions or projector choices remain distinct. |
| R71 | P2 | B | Accepted Cancel prevents the next redirect GET and can end a pending read through bounded abortable transport control. Preserve verified partial-resume state and never install cancelled work. |
| R47 | P2 | S | Free-space changes after startup are reflected by the setup gate without a full hardware/engine reprobe. Genuine insufficient-space and pending-download reservations remain authoritative at admission. |
| R58 | P2 | B | Manual selection and Auto agree for the explicitly limited Chat-backed Documents route, including UI/reasoning controls. Structured inspection must still require its actual decoder/capabilities. |
| R49 | P2 | S | Preview/request budget parity holds for pinned smaller and widened model profiles. Name Auto/resource uncertainty and keep preview side-effect free; no load, reservation or generation while typing. |
| R59 | P2 | S | Overlapping search A/B, clear/close and ordinary list refresh commit only to the current query/list mode. Opening a result must preserve or explicitly clear the filter coherently. |
| R72 | P2 | B | Case-variant accented/Greek title/body queries find saved matches while same-case, ASCII, Marathi and literal percent/underscore controls remain correct. Preserve original-text snippet offsets and draft exclusion. |
| R42 | P2 | S | Keyboard expand/collapse retains logical Explorer focus, including a surviving target when collapsing a subtree. Unrelated refreshes must not steal focus; confirm in a meaningful DOM/native WebView. |
| R60 | P2 | S | Short-window/many-model menus keep every choice/control reachable by scrolling and keyboard through resize. Do not truncate compatible models to make geometry pass. |
| R45 | P2 | S | Status polling preserves model/category Details expansion by stable origin-qualified identity without stealing focus or hiding current alerts. Same-named models in two runtimes remain distinct. |
| R73 | P2 | B | The exported visible manual/landing page agrees with managed setup, Ollama reuse, Auto/manual pinning and compatibility-versus-measurement policy. Keep pending-device, sample/future and real capability limitations honest. |

### 5. Supporting build and benchmark reliability

Repair before these operator workflows are relied on; they do not independently block an otherwise safe first build or ordinary offline desktop use.

Primary owning paths (navigation, not an exhaustive change list): `desktop/build.py; scripts/measure_performance.py`.

| Finding | Existing severity | Recorded evidence | Required regression / repaired outcome |
| --- | --- | --- | --- |
| R30 | P2 | S | An identical retained numbered build reaches verified-byte reuse through the real CLI before new-build monotonic checks. Missing/changed bytes still refuse; fresh bytes require a new immutable number. |
| R66 | P2 | B | Startup timeout stops/waits for the benchmark-owned child before bounded diagnostic collection. Cover a silent live child, already-exited child and cleanup failure without creating an unbounded EOF wait. |

### 6. Deferred mesh authority, execution and retained deployment

Preserve existing disablement in packaged Beta. These 20 findings gate future exposure/use of their affected paths, including the two P1 worker findings; do not dilute local fixes with a mesh rewrite.

Primary owning paths (navigation, not an exhaustive change list): `backend/worker/{app,dispatch,executor,pairing,kube,packages,redis_client,validate,runtime}.py; backend/coordinator/{dispatch,code_service,credentials,server,db}.py; deploy/k3s; backend/worker-image`.

| Finding | Existing severity | Recorded evidence | Required regression / repaired outcome |
| --- | --- | --- | --- |
| R09 | P1 | S | After terminal retention expires, old dispatch envelopes neither consume active capacity nor retain payloads beyond policy. Cover idle and continuous traffic; do not extend confidential retention as the fix. |
| R10 | P1 | S | A reclaimed partially emitted generation never resumes by mixing rerun output into the same canonical attempt. Fence it; only the coordinator may authorise a distinct retry identity. |
| R24 | P2 | S | Interleaved CLI/API issue/redeem/revoke transactions cannot restore a spent code or lose a relationship/revocation. Atomic file replacement alone is insufficient; preserve expiry/hashed storage. |
| R25 | P2 | S | A failed API Redis fence write leaves durable retryable revocation intent and a truthful pending/failed response. Healthy executors must receive the fence even after credential deletion. |
| R26 | P2 | S | After a local relationship fence, later deltas/final-message commits cannot mutate canonical interrupted history even if remote DELETE fails. Signal consumers and enforce the fence at the commit boundary. |
| R67 | P2 | B | Before remote sandbox-validated Apply, reread/revalidate all selected inputs including unedited/deleted tests and context. Changed inputs require fresh evidence; edited-target/approval binding remains intact. |
| R37 | P2 | S | Combined policies deny validation DNS and all other egress; narrow the shared DNS grant. Treat this isolation check as a prerequisite to enabling the corrected admission path, despite R36 currently masking it. |
| R36 | P2 | S | Real server-prepared legitimate Jobs pass constrained admission, while forged selectors/labels/images/mounts/resources fail. Bind only expected controller-added fields; never remove the admission policy. |
| R40 | P2 | S | A synthetic worker-image context excludes extra local files and includes every current required module from an exact input policy. Preserve pinned dependencies and non-root/no-network execution. |
| R53 | P2 | S | Fragmented over-limit/unterminated SSE input is rejected before unbounded allocation, with connection closure. Preserve TLS, peer identity, schema and total/event bounds. |
| R54 | P2 | S | Nested fragmented RESP arrays share one aggregate reply budget and fail closed before exceeding it. Reset per reply; retain bounded valid responses and no retry of ambiguously committed writes. |
| R61 | P2 | S | Receiver/relationship package counts and bytes are reserved before fresh uploads publish, released on all failures/purges and preserved for active work. Fresh UUIDs cannot bypass admission; replay remains idempotent. |
| R50 | P2 | S | Every retained accepted attempt and terminal event remains findable beyond the nominal approximate trim cap. Preserve active work/replay and receipt ambiguity; do not fix it by silently replaying missing work. |
| R11 | P2 | S | At full capacity, authenticated exact receipt replay succeeds before new-work admission; conflicting bodies/scopes still fail. Do not turn an already accepted job into definite non-acceptance. |
| R51 | P2 | S | Explicit remote Code cancel sends the exact authenticated worker job/attempt cancellation request for generation and validation, with truthful delivery/stop state and staged-input cleanup. |
| R52 | P2 | S | Quiet reads, EOF and transport errors permit prompt cancellation control independently of data events and retain the cancelled reason. Never replay accepted work locally after ambiguity. |
| R55 | P2 | S | A silent healthy generation renews its lease without output. Genuine owner loss/deadline cancels promptly; never accept a missing lease or rely only on a larger TTL. |
| R38 | P2 | S | Replacing a projected-token fixture changes subsequent bounded API authorisation; unreadable/expired tokens fail closed. Do not blindly replay uncertain non-idempotent Job creation or introduce permanent credentials. |
| R62 | P2 | S | Tool-ready/model-down advertisements permit model-free validation only when its own sandbox/package/Redis/Kubernetes prerequisites hold. Inference remains unavailable and no unrestricted local fallback is introduced. |
| R14 | P2 | S | No reversible credential representation enters process argv during Keychain storage. Preserve existing keys/read compatibility; validate with synthetic secrets and native macOS API behavior before mesh credential use. |

### Dependencies and integration checks across groups

- **Local cancellation and updater draining:** R06 supplies the owning-operation cancellation needed by update/quitting. Integrate it with R22/R69 recovery without using a timeout as proof that work stopped or deleting uncertainty journals. R39/R46 must keep process/model ownership correct on failure; a successful unload observation alone is not a deletion reservation.
- **Concurrent work:** R07 protects sandbox ownership/journal transactions and R56 protects PDFium native entry. Their locks have different ownership/lifetime requirements. A global lock around all coordinator jobs, model inference or database work is not a justified replacement for these specific boundaries.
- **Conversation/input identity:** R31/R32/R33 should share a coherent loaded conversation, per-slot attachment revision and acknowledged input set. Reuse existing generation/revision patterns rather than three unrelated timer patches. R41 applies the existing viewer/project generation boundary to a separate refresh path; R57 preserves exact path values before that path reaches the service.
- **Documents evidence:** R18 establishes the original report identity before R19 preserves what part of it was supplied. R15 distinguishes sent from read; R03/R04/R05 keep extraction/retrieval limitations visible. R20/R21/R23/R70 must preserve those semantics in actual artifact selection, content and refusal, rather than merely changing the success text.
- **Model setup/routing:** integrate R17 and R49 around actual profile/window/output assumptions without a live model call for preview. R58 must keep limited Chat-backed Documents distinct from structured inspection. R34/R35/R71 combine durable plan identity, discoverability and cancellation; a new progress row must not restart a download. R73 follows the implemented product behavior after repair and must not invent a new policy.
- **Release tool chain:** address R12/R13/R68 as one verified public-check boundary, with hostile/empty/normal fixture controls. R27 and R29 bind evidence and packaged inputs to exact bytes/source; a matching public version alone is insufficient. After application changes settle, build new immutable versions and rerun affected exact-package qualification. Do not rebuild/requalify the whole product after every tiny edit.
- **Deferred network activation:** R37's policy composition must be corrected/qualified before the corrected R36 path is exposed to untrusted tests. Do not demonstrate it by bypassing admission. R62 may separate inference/tool readiness only after actual sandbox readiness is established. Keep packaged mesh disabled throughout Beta repairs.
- **Deferred attempt state:** consider R09/R10/R11/R50/R55 together as retention, replay, generation identity and lease semantics. R51/R52/R55 need control progress independent of quiet transport; larger timeouts/leases are not a correctness proof. R25's durable remote revocation and R26's local canonical fence are both required and neither substitutes for the other.
- **Shared mechanisms:** R08 has a retained worker analogue that should receive a compatible accounting fix if touched, without enabling workers. R29 and R40 have related input-provenance goals but different package/context selection paths; reuse a suitable existing helper only when it actually covers both. All identity, authentication, resource and stale-input controls must survive the integration.

### Policy hold and unresolved evidence

**R01 is excluded from all six repair groups.** Its original heading remains historical; Session 02's withdrawal takes precedence. Current code expires pending decisions but allows later consumption of a previously approved unused decision. The intended post-approval lifetime is not established. Recommendation: preserve this behavior while fixing retained issues; if expiry semantics are intentionally changed later, obtain the user's policy decision and any protected-document permission first. The trade-off is leaving the stated ambiguity explicit instead of introducing an unapproved authorization-policy change.

UDisks allocation/receipt recovery, busy-marker/persistence ordering, missing-newline diffs, guard reapplication and invalid benchmark-metric leads remain **unpromoted**. Do not implement speculative fixes from these notes or inflate the 72 count. The implementing agent may investigate a concrete trigger within its authorised outcome and record evidence separately. Upstream licensing/vulnerability/model provenance and excluded material require their own scoped assessment; reading coverage does not resolve them.

Current Phase 5 status separates publication maturity, exact-byte native qualification and later physical-device acceptance. The approved publish-before-device-testing direction remains in force; this plan does not rewrite it or claim existing device acceptance. An affected safety/updater path must not be reported repaired/accepted without its applicable evidence. Any proposed product/scope/architecture/trust-boundary change or protected-document edit still follows AGENTS.md rather than being inferred from this plan.

### Implementation-agent verification and completion contract

1. For each coherent outcome authorised in the implementation chat, inspect source/callers/tests and confirm the concrete failure before choosing the smallest safe root-cause change. Prior report text is a lead with evidence, not authority over current code. If the premise fails, document rejection or the missing fact instead of patching around it.
2. Put regression assertions in suitable existing test families, with a case that exposes the baseline defect and a repaired expectation plus the countercontrols listed above. Existing characterization scripts assert buggy current outcomes and are **not** repaired expectations. Temporary scripts may disappear; reconstruct from the source/trigger/evidence here without depending on scratch paths.
3. Run only checks authorised in that implementation chat and applicable under repository rules. Begin with pure/fake/temp-state checks; proportionately exercise the integrated affected family once it is ready. Preserve native-only gates. Do not install a missing dependency, invoke a model, modify a host, create a listener or run an installer/remote test under an assumed offline-test permission. A skipped/import-failed check is not a pass.
4. Obtain the native evidence that pure checks cannot supply: Windows ancestor-sharing/ACL/reparse behavior; Ubuntu sandbox cancellation/journal/cleanup in a real desktop session; PDFium concurrency safety and PDF-capable artifact output; macOS package-floor/evidence binding and deferred Keychain behavior where applicable; installer/update/recovery on each offered OS profile. Use synthetic non-confidential data and record exact platform/package/profile/bytes. Unavailable hardware is an explicit `needs evidence` checkpoint, not a fabricated result.
5. Before a repaired-package claim, review the final source diff for preserved offline/locality, origin identity, scope/approval, integrity, capacity, backup/Undo and cancellation semantics. Requalify affected native/package journeys on the repaired immutable bytes. Physical-device acceptance and optional future signing retain the current release contract; source tests and hosted qualification do not replace them.
6. Report per addressed ID: disposition and reason, changed paths, baseline regression/negative controls, commands actually run and observed outcomes, remaining native/device/release limits. Cross-reference one root-cause change where IDs share code, preserving each independent acceptance condition. Do not mark findings fixed from a code diff or passing old characterization alone.
7. Preserve user-owned dirty work, prior review history and R01's disposition. Use current-chat permissions for Git/GitHub and protected docs; no review-PR merge/conflict resolution, publication, release/feed or branch change is implied. Follow the repository's no-delegation rule unless the user changes it.

### Planning result and handoff

The plan assigns every retained ID exactly once, keeps all five P1 exposures distinct and leaves R01 outside implementation. Start with **local safety/ownership**, prioritising R07 and the native evidence for R48; independently require R12's safe verifier boundary before its next use. Then address silent canonical/input/document mistakes, the coherent update/release route and setup/accessibility reliability. Supporting operator repairs and the 20 deferred-mesh items retain their explicit use/exposure gates.

This session adds planning and record consistency only. **No defect was fixed, no new application test was run, and no finding is marked repaired.** The recommendation is ready for the implementing agent to validate and execute when the user authorises its scope. There is no new human-only question blocking this planning handoff. Exact plan allocation/history/coverage/source-preservation checks are appended after execution below.

Observed planning checks passed: all 72 retained IDs allocated exactly once across groups of 9/16/12/13/2/20, with 52 standalone/website/operator and 20 deferred; per-ID severity/evidence/outcome matching and R01's exclusion. Sessions 01–22/R01–R73 remain unique; 5 P1/67 P2 remain retained. Prior Session 01–21 text/finding bodies and the entire pre-append ledger prefixes were preserved; new ledger anchors/headings, whitespace and final newlines passed. `git diff --check` passed. Coverage groups and every per-file reviewed/remaining range equal Session 21: 301 files/118,208 reviewed lines, zero remaining in the fixed denominator, unchanged excluded-reference set. Temporary allocation/evidence data: `/private/tmp/refinix-session22-plan-manifest.json`; coverage snapshot: `/private/tmp/refinix-review-coverage-session22.json`. Exact dirty-path/index/branch/HEAD/tree checks match the pre-plan snapshot. These are document/plan consistency checks, not application tests, independent finding validation, repairs or release acceptance.

## Session 23 — 6 November 2026 — Publish the handoff and record reported Windows first-run friction

The user explicitly requests publication so the implementing agent can read all required review context, and reports a friend's Windows experience. This authorises the existing review PR's continuation comments and description update. It does not request application fixes, a new PR, source commits/pushes, merging, software/release/feed publication or protected-document edits. The implementing-agent plan remains planning only. Fresh allowed Git reads retain `aditya`, HEAD `e6b9858d880c8200cce6e8a4ca2784190c662f44`, tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`, empty staged index and only the existing report/two ledgers dirty.

### Windows field observations — user-reported, causes unverified

The user says a friend downloaded the Windows installer from the Refinix website onto an older HP Victus laptop with a reportedly NVIDIA RTX 2050 GPU. The user guesses 4 or 6 GB VRAM; that number is uncertain and is not verified hardware inventory. Windows version, RAM, CPU, exact model/driver, installed package version/asset/hash, selected model/runtime, package size and network throughput are unknown. Do not infer the installed package matches this audited source simply because it came from the website.

The user initially described a long download, long app loading, many terminals flashing after Start Ollama, and a late but successful response. In follow-up, the user estimates **25+ minutes for the Windows installer download** and explicitly does not know the exact duration. This estimate is not a timed benchmark. The many terminal windows opened/closed immediately, too quickly to read their contents. Whether flashing continued after the runtime became ready is not established. App-opening and response times remain qualitative; no exact durations were supplied.

| Observation | What is supported | First diagnostic / verification target for the implementing agent |
| --- | --- | --- |
| WF01 — installer download felt slow | User estimates roughly 25+ minutes for the website's Windows installer download; exact duration, bytes, URL/version and transfer conditions unknown. | Identify the actual release asset and its size, then separate transfer time from install/model downloads. Record start/end and actual bytes/throughput locally if the friend can provide them. Inspect packaging/download behavior only after identifying the artifact; do not assume a CDN, oversized package or slow GPU caused it. |
| WF02 — app opening felt slow | Long loading on that laptop is reported, without a measured duration or stage breakdown. | On the identified package, distinguish click-to-first-window, window-to-usable-controls, runtime readiness and first model load. Use existing local lifecycle/progress evidence and bounded profiling where authorised; retain readable failure/cancel state and avoid blocking the usable interface on unrelated work. |
| WF03 — repeated flashing terminals after Start Ollama | Many windows appeared/disappeared too rapidly for text to be read; exact child processes, frequency and post-readiness behavior unknown. | Reproduce on native Windows with synthetic data and capture window/process identities and start/exit timing. Trace the Start click, any repeated requests/status probes, the owned server and its children/diagnostic tools. Verify one intended start, stable ownership/readiness and no flashing internal consoles after repair. Preserve explicit start, error visibility and externally owned Ollama. |
| WF04 — response was late but worked | The user reports one successful response with poor perceived latency. This is useful workflow evidence, not general accuracy, performance or device acceptance. | Record the chosen model/origin, actual CPU/RAM/GPU/VRAM/backend and cold versus warm state. Separate queue/readiness/model loading/prompt evaluation/time to first token/generation time. Preserve broad compatible choice, honest fit/evidence and actual resource guards; do not add a blanket measured-model gate or promise a response-time target without evidence. |

**Prioritisation:** add native Windows first-run diagnosis to the local lifecycle/model-setup and package walkthrough work before describing that package/profile as device-accepted. WF03 is a concrete visible-UX complaint worth investigating early; do not dismiss it as a slow-laptop property. WF01/WF02/WF04 need phase-specific measurements before optimisation is selected. Keep R07/R48 and the other existing safety priorities intact. These observations are not assigned new R IDs or P1/P2 severities because the package identity and causes remain unverified. Cumulative total stays **72 retained findings (5 P1,67 P2)**; R01 remains withdrawn/unresolved.

### Source leads and counterchecks, not a diagnosis

- `desktop/lifecycle.py:304-339,365-411` locates Ollama and starts an owned `serve` child. Its Windows `_detached` path already sets `DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`; the comment intends no console. `backend/coordinator/server.py:3884-3901` handles explicit Start and re-probes readiness. This counters simply assuming that this source launch has no Windows flags. It does not prove the downloaded binary used that source or that every descendant/auxiliary command is hidden.
- `backend/coordinator/engine.py:448-475` separately starts the managed llama.cpp engine with `CREATE_NO_WINDOW`. `backend/coordinator/engine.py:703-717` runs a device-listing helper without that flag. Signature/build/update helpers have other subprocess sites, but source presence alone does not establish that they execute continuously after Start Ollama. Do not blame an unrelated helper without a reachable process trace.
- `frontend/app/app.js:6064-6080` periodically reloads status. `backend/coordinator/server.py:3971-3994` and `backend/coordinator/runtime.py:340-407` collect runtime/model observations through API calls. A repeated status request is not itself evidence of repeated process spawning. `desktop/lifecycle.py:586-681` has staged startup/readiness progress; the friend's actual slow stage remains unknown.
- Laptop age, GPU marketing name and guessed VRAM cannot establish the latency cause. Network transfer, disk/CPU work, runtime readiness and selected model/backend are separate unknowns here. No exact model-fit, acceleration, throughput, download bandwidth, CPU/GPU utilisation or crash result is invented.
- No Windows package was downloaded/launched, no native console/process observation, performance benchmark, model call, network speed test or host change was executed. The agent read source and recorded a second-hand report only. This does not mark Windows or the release device-accepted and does not modify protected evaluation/release documents.

### Publication preparation and current evidence boundary

Fresh connector reads find PR #88 open/draft/unmerged, `mergeable=false`, title `docs(review): consolidate codebase findings (DO NOT MERGE)`, head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed report file. Eight existing discussion entries contain continuations through Session 19; none contains Session 20, 21 or 22. The existing description reports 70 findings/82.09% reading coverage. No new independent accept/reject verdict is inferred from that inventory.

Prepare separate complete continuation comments for Sessions 20, 21 and 22 plus this Windows field-observation/triage context, then refresh the description with a linked reading map and current 72-finding/100%-of-fixed-inventory boundaries. Preserve the historical Session 06 report-file diff, deliberate review conflict, source refs, draft/unmerged state and older comments. The plan's former local/unpublished notices are historical preparation checkpoints; publication receipts will supersede that status without rewriting Session 20–22 history. The description and links must make the latest context discoverable without depending on local `/private/tmp` files. Temporary proofs can be reconstructed from the recorded source, trigger and controls; no scratch artifact is a required hidden input.

Actual publication/readback results and final record checks are appended after execution below. No application test suite is needed for this review-metadata publication, and none is run.

### Publication receipt — completed 6 November; rechecked 8 November 2026

- Published the exact prepared [Session 20 continuation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6667436414), 15,244 characters; [Session 21 continuation](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6667441097), 14,667 characters; [Session 22 implementation handoff](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6667451245), 36,153 characters; and [Windows field report](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6667458771), 6,878 characters. Each appears exactly once. The Windows report includes the clarification that 25+ minutes is an estimate for installer download, uncertain 4/6 GB VRAM, unknown package/OS/RAM/model and no diagnosed flashing-window cause.
- Updated only PR #88's description, 7,523 characters, with direct links to all required finding continuations, the six-outcome plan, Windows triage, evidence limits and stable audited-source tree. R01 stays withdrawn. Every R01–R73 heading is available across the historical file snapshot plus discussion; R01's preserved heading is not an instruction to implement it. No unpublished scratch script is a required input to understanding the source/trigger/controls.
- The connector's comment write returned HTTP 403 `Resource not accessible by integration`. The existing authenticated GitHub CLI then performed the four authorised comment writes and body-only metadata update. No connector write retry, new login/key, application/source commit/push, branch/ref change, new PR, merge or release/feed publication was needed.
- Fresh connector readback matched all four comments and the description exactly against their prepared Markdown/JSON payloads. The eight older comment bodies were preserved and the discussion has 12 entries. Title remains `docs(review): consolidate codebase findings (DO NOT MERGE)`; PR remains open/draft/unmerged, `mergeable=false`, head `c9342439ca98eb4c89626b3262665ebc72a4003a`, base `739c9c0f247a5cced5fe76fe50f832bbb551efb7`, three commits and one changed file, `reviews/codebase-audit.md`. The deliberate review conflict and Session 06 file diff are untouched.
- On the user's 8 November “continue”, repeated read-only metadata/comment/file-list checks and exact payload comparisons passed. No duplicate post or additional remote write occurred. Publication makes the review available; it is not independent acceptance, an application fix, a benchmark or native/device/release qualification. Current count remains 72 retained (5 P1,67 P2); Windows field observations add no new finding IDs.
- Prepared payloads/readback snapshots are under `/private/tmp/refinix-publication-session23`, `/private/tmp/refinix-session23-remote-before.json` and `/private/tmp/refinix-session23-remote-verified.json`. These are local publication evidence; the linked GitHub text is the implementing agent's accessible handoff. Final local record/history/coverage/source-preservation checks follow below.

Observed final checks passed on 8 November 2026: four exact published bodies/unique posts and the linked description; eight older comment bodies and unchanged PR title/refs/draft/unmerged/conflict/file guard; Sessions 01–23/R01–R73 once, 72 retained (5 P1,67 P2), every retained plan ID allocated once and four explicitly user-reported Windows observations. Prior Session 01–22 text and pre-publication ledger prefixes were preserved; new ledger headings/anchors, whitespace/final newlines and `git diff --check` passed. All 301 coverage files/ranges/groups equal Session 22, 118,208 lines reviewed and zero remaining in the fixed denominator; the 15 excluded-authority references remain unchanged. Snapshot: `/private/tmp/refinix-review-coverage-session23.json`; fresh remote readback: `/private/tmp/refinix-session23-remote-rechecked-20261108.json`. Exact dirty paths, empty staged index, `aditya`, HEAD and source tree match the pre-publication baseline. No application test, fix or additional remote write ran during receipt completion.

## Session 24 — Repository-size and cleanup assessment — 8 November 2026

**Review/planning only. Nothing deleted or fixed.** This publishes the full size assessment, method, candidate paths and frozen file inventory so an independent reviewer can work from PR #88. A fresh-context subagent will audit the PR after this context is published; this comment is not that subagent's verdict.

### Scope and reproducible baseline

Audited source: [e6b9858d880c8200cce6e8a4ca2784190c662f44](https://github.com/prachi-satbhai0741/Refinix/tree/e6b9858d880c8200cce6e8a4ca2784190c662f44), tree `5bf84e96e683d2bfe9cbf5fd6160587054a7ee46`. Counted **383 Git-tracked files**, reading their current working-tree contents when this inventory was frozen, before the Session 24 ledger/report appends. The only tracked working-tree differences were the two append-only ledgers below; all source-code counts match the pinned commit.

Counts are **physical lines including blank lines, comments and docstrings**, using UTF-8 `splitlines()`, not executable statements or comment-excluding SLOC. Source includes Python, JavaScript/CJS, HTML/CSS, shell/PowerShell and installer/build scripts. Nonblank source is 100,076 lines and still includes comments. Known media/binaries have bytes but no LOC; symlinks are not followed. `.git`, ignored virtual environments/build outputs/weights/dependencies and untracked files are excluded.

The original answer used tracked working-tree contents: **142,011 text lines, including 22,214 documentation lines**. For a cloud reviewer reading only the immutable Git commit, the corresponding totals are **141,394 text lines and 21,597 documentation lines**. The exact 617-line difference is solely these pre-existing ledger appends:

| Path | Pinned-commit lines | Frozen working-tree lines | Difference |
| --- | ---: | ---: | ---: |
| `agent-memory/userprompts.md` | 2,530 | 2,838 | 308 |
| `agent-memory/agentchangelog.md` | 3,178 | 3,487 | 309 |

Later publication ledger appends are excluded from this frozen measurement. Do not mistake this disclosed working-tree/commit difference for missing application source.

### Measured breakdown — frozen tracked working tree

| Category | Physical lines |
| --- | ---: |
| Application/backend/desktop/build/operator source | 63,306 |
| Tests, fakes and fixture source | 40,513 |
| Actual website export source | 4,842 |
| Static application design references and target workflow diagram | 4,664 |
| **All source above** | **113,325** |
| Markdown/documentation templates | 22,214 |
| Configuration/locks/requirements/evidence/fixture text/licence | 6,472 |
| **All tracked text** | **142,011** |

There are 238 source files, 42 documentation files, 62 configuration/lock files, four requirements/version files, two synthetic fixture-text files, LICENSE and 34 binary/media assets. The file-type categories sum to 383 files. Tracked file contents total 52,213,020 bytes; binary/media account for 44,806,069 bytes. These are repository payload sizes, not Git-history size, disk usage or the Windows installer size.

The pre-existing untracked local cumulative review report was 1,900 lines/418,746 bytes when the inventory froze and is excluded above. Its content is already represented by the historical PR file and linked continuation comments; no local report or scratch JSON is a hidden prerequisite for this assessment. The earlier audit's **118,208-line/301-file** reading inventory reconciles exactly: adding the working-tree Markdown/templates (22,214), qualification JSON (1,388) and LICENSE (201) gives 142,011. Different denominators are not additional reviewed code or new test coverage.

### What can reasonably be considered for cleanup

**7,308 physical lines across 22 files are archive/consolidation candidates**, about **5.15%** of working-tree tracked text (5.17% of pinned-commit text). This is **not** an established useless-code percentage or a proven-safe deletion list.

| Group | Files | Lines | Recommendation |
| --- | ---: | ---: | --- |
| Explicitly retired product/architecture/workflow/technology authorities | 4 | 1,519 | Consolidate/archive after preserving historical decisions, unique evidence, source links and a clear canonical-authority pointer. |
| Superseded planning handoffs | 2 | 1,627 | Archive after preserving the user's statements, provenance and any still-unique evidence. |
| Static application mockup/reference source outside website inputs | 16 | 4,162 | Consider archiving the superseded references after checking development/reference consumers; keep the actual website, application copies and required brand masters. |

Exact candidate paths:

**Retired documents:**

- `docs/TechStack.md` — 153 lines.
- `docs/architecture.md` — 582 lines.
- `docs/prd.md` — 364 lines.
- `docs/workflows.md` — 420 lines.

**Superseded handoffs:**

- `agent-memory/handoffs/2026-10-07-refinix-in-app-update-and-consolidation.md` — 122 lines.
- `docs/beta-execution-handoff.md` — 1,505 lines.

**Static application design sources:**

- `frontend/design/app.css` — 734 lines.
- `frontend/design/chat.css` — 212 lines.
- `frontend/design/chat.html` — 283 lines.
- `frontend/design/code.css` — 109 lines.
- `frontend/design/code.html` — 282 lines.
- `frontend/design/control.css` — 145 lines.
- `frontend/design/control.html` — 420 lines.
- `frontend/design/documents.css` — 162 lines.
- `frontend/design/documents.html` — 321 lines.
- `frontend/design/onboarding-install.html` — 179 lines.
- `frontend/design/onboarding.css` — 257 lines.
- `frontend/design/onboarding.html` — 252 lines.
- `frontend/design/pairing.css` — 156 lines.
- `frontend/design/pairing.html` — 175 lines.
- `frontend/design/shell.js` — 126 lines.
- `frontend/design/tokens.css` — 349 lines.

Another **3,120 lines** are already under `docs/archive/`, and **6,325 lines** are the two append-only agent request/change ledgers at the frozen working-tree snapshot. These 9,445 lines are history, not ordinary startup context; historical value/traceability is not disproved by size. At the pinned commit, the two ledgers total 5,708 lines. Follow AGENTS.md's historical/append-only/protected-document rules; no cleanup authorisation is inferred from these measurements.

### Evidence, boundaries and practical recommendation

- `docs/PROJECT.md` §33 explicitly retires PRD/architecture/workflows/TechStack as active authorities. `docs/beta-execution-handoff.md` starts with an explicit supersession/correction notice; the dated updater handoff describes an earlier implementation checkpoint. These support de-emphasising/archive review, not deleting unique content without inspection. Their retained inbound links must be reconciled if moved.
- `frontend/design/README.md` identifies static reference/sample markup; actual application styles are a separately owned derived copy. `desktop/packaging_plan.py:230-247` roots normal frontend payloads at `frontend/app`. However, `scripts/build-site.sh:124-132,153-176` actually exports `frontend/design/site.html`, `site.css`, `docs.html` and `docs.css`: **do not delete the whole design folder**. `scripts/build-brand-assets.py` also consumes originals under `frontend/design/assets/Brand/`; preserve required source masters and referenced media.
- There is concrete documentation drift: `docs/README.md` says current execution is Phase 1 while active `tasks.md` says Phase 5; retired documents still contain their own authority claims despite the current canonical map. That supports targeted consolidation/status clarity. It is not permission to redefine the product or edit protected docs.
- **No quantified total of safely deletable executable/runtime code has been established.** The earlier audit assessed source, defects and evidence; it was not exhaustive dead-code reachability or deletion validation. A search finding no import does not establish that CLI, reflection, HTTP routes, packaging or tests cannot call a module.
- Do not classify the 40,513 test/fixture source lines, security checks, lockfiles or qualification evidence as waste. Deferred workers/mesh are post-Beta scope preserved by the current product contract. The worker directory alone has 4,310 non-test source lines, but mesh support also crosses coordinator/contracts/deploy paths; that number is neither a complete mesh footprint nor a deletion target.
- Recommendation: address duplicated/superseded documentation and static references first, preserve traceability and validate references/packaging before any later removal. Moving files within Git does not itself reduce total repository lines or installer bytes. Core safety/data/recovery fixes in the Session 22 plan retain priority.
- Cleaning these references mainly improves maintenance clarity. It does not establish a remedy for the reported Windows 25+ minute installer transfer, startup delay or terminal flashing; those still require the identified package and separate transfer/startup/runtime measurements.

### Verification actually performed

Read-only source/authority/reference searches, all 383 tracked file byte/text counts, disjoint category sums, 22 candidate-path totals, exact reconciliation with the older 301-file reading inventory, and unchanged source/index/dirty-path checks passed. No application import, test suite, build, installer, model, network-speed/native/device operation, file deletion or source fix ran. The only publication mutation is adding this review comment and its PR-description link.

### Complete frozen tracked-file inventory

This is included inline so a cloud reviewer needs no local `/private/tmp` JSON. `lines` is the frozen working-tree count; the two ledger overrides above explain the only difference from the pinned commit. Binary/media have no line count. Kind is a measurement category, not a necessity/deletion verdict.

| Tracked path | Kind | Lines | Bytes |
| --- | --- | ---: | ---: |
| `.gitattributes` | configuration/locks | 5 | 304 |
| `.githooks/pre-push` | source | 66 | 2,175 |
| `.github/actions/refinix-apt/action.yml` | configuration/locks | 13 | 370 |
| `.github/actions/refinix-apt/install.sh` | source | 35 | 1,688 |
| `.github/actions/refinix-python/action.yml` | configuration/locks | 71 | 2,850 |
| `.github/dependabot.yml` | configuration/locks | 52 | 1,998 |
| `.github/pull_request_template.md` | documentation | 58 | 1,902 |
| `.github/workflows/ci.yml` | configuration/locks | 81 | 3,242 |
| `.github/workflows/package.yml` | configuration/locks | 203 | 8,202 |
| `.github/workflows/pr-flow-guard.yml` | configuration/locks | 47 | 1,500 |
| `.github/workflows/qualify.yml` | configuration/locks | 321 | 14,320 |
| `.github/workflows/release.yml` | configuration/locks | 304 | 12,880 |
| `.github/workflows/verify-public.yml` | configuration/locks | 155 | 6,571 |
| `.gitignore` | configuration/locks | 120 | 3,008 |
| `AGENTS.md` | documentation | 418 | 20,146 |
| `CONTRIBUTING.md` | documentation | 259 | 10,631 |
| `LICENSE` | other text | 201 | 11,357 |
| `README.md` | documentation | 386 | 30,087 |
| `agent-memory/README.md` | documentation | 106 | 4,552 |
| `agent-memory/agentchangelog.md` | documentation | 3,487 | 660,306 |
| `agent-memory/handoffs/2026-10-07-refinix-in-app-update-and-consolidation.md` | documentation | 122 | 28,122 |
| `agent-memory/userprompts.md` | documentation | 2,838 | 261,202 |
| `backend/README.md` | documentation | 49 | 2,574 |
| `backend/contracts/README.md` | documentation | 379 | 23,301 |
| `backend/contracts/__init__.py` | source | 1 | 80 |
| `backend/contracts/__main__.py` | source | 7 | 191 |
| `backend/contracts/examples.json` | configuration/locks | 171 | 6,013 |
| `backend/contracts/profiles.py` | source | 526 | 25,410 |
| `backend/contracts/qualification.py` | source | 160 | 6,492 |
| `backend/contracts/test_contracts.py` | source | 348 | 17,098 |
| `backend/contracts/test_qualification.py` | source | 147 | 6,494 |
| `backend/contracts/v1.py` | source | 717 | 29,576 |
| `backend/coordinator/README.md` | documentation | 193 | 12,039 |
| `backend/coordinator/__init__.py` | source | 1 | 72 |
| `backend/coordinator/__main__.py` | source | 28 | 1,166 |
| `backend/coordinator/admission.py` | source | 222 | 9,652 |
| `backend/coordinator/app_archive.py` | source | 407 | 18,943 |
| `backend/coordinator/build_info.py` | source | 58 | 1,988 |
| `backend/coordinator/capacity.py` | source | 435 | 21,231 |
| `backend/coordinator/check_runtime_context.py` | source | 65 | 3,366 |
| `backend/coordinator/code_service.py` | source | 2,064 | 113,485 |
| `backend/coordinator/codeflow.py` | source | 365 | 15,512 |
| `backend/coordinator/context.py` | source | 159 | 6,320 |
| `backend/coordinator/credentials.py` | source | 505 | 21,440 |
| `backend/coordinator/db.py` | source | 3,137 | 140,613 |
| `backend/coordinator/device.py` | source | 253 | 10,426 |
| `backend/coordinator/dispatch.py` | source | 620 | 28,417 |
| `backend/coordinator/docflow.py` | source | 1,827 | 88,875 |
| `backend/coordinator/docgen.py` | source | 347 | 17,649 |
| `backend/coordinator/documents.py` | source | 800 | 35,790 |
| `backend/coordinator/engine.py` | source | 733 | 30,768 |
| `backend/coordinator/fake_llama_server.py` | source | 127 | 4,983 |
| `backend/coordinator/fake_ollama.py` | source | 47 | 1,974 |
| `backend/coordinator/hub.py` | source | 337 | 16,818 |
| `backend/coordinator/identity.py` | source | 168 | 8,782 |
| `backend/coordinator/install_methods.py` | source | 394 | 18,880 |
| `backend/coordinator/local_engine.py` | source | 428 | 20,080 |
| `backend/coordinator/models.py` | source | 1,121 | 54,967 |
| `backend/coordinator/observer.py` | source | 197 | 7,425 |
| `backend/coordinator/ocr.py` | source | 593 | 28,298 |
| `backend/coordinator/ownership.py` | source | 160 | 6,026 |
| `backend/coordinator/pairing.py` | source | 189 | 8,268 |
| `backend/coordinator/paths.py` | source | 486 | 21,555 |
| `backend/coordinator/pdfgen.py` | source | 355 | 14,428 |
| `backend/coordinator/pdfrender.py` | source | 660 | 29,306 |
| `backend/coordinator/policy.py` | source | 197 | 8,737 |
| `backend/coordinator/proof.py` | source | 332 | 15,406 |
| `backend/coordinator/provisioning.py` | source | 617 | 29,622 |
| `backend/coordinator/readiness.py` | source | 170 | 9,120 |
| `backend/coordinator/recovery.py` | source | 362 | 18,116 |
| `backend/coordinator/release.py` | source | 204 | 7,966 |
| `backend/coordinator/repo.py` | source | 864 | 36,876 |
| `backend/coordinator/retrieval.py` | source | 318 | 13,303 |
| `backend/coordinator/router.py` | source | 409 | 18,344 |
| `backend/coordinator/runtime.py` | source | 953 | 43,417 |
| `backend/coordinator/runtime_llamacpp.py` | source | 253 | 12,526 |
| `backend/coordinator/sandbox_launcher.py` | source | 325 | 14,429 |
| `backend/coordinator/sandbox_local.py` | source | 507 | 25,006 |
| `backend/coordinator/sandbox_probe.py` | source | 120 | 5,659 |
| `backend/coordinator/server.py` | source | 4,842 | 262,720 |
| `backend/coordinator/test_app_archive.py` | source | 240 | 11,080 |
| `backend/coordinator/test_approval_note.py` | source | 1,350 | 68,483 |
| `backend/coordinator/test_approvals.py` | source | 425 | 20,734 |
| `backend/coordinator/test_c10.py` | source | 365 | 17,856 |
| `backend/coordinator/test_code_access.py` | source | 1,428 | 72,081 |
| `backend/coordinator/test_context.py` | source | 124 | 6,046 |
| `backend/coordinator/test_conversations.py` | source | 227 | 9,291 |
| `backend/coordinator/test_coordinator.py` | source | 552 | 29,978 |
| `backend/coordinator/test_credentials.py` | source | 443 | 18,832 |
| `backend/coordinator/test_desktop_surface.py` | source | 644 | 30,589 |
| `backend/coordinator/test_dispatch.py` | source | 1,050 | 48,525 |
| `backend/coordinator/test_document_generation.py` | source | 836 | 41,072 |
| `backend/coordinator/test_document_intent.py` | source | 394 | 20,252 |
| `backend/coordinator/test_documents.py` | source | 1,830 | 97,611 |
| `backend/coordinator/test_engine.py` | source | 1,038 | 47,896 |
| `backend/coordinator/test_execution4a.py` | source | 935 | 47,922 |
| `backend/coordinator/test_execution4b.py` | source | 342 | 16,667 |
| `backend/coordinator/test_execution4c.py` | source | 833 | 41,565 |
| `backend/coordinator/test_identity.py` | source | 355 | 17,567 |
| `backend/coordinator/test_model_runtime.py` | source | 2,081 | 111,854 |
| `backend/coordinator/test_models.py` | source | 843 | 43,072 |
| `backend/coordinator/test_observer.py` | source | 148 | 6,924 |
| `backend/coordinator/test_ocr.py` | source | 1,146 | 54,833 |
| `backend/coordinator/test_ownership_admission.py` | source | 425 | 18,542 |
| `backend/coordinator/test_paths.py` | source | 439 | 20,162 |
| `backend/coordinator/test_pdfrender.py` | source | 560 | 25,974 |
| `backend/coordinator/test_provisioning.py` | source | 413 | 18,276 |
| `backend/coordinator/test_readiness.py` | source | 137 | 6,889 |
| `backend/coordinator/test_reasoning.py` | source | 400 | 17,355 |
| `backend/coordinator/test_recovery.py` | source | 338 | 15,973 |
| `backend/coordinator/test_release.py` | source | 149 | 7,721 |
| `backend/coordinator/test_reliability.py` | source | 127 | 6,721 |
| `backend/coordinator/test_remote_code.py` | source | 449 | 21,349 |
| `backend/coordinator/test_repo_windows.py` | source | 606 | 28,654 |
| `backend/coordinator/test_sandbox_local.py` | source | 577 | 30,156 |
| `backend/coordinator/test_sandbox_probe.py` | source | 64 | 2,504 |
| `backend/coordinator/test_update_install.py` | source | 417 | 20,046 |
| `backend/coordinator/test_update_quiesce.py` | source | 116 | 4,394 |
| `backend/coordinator/test_updates.py` | source | 304 | 13,460 |
| `backend/coordinator/test_updates_beta.py` | source | 530 | 27,600 |
| `backend/coordinator/test_windows_durability.py` | source | 62 | 2,231 |
| `backend/coordinator/tuf_offline.py` | source | 127 | 5,933 |
| `backend/coordinator/updates.py` | source | 1,555 | 75,072 |
| `backend/coordinator/winfs.py` | source | 524 | 23,008 |
| `backend/coordinator/xlsx.py` | source | 397 | 16,768 |
| `backend/requirements-render.lock` | configuration/locks | 28 | 1,790 |
| `backend/requirements-runtime.lock` | configuration/locks | 29 | 1,776 |
| `backend/requirements.txt` | requirements | 22 | 1,311 |
| `backend/worker-image/Dockerfile` | configuration/locks | 45 | 1,796 |
| `backend/worker-image/Dockerfile.dockerignore` | configuration/locks | 20 | 618 |
| `backend/worker-image/README.md` | documentation | 51 | 3,103 |
| `backend/worker-image/provenance.json` | configuration/locks | 260 | 12,316 |
| `backend/worker-image/requirements.lock` | configuration/locks | 16 | 1,447 |
| `backend/worker/README.md` | documentation | 77 | 4,056 |
| `backend/worker/__init__.py` | source | 5 | 202 |
| `backend/worker/app.py` | source | 943 | 44,710 |
| `backend/worker/codegen.py` | source | 120 | 5,343 |
| `backend/worker/dispatch.py` | source | 534 | 24,566 |
| `backend/worker/executor.py` | source | 482 | 22,013 |
| `backend/worker/jobspec.py` | source | 284 | 12,554 |
| `backend/worker/kube.py` | source | 233 | 10,362 |
| `backend/worker/packages.py` | source | 444 | 19,904 |
| `backend/worker/pairing.py` | source | 275 | 11,680 |
| `backend/worker/pairing_cli.py` | source | 115 | 4,621 |
| `backend/worker/redis_client.py` | source | 344 | 13,318 |
| `backend/worker/runtime.py` | source | 200 | 9,481 |
| `backend/worker/test_executor.py` | source | 1,307 | 57,685 |
| `backend/worker/test_packages.py` | source | 345 | 15,739 |
| `backend/worker/test_validation.py` | source | 594 | 27,768 |
| `backend/worker/test_worker_app.py` | source | 614 | 27,435 |
| `backend/worker/test_worker_runtime.py` | source | 155 | 6,518 |
| `backend/worker/validate.py` | source | 331 | 13,630 |
| `deploy/__init__.py` | source | 0 | 0 |
| `deploy/distribution/README.md` | documentation | 58 | 3,719 |
| `deploy/distribution/workflows/advance-feed.yml` | configuration/locks | 163 | 6,935 |
| `deploy/distribution/workflows/deploy-site.yml` | configuration/locks | 62 | 2,061 |
| `deploy/distribution/workflows/refresh-feed.yml` | configuration/locks | 163 | 6,668 |
| `deploy/k3s/00-namespace.yaml` | configuration/locks | 46 | 1,200 |
| `deploy/k3s/10-redis.yaml` | configuration/locks | 158 | 5,246 |
| `deploy/k3s/20-worker.yaml` | configuration/locks | 265 | 10,154 |
| `deploy/k3s/30-runtime-egress.yaml` | configuration/locks | 29 | 1,095 |
| `deploy/k3s/40-executor.yaml` | configuration/locks | 173 | 7,049 |
| `deploy/k3s/50-validation.yaml` | configuration/locks | 313 | 14,059 |
| `deploy/k3s/__init__.py` | source | 0 | 0 |
| `deploy/k3s/checks/__init__.py` | source | 0 | 0 |
| `deploy/k3s/checks/inference-in-pod.sh` | source | 80 | 3,255 |
| `deploy/k3s/checks/netpolicy-allowed.yaml` | configuration/locks | 91 | 3,882 |
| `deploy/k3s/checks/netpolicy-denied.yaml` | configuration/locks | 106 | 4,947 |
| `deploy/k3s/checks/pod-network-check.yaml` | configuration/locks | 65 | 2,439 |
| `deploy/k3s/checks/pod_inference_check.py` | source | 161 | 6,475 |
| `deploy/k3s/checks/test_inference_check.py` | source | 227 | 9,706 |
| `deploy/k3s/host/__init__.py` | source | 0 | 0 |
| `deploy/k3s/host/aegisforge-cluster-guard.service` | configuration/locks | 16 | 524 |
| `deploy/k3s/host/aegisforge-guard.sh` | source | 276 | 11,419 |
| `deploy/k3s/host/aegisforge-ollama-guard.service` | configuration/locks | 17 | 732 |
| `deploy/k3s/host/aegisforge-ollama-proxy.service` | configuration/locks | 14 | 501 |
| `deploy/k3s/host/aegisforge-ollama-proxy.socket` | configuration/locks | 14 | 473 |
| `deploy/k3s/host/aegisforge-worker-guard.service` | configuration/locks | 24 | 866 |
| `deploy/k3s/host/aegisforge-worker-proxy.service` | configuration/locks | 19 | 783 |
| `deploy/k3s/host/aegisforge-worker-proxy.socket` | configuration/locks | 22 | 884 |
| `deploy/k3s/host/k3s-requires-guard.conf` | configuration/locks | 5 | 223 |
| `deploy/k3s/host/test_guard.py` | source | 486 | 21,735 |
| `deploy/k3s/test_manifests.py` | source | 847 | 41,353 |
| `desktop/README.md` | documentation | 266 | 14,414 |
| `desktop/TESTING.md.in` | documentation | 50 | 1,479 |
| `desktop/__init__.py` | source | 9 | 326 |
| `desktop/__main__.py` | source | 142 | 6,268 |
| `desktop/build.py` | source | 1,531 | 79,292 |
| `desktop/deb_root.py` | source | 1,062 | 51,052 |
| `desktop/engine/engine-pins.json` | configuration/locks | 43 | 1,894 |
| `desktop/engine/fetch.py` | source | 219 | 9,022 |
| `desktop/icons/Refinix.icns` | media/binary | — | 1,086,252 |
| `desktop/icons/Refinix.ico` | media/binary | — | 89,917 |
| `desktop/icons/refinix-128.png` | media/binary | — | 19,553 |
| `desktop/icons/refinix-16.png` | media/binary | — | 854 |
| `desktop/icons/refinix-256.png` | media/binary | — | 55,890 |
| `desktop/icons/refinix-32.png` | media/binary | — | 2,418 |
| `desktop/icons/refinix-48.png` | media/binary | — | 4,360 |
| `desktop/icons/refinix-512.png` | media/binary | — | 169,309 |
| `desktop/icons/refinix-64.png` | media/binary | — | 6,634 |
| `desktop/install_check.py` | source | 85 | 3,534 |
| `desktop/lifecycle.py` | source | 802 | 35,231 |
| `desktop/linux/AppRun` | source | 5 | 250 |
| `desktop/linux/com.refinix.desktop.policy` | configuration/locks | 64 | 2,932 |
| `desktop/linux/control.in` | requirements | 11 | 393 |
| `desktop/linux/refinix.desktop` | configuration/locks | 9 | 197 |
| `desktop/macos/entitlements.plist` | configuration/locks | 15 | 661 |
| `desktop/packaging-tools.json` | configuration/locks | 72 | 4,013 |
| `desktop/packaging_plan.py` | source | 441 | 20,380 |
| `desktop/python-version-windows.txt` | requirements | 1 | 8 |
| `desktop/python_runtime.py` | source | 199 | 9,423 |
| `desktop/qualify_control.py` | source | 80 | 3,517 |
| `desktop/refinix.py` | source | 127 | 5,570 |
| `desktop/refinix.spec` | source | 75 | 3,685 |
| `desktop/requirements-build-linux.lock` | configuration/locks | 6 | 583 |
| `desktop/requirements-build-macos.lock` | configuration/locks | 7 | 424 |
| `desktop/requirements-build-windows.lock` | configuration/locks | 10 | 920 |
| `desktop/requirements-desktop.txt` | requirements | 7 | 433 |
| `desktop/requirements-linux.lock` | configuration/locks | 18 | 1,382 |
| `desktop/requirements-macos.lock` | configuration/locks | 101 | 6,173 |
| `desktop/requirements-windows.lock` | configuration/locks | 32 | 2,438 |
| `desktop/setup-macos.command` | source | 38 | 2,370 |
| `desktop/setup_py2app.py` | source | 190 | 9,634 |
| `desktop/shell.py` | source | 1,040 | 46,183 |
| `desktop/test_build.py` | source | 781 | 43,736 |
| `desktop/test_deb_root.py` | source | 625 | 31,620 |
| `desktop/test_dependency_pins.py` | source | 135 | 5,761 |
| `desktop/test_engine_fetch.py` | source | 60 | 2,148 |
| `desktop/test_install_flow.py` | source | 200 | 9,518 |
| `desktop/test_lifecycle.py` | source | 643 | 29,233 |
| `desktop/test_packaging.py` | source | 391 | 19,882 |
| `desktop/test_qualify_control.py` | source | 77 | 3,388 |
| `desktop/test_review_fixes.py` | source | 325 | 15,609 |
| `desktop/test_update_apply.py` | source | 752 | 34,994 |
| `desktop/test_update_methods.py` | source | 363 | 15,434 |
| `desktop/test_update_windows_native.py` | source | 178 | 7,508 |
| `desktop/update_apply.py` | source | 1,279 | 62,928 |
| `desktop/update_windows.py` | source | 327 | 15,041 |
| `desktop/updates/beta-feed.json` | configuration/locks | 6 | 292 |
| `desktop/updates/beta-root.json` | configuration/locks | 71 | 1,912 |
| `desktop/updates/internal-feed.json` | configuration/locks | 3 | 42 |
| `desktop/updates/internal-root.json` | configuration/locks | 1 | 1,568 |
| `desktop/windows/refinix.iss` | source | 149 | 5,721 |
| `docs/PROJECT.md` | documentation | 1,560 | 78,248 |
| `docs/README.md` | documentation | 190 | 9,050 |
| `docs/TechStack.md` | documentation | 153 | 10,995 |
| `docs/architecture.md` | documentation | 582 | 30,814 |
| `docs/archive/c03-repair-handoff.md` | documentation | 97 | 5,236 |
| `docs/archive/c04-ubuntu-build-handoff.md` | documentation | 213 | 10,165 |
| `docs/archive/c05-ubuntu-deployment-handoff.md` | documentation | 668 | 28,054 |
| `docs/archive/c06-distributed-execution-handoff.md` | documentation | 528 | 19,623 |
| `docs/archive/c07-c10-runtime-handoff.md` | documentation | 431 | 17,828 |
| `docs/archive/c08-dependency-plan.md` | documentation | 205 | 9,869 |
| `docs/archive/handover-pack.md` | documentation | 290 | 16,674 |
| `docs/archive/prototype-task-record.md` | documentation | 688 | 58,560 |
| `docs/beta-execution-handoff.md` | documentation | 1,505 | 136,708 |
| `docs/beta-user-direction-2026-10-05.md` | documentation | 235 | 20,017 |
| `docs/devicespecifications.md` | documentation | 532 | 32,587 |
| `docs/evaluation.md` | documentation | 1,393 | 105,860 |
| `docs/images/refinix-chat.png` | media/binary | — | 117,161 |
| `docs/images/refinix-code.png` | media/binary | — | 107,079 |
| `docs/images/refinix-documents.png` | media/binary | — | 154,973 |
| `docs/images/refinix-settings.png` | media/binary | — | 134,169 |
| `docs/model-catalog.md` | documentation | 627 | 45,393 |
| `docs/prd.md` | documentation | 364 | 24,573 |
| `docs/releases.md` | documentation | 518 | 40,893 |
| `docs/security.md` | documentation | 541 | 31,881 |
| `docs/worker-operations.md` | documentation | 133 | 9,579 |
| `docs/workflow-diagram.html` | source | 502 | 29,940 |
| `docs/workflows.md` | documentation | 420 | 20,456 |
| `fixtures/__init__.py` | source | 0 | 0 |
| `fixtures/c07/__init__.py` | source | 0 | 0 |
| `fixtures/c07/code/expected.json` | configuration/locks | 50 | 2,492 |
| `fixtures/c07/code/pumpcheck/pumpcheck/__init__.py` | source | 1 | 80 |
| `fixtures/c07/code/pumpcheck/pumpcheck/limits.py` | source | 27 | 805 |
| `fixtures/c07/code/pumpcheck/tests/__init__.py` | source | 0 | 0 |
| `fixtures/c07/code/pumpcheck/tests/test_limits.py` | source | 38 | 1,286 |
| `fixtures/c07/documents/expected.json` | configuration/locks | 271 | 8,503 |
| `fixtures/c07/documents/inspection-report-scan.pdf` | media/binary | — | 43,770 |
| `fixtures/c07/documents/inspection-report.txt` | fixture text | 55 | 1,659 |
| `fixtures/c07/documents/sop-mech-014.txt` | fixture text | 55 | 1,851 |
| `fixtures/c07/make_scan.py` | source | 209 | 8,774 |
| `fixtures/c07/provenance.json` | configuration/locks | 67 | 3,905 |
| `fixtures/c07/rehash.py` | source | 46 | 1,495 |
| `fixtures/c07/test_fixtures.py` | source | 382 | 18,639 |
| `frontend/README.md` | documentation | 50 | 2,673 |
| `frontend/app/app.css` | source | 1,523 | 58,574 |
| `frontend/app/app.js` | source | 6,556 | 255,909 |
| `frontend/app/assets/refinix-mark.png` | media/binary | — | 16,041 |
| `frontend/app/assets/refinix-wordmark.png` | media/binary | — | 48,166 |
| `frontend/app/code.html` | source | 289 | 13,894 |
| `frontend/app/control.html` | source | 384 | 19,067 |
| `frontend/app/fixture.html` | source | 120 | 4,841 |
| `frontend/app/fixture.js` | source | 240 | 9,222 |
| `frontend/app/index.html` | source | 287 | 13,559 |
| `frontend/app/markdown.js` | source | 333 | 10,890 |
| `frontend/app/overrides.css` | source | 522 | 17,346 |
| `frontend/app/refinix.css` | source | 2,379 | 71,037 |
| `frontend/app/test-code-surface.cjs` | source | 866 | 35,915 |
| `frontend/app/test-composer.cjs` | source | 1,008 | 45,589 |
| `frontend/app/test-control-centre.cjs` | source | 615 | 29,087 |
| `frontend/app/test-conversations.cjs` | source | 130 | 6,342 |
| `frontend/app/test-models-card.cjs` | source | 686 | 31,028 |
| `frontend/app/test-proof-card.cjs` | source | 302 | 12,377 |
| `frontend/app/test-rendering.cjs` | source | 360 | 13,890 |
| `frontend/app/test-update-control.cjs` | source | 376 | 17,950 |
| `frontend/design/README.md` | documentation | 697 | 37,913 |
| `frontend/design/app.css` | source | 734 | 26,386 |
| `frontend/design/assets/About US.png` | media/binary | — | 1,927,488 |
| `frontend/design/assets/Brand/refinix-logo-horizontal.jpeg` | media/binary | — | 33,272 |
| `frontend/design/assets/Brand/refinix-logo-stacked.jpeg` | media/binary | — | 81,136 |
| `frontend/design/assets/README.md` | documentation | 168 | 7,761 |
| `frontend/design/assets/deity.png` | media/binary | — | 707,934 |
| `frontend/design/assets/evidence-loop.mp4` | media/binary | — | 4,100,131 |
| `frontend/design/assets/evidence-loop.webm` | media/binary | — | 1,957,919 |
| `frontend/design/assets/hero-loop.mp4` | media/binary | — | 15,754,698 |
| `frontend/design/assets/hero-loop.webm` | media/binary | — | 4,950,238 |
| `frontend/design/assets/hero-poster.jpg` | media/binary | — | 83,193 |
| `frontend/design/assets/intro video.mp4` | media/binary | — | 1,849,106 |
| `frontend/design/assets/intro-video-poster.jpg` | media/binary | — | 110,223 |
| `frontend/design/assets/intro.webm` | media/binary | — | 8,288,238 |
| `frontend/design/assets/logo-silver-src.jpg` | media/binary | — | 72,325 |
| `frontend/design/assets/pillar.png` | media/binary | — | 1,870,817 |
| `frontend/design/assets/refinix-mark.png` | media/binary | — | 16,041 |
| `frontend/design/assets/refinix-wordmark.png` | media/binary | — | 48,166 |
| `frontend/design/assets/rokunin-sync-logo.png` | media/binary | — | 496,795 |
| `frontend/design/assets/sun.png` | media/binary | — | 401,803 |
| `frontend/design/chat.css` | source | 212 | 7,442 |
| `frontend/design/chat.html` | source | 283 | 11,626 |
| `frontend/design/code.css` | source | 109 | 3,358 |
| `frontend/design/code.html` | source | 282 | 12,573 |
| `frontend/design/control.css` | source | 145 | 5,082 |
| `frontend/design/control.html` | source | 420 | 23,047 |
| `frontend/design/docs.css` | source | 555 | 14,177 |
| `frontend/design/docs.html` | source | 832 | 37,642 |
| `frontend/design/documents.css` | source | 162 | 4,856 |
| `frontend/design/documents.html` | source | 321 | 14,781 |
| `frontend/design/onboarding-install.html` | source | 179 | 8,645 |
| `frontend/design/onboarding.css` | source | 257 | 8,882 |
| `frontend/design/onboarding.html` | source | 252 | 11,112 |
| `frontend/design/pairing.css` | source | 156 | 5,129 |
| `frontend/design/pairing.html` | source | 175 | 7,967 |
| `frontend/design/shell.js` | source | 126 | 5,462 |
| `frontend/design/site.css` | source | 2,166 | 82,804 |
| `frontend/design/site.html` | source | 1,289 | 62,124 |
| `frontend/design/tokens.css` | source | 349 | 14,986 |
| `qualification-artifacts/macos/mac17-3-m5-16gb/ollama-0.33.3-qwen3.5-4b-q4-k-m.json` | configuration/locks | 254 | 8,984 |
| `qualification-artifacts/macos/mac17-3-m5-16gb/ollama-0.34.2-qwen3.5-4b-q4-k-m-chat.json` | configuration/locks | 94 | 3,170 |
| `qualification-artifacts/macos/mac17-3-m5-16gb/ollama-0.34.2-qwen3.5-4b-q4-k-m-code-proposal.json` | configuration/locks | 100 | 3,411 |
| `qualification-artifacts/macos/macos-applesilicon-metal-16g/parity-llamacpp-b11390-metal-vs-ollama-2026-10-04.json` | configuration/locks | 710 | 19,787 |
| `qualification-artifacts/macos/macos-applesilicon-metal-16g/qualification-managed-b11390-metal-2026-10-05.json` | configuration/locks | 230 | 8,148 |
| `scripts/build-brand-assets.py` | source | 136 | 5,303 |
| `scripts/build-site.sh` | source | 181 | 8,710 |
| `scripts/engine_parity.py` | source | 512 | 24,795 |
| `scripts/image-digests.py` | source | 129 | 5,215 |
| `scripts/install-hooks.sh` | source | 38 | 1,075 |
| `scripts/measure_performance.py` | source | 264 | 11,710 |
| `scripts/od03_runtime_comparison.py` | source | 437 | 17,508 |
| `scripts/qualification_record.py` | source | 170 | 7,803 |
| `scripts/qualify-ocr-worker.ps1` | source | 45 | 2,629 |
| `scripts/qualify_deb.py` | source | 566 | 27,192 |
| `scripts/qualify_execution.py` | source | 632 | 31,848 |
| `scripts/qualify_macos.py` | source | 231 | 10,860 |
| `scripts/qualify_package_launch.py` | source | 223 | 9,704 |
| `scripts/qualify_sandbox.py` | source | 173 | 8,145 |
| `scripts/qualify_update_journey.py` | source | 454 | 21,459 |
| `scripts/qualify_windows.py` | source | 157 | 7,622 |
| `scripts/refinix` | source | 66 | 2,819 |
| `scripts/release_assemble.py` | source | 489 | 24,905 |
| `scripts/requirements-release.lock` | configuration/locks | 180 | 14,712 |
| `scripts/setup-branch-protection.sh` | source | 322 | 12,251 |
| `scripts/test_build_site.py` | source | 212 | 11,520 |
| `scripts/test_ci_apt.py` | source | 68 | 3,396 |
| `scripts/test_od03_parser.py` | source | 240 | 10,492 |
| `scripts/test_qualify_execution.py` | source | 123 | 5,905 |
| `scripts/test_qualify_sandbox.py` | source | 43 | 2,084 |
| `scripts/test_refinix_launcher.py` | source | 99 | 4,101 |
| `scripts/test_release_assemble.py` | source | 250 | 12,552 |
| `scripts/test_verify_public.py` | source | 195 | 11,820 |
| `scripts/test_workflows.py` | source | 361 | 18,859 |
| `scripts/update_repository.py` | source | 1,335 | 67,366 |
| `scripts/verify_public.py` | source | 144 | 6,755 |
| `tasks.md` | documentation | 629 | 37,409 |

### Publication and independent-review execution

The user explicitly requests adding the size assessment to PR #88 and then a single fresh-context subagent audit of the entire PR. Published the exact 34,938-character assessment as [comment 6720520876](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720520876), including the complete inline 383-file inventory and committed/working-tree reconciliation. The body-only description update is 8,450 characters and links this assessment; the original 12 comment bodies, title, refs and draft/conflict guard were preserved. Fresh connector readback matched the comment and description exactly; 13 discussion entries were present. The existing authenticated CLI performed the approved writes because the connector previously returned 403 for comment writes; no repeated connector write, source commit/push or branch/ref change.

After publication, spawned exactly one subagent, `pr88_cold_review`, with `fork_turns="none"` and the PR URL as its handoff entry point. The prompt supplies the task/constraints but no prior verdict or finding counts. It asks for all published records and per-ID source-supported dispositions, repair/cleanup/numeric/evidence review, completeness and contradictions. It forbids reading the parent's unpublished local report/ledger history/scratch artifacts for context, fixes, application tests/imports/native/live operations, Git/GitHub writes and further delegation. It may read repository authorities/source and write its own temporary result. This is fresh conversation context on the same shared workspace/tools, not an externally isolated cloud service. Its independent result and any follow-up publication will be recorded after completion.

### Independent audit result and coverage-provenance response

The fresh-context subagent completed its audit of the full 13-comment PR snapshot, the original one-file patch, authorities/pinned source, selected test definitions and primary upstream premises. Its complete [independent report](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720704729) is published verbatim with a provenance wrapper, 51,711 characters. It gives every R01–R73 ID one disposition: **72 source mechanisms accepted (5 P1,67 P2), zero retained findings rejected; R01 remains withdrawn/needs policy evidence**. Acceptance is conditional source support under the stated triggers, not an executed exploit, repaired behavior or native/device/release acceptance. It ran no application tests/imports/proofs/native/model/device/host operations and made no repository/GitHub changes. The parent checked all 73 rows, priority totals and pinned-source permalink bounds before publication; it did not rewrite the independent verdict.

The agent found one P2 issue in the PR publication itself: the recorded 100% source-reading numerator relied on unpublished per-file/range metadata and omitted Sessions 07–15 coverage introductions/tables. The source-size denominator and findings were independently reproducible; that gap was not a 73rd retained application finding or proof that source had not been read. It also noted overlong legacy range endpoints that should be normalized to the actual pinned file length.

The response publishes [coverage-provenance Part 1](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720728845), 51,197 characters: omitted historical reading records, exact raw-public-input recipe and a portable source/text-only replay script. [Part 2](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720734767), 42,180 characters, publishes every one of the 301 normalized file ranges, sufficient raw-record/session attribution witnesses, explicit CSS-comment completion, excluded-reference boundaries, and all per-file historical increments. Legacy provisioning 345–652 normalizes to 345–617; no nonexistent line receives credit. The original historical text is preserved rather than silently corrected.

The parent replayed the union using only the historical PR-head report, exact raw bodies of the original 13 listed comments and the published supplemental-record block. All groups and every per-file reviewed/remaining range match the frozen coverage snapshot: 118,208/118,208, 301 full files. The 19 unresolved corpus references are excluded Markdown authorities, including duplicates, with no source credit. Starting from the current manifest and subtracting normalized additions independently reconstructs each previous per-file snapshot: Session17=68,982;18=77,211;19=97,034;20=108,702;21=118,208. The published disjoint increments are 8,229 /19,823 /11,668 /9,506. This is recorded physical-reading metadata, not new source inspection, proof of human/agent reading, executable test coverage or package acceptance. No parent scratch JSON is required to reproduce the published union/arithmetic.

Fresh connector readback matched the assessment, independent report and both supplements exactly, preserved all 12 earlier comment bodies and confirmed 16 discussion entries. The body-only description is 10,383 characters and links every new record; PR title/refs/draft/unmerged/nonmergeable guard, three commits and one report-file diff remain unchanged. Following publication, the same subagent was resumed to independently check whether the public response resolves its P2 gap; the original verdict remains a dated snapshot. Its recheck and final record/publication results will be appended after completion. No additional agent was spawned.

### Independent follow-up and final publication state

The same subagent independently checked the 16-comment public response and published its [separate follow-up](https://github.com/prachi-satbhai0741/Refinix/pull/88#issuecomment-6720824893), 9,547 characters including the provenance wrapper. It **fully resolves the original P2 publication/recomputation gap**: all 301 unique paths and pinned lengths, 118,208 credited lines, every final range, all 337 H/C/S raw-record witnesses, the 19 excluded Markdown references, and every Session17–21 group/per-file historical increment reproduce from the public inputs. Seven empty source files correctly add zero lines and need no witness. Five overlong path-qualified legacy ranges normalize to pinned endpoints, with no nonexistent line credited. The recheck independently rebuilt chronological attributed unions with the pre-Session18 CSS-comment exclusion, not just reverse arithmetic.

The reviewer records one nonblocking **P3 counting-parser metadata issue**, separate from the retained application findings: C6:L12's bare `qualification workflow 126-140` and `CI 42-64` shorthand can inherit the preceding Dockerfile context. Raw evidence metadata includes an empty `[126,45]` interval and a wrongly assigned `42-45`; explicit correct workflow marks and an earlier complete Dockerfile record make this numerically inert, and selected manifest witnesses depend on neither. The original P2 remains resolved. A later parser cleanup should omit empty/out-of-file evidence and explicitly resolve that shorthand, preserving historical text and all correct unions. No such code change or application fix is made here.

The original independent-report artifact remains unchanged, SHA-256 `28b5f6099da40c6190b29126932fe19abdf9aebe31c250118862ff887a8ce49a`. The follow-up uses only public PR inputs/pinned source; neither parent scratch artifacts nor local ledger history supplied a coverage fact. It ran only inspected standard-library source/text/count processing and allowed Git reads, with no application tests/imports/proofs/native/device/model/host operations or Git/GitHub writes. The original source-supported per-ID dispositions and six-outcome plan remain unchanged; no new application bug is promoted.

The final body-only PR description is 11,915 characters and links all five new posts: assessment6720520876(34,938characters), independent audit6720704729(51,711), provenancePart1 6720728845(51,197), provenancePart2 6720734767(42,180), and independent recheck6720824893(9,547). Fresh connector readback matched every body and the description exactly, confirmed unique posts and all 12 older comment bodies unchanged, with 17 discussion entries. Title/head/base/open/draft/unmerged/nonmergeable/three-commit/one-report-file guard matches the pre-task baseline. No source commit/push, new PR, merge, branch/ref/release/feed or protected-document change occurred. The single requested subagent has finished; no additional agent was spawned.

Implementation context is now accessible from PR #88 alone, with dated findings, source links, plan, footprint candidates, Windows observations, independent dispositions, normalized reading provenance and the remaining P3 limitation. This publication does not authorise deletion, resolve R01 policy, establish old test execution, diagnose the friend's machine or qualify an installer/device/release. Final local record/source-preservation checks follow below.

Observed final checks passed on 8 November 2026: five exact unique published bodies and the 11,915-character description, all 12 older comment bodies preserved, all reading-map links and PR title/refs/open/draft/unmerged/nonmergeable/three-commit/one-file guard unchanged. The original independent report's hash/verbatim body, 73 unique dispositions (72 accepted source mechanisms,5 P1/67 P2,R01 policy hold), separate follow-up and visible P3 note match the publication. All 383 frozen inventory sizes/counts outside the disclosed changing ledgers and the 22/7,308 candidate totals passed; current, frozen and public-replay coverage groups/per-file ranges match at 301 files/118,208 lines. Sessions01–24/R01–R73, all72planIDs, new ledger anchors/headings, whitespace/final newlines and `git diff --check` passed. Prior Session01–23 bodies and pre-task ledger prefixes were preserved. Exact dirty paths, empty index, `aditya`, HEAD and source tree match the pre-task snapshot. Source-only count replay, historical delta validation and independent recheck are metadata verification, not new application tests. Final payload/readback evidence is under `/private/tmp/refinix-publication-session24`; coverage snapshot `/private/tmp/refinix-review-coverage-session24.json`. No application fix, deletion, native/device action, additional agent, source commit/push or protected-document/global-memory change occurred.

## Session 25 — 2 December 2026 — Cross-model forensic audit and missed defects (R74–R79)

Requested: independently challenge the existing 72 retained findings against live source on `aditya` (`747dbbc`, application source tree identical to `e6b9858d880c8200cce6e8a4ca2784190c662f44`) and identify any defects missed by Sessions 01–24 so the implementing agent has complete context before starting new feature work. Review only; no application source changes, test runs or Git writes performed during this audit pass.

### Meta-review of Sessions 01–24

- Spot-checks of high-impact mechanisms (`R02`, `R07`, `R11`, `R12`, `R13`, `R14`, `R48`, `R49`) confirm all are still present in live source, and Session 22's six-group execution order remains sound.
- **R01** remains withdrawn pending an explicit product policy decision on post-approval expiry lifetime; do not implement it as a bug.
- **R48 (P1, `winfs.py`)** is confirmed in source (`METADATA_ONLY` + `SHARE_READ_WRITE` on ancestor directory handles), but remains a conditional Windows-only boundary issue requiring concurrent filesystem mutation and native Windows verification; keep it scoped to its own Windows-verified PR rather than blocking macOS/Linux standalone batches.
- **R14 + R75 paired fix constraint:** fixing `R14` (`Keychain.store` in `backend/coordinator/credentials.py`) to stop storing hex via `-X` will silently corrupt tokens on read unless paired with `R75` (`Keychain.load` unconditionally runs `bytes.fromhex()`).
- **Clean counterchecks confirmed:** zero `innerHTML` sinks in `frontend/app/`, strict `Host`/`Origin`/`Sec-Fetch-Site` local CSRF checks in `backend/coordinator/server.py:4181-4190`, and sound offline TUF chain verification in `backend/coordinator/tuf_offline.py`.

### R74 — P1 — Windows Credential Manager passes an unreferenced temporary buffer to `CredWriteW`

- Exposure: Windows credential storage (`CredentialManager.store`) whenever Refinix stores a pairing/worker secret on Windows.
- Source: `backend/coordinator/credentials.py:294-302`.
- Trigger: store any credential via `CredentialManager.store(account, secret)` on Windows.
- Evidence: `record.CredentialBlob = ctypes.cast(ctypes.create_string_buffer(blob, len(blob)), ctypes.POINTER(ctypes.c_char))` constructs a temporary `ctypes` buffer inline without binding it to a local variable. Assigning the `ctypes.cast` pointer to a `Structure` pointer field copies the raw address without keeping the underlying buffer object alive, so CPython can reclaim the memory before `advapi.CredWriteW(ctypes.byref(record), 0)` reads `record.CredentialBlob`.
- Consequence: use-after-free on Windows — `CredWriteW` may persist freed/corrupted bytes (breaking subsequent authentication) or trigger an access violation.
- Minimal correction recommendation: bind `buf = ctypes.create_string_buffer(blob, len(blob))` to a local variable before casting so the buffer stays alive across `advapi.CredWriteW`. Verify with a unit test that forces `gc.collect()` before a mocked `CredWriteW` inspects `CredentialBlob[:CredentialBlobSize]` and asserts exact `blob` bytes.

### R75 — P2 — macOS Keychain load unconditionally hex-decodes returned tokens

- Exposure: macOS credential storage (`Keychain.load`), directly coupled to `R14` (`Keychain.store`).
- Source: `backend/coordinator/credentials.py:165-170`.
- Trigger: load any stored secret whose raw UTF-8 value happens to be valid even-length ASCII hex (for example a hex token), or load a non-hex value after `R14` stops writing via `security ... -X <hex>`.
- Evidence: `Keychain.load` unconditionally attempts `bytes.fromhex(value).decode("utf-8")` and only falls back to `value` on `ValueError` or `UnicodeDecodeError`.
- Consequence: valid hex tokens are silently double-decoded into corrupted bytes/strings on read, and a standalone fix to `R14` breaks token round-trips.
- Minimal correction recommendation: coordinate with `R14` using an explicit encoding prefix/marker or native `SecItemCopyMatching` returning raw bytes, with safe one-way migration only for legacy hex-encoded entries. Verify with a round-trip test storing a valid ASCII-hex token (e.g. `"61626364"`) and asserting it loads back verbatim.

### R76 — P2 — Public release verifier opens and truncates targets before checking HTTPS and misparses `SHA256SUMS`

- Exposure: operator public-release verification script (`scripts/verify_public.py`), companion to `R12` and `R13`.
- Source: `scripts/verify_public.py:53-66,91-93`.
- Trigger: pass a non-HTTPS download URL (or redirect chain starting over `http://`) to `download()`, or verify a standard `sha256sum` file containing binary-mode `*filename` entries, comments or blank/malformed lines.
- Evidence: `download()` calls `opener.open(request, ...)` and `open(target, "wb")` before checking `final.startswith("https://")`, never rejecting a non-HTTPS initial URL before connecting and truncating `target`. Separately, `sums = dict((line.split()[1], line.split()[0]) ...)` retains the leading `*` on binary-mode `sha256sum` lines (causing filename lookup mismatches) and raises `IndexError` on lines with fewer than two whitespace-separated tokens.
- Consequence: a non-HTTPS URL initiates plaintext network traffic and truncates/creates the local target file before failing; valid standard `SHA256SUMS` files fail verification or crash the verifier.
- Minimal correction recommendation: validate `url.startswith("https://")` before opening the network request or target file (and write to a temp file inside the verified destination directory per `R12`), and parse `SHA256SUMS` by stripping an optional leading `*` on the filename token while rejecting malformed lines explicitly. Verify with tests passing an `http://` URL (asserting `target` is never created) and parsing `*Refinix.zip` plus malformed/comment lines.

### R77 — P2 — Six SQLite writers bypass `db.LOCK` on the shared coordinator connection

- Exposure: standalone coordinator under concurrent HTTP/SSE requests on `ThreadingHTTPServer` using the single shared `sqlite3.Connection` (`check_same_thread=False`).
- Source: `backend/coordinator/db.py:961` (`rename_chat`), `972` (`set_pinned`), `985` (`delete_chat`), `1083` (`set_draft`), `1099` (`clear_draft_if_matches`), `1735` (`set_conversation_repo`).
- Trigger: concurrent browser autosave (`set_draft`), chat metadata updates, or Code repo binding executing at the same time as any `@serialized` writer (`add_message`, `append_event`, `set_attempt_state`, etc.).
- Evidence: all six functions open `with conn:` directly without the `@serialized` decorator (`db.LOCK`). `set_draft` is triggered repeatedly during typing while background streaming or job-state threads hold transactions on the same connection.
- Consequence: interleaved transactions on a shared SQLite connection can raise `sqlite3.OperationalError: cannot start a transaction within a transaction` or prematurely commit another thread's partial transaction.
- Minimal correction recommendation: decorate all six functions with `@serialized` (and audit unlocked shared-connection readers in the same pass). Verify with a multi-threaded stress test running concurrent `set_draft` and `add_message` calls over 500 operations with zero `sqlite3.OperationalError`.

### R78 — P2 — Worker `/v1/health` and `/v1/capabilities` crash HTTP 500 when Redis is unreachable

- Exposure: deferred worker HTTP API (`backend/worker/app.py`).
- Source: `backend/worker/app.py:303-307`.
- Trigger: call `/v1/health` or `/v1/capabilities` while `_receipt_backend` is configured and Redis experiences a transient connection or command error.
- Evidence: `_node()` calls `_receipt_backend.active_attempts(relationship_id)` inside a list comprehension without catching `dispatch.DispatchError`, directly contradicting the comment at lines 300–302 stating that `queue_depth` stays `None` when Redis cannot be observed.
- Consequence: a transient Redis blip turns health and capability probes into unhandled HTTP 500 responses instead of reporting `queue_depth: null`.
- Minimal correction recommendation: wrap the `_receipt_backend.active_attempts(...)` loop in `try ... except dispatch.DispatchError: active = None`. Verify with a unit test injecting a failing Redis receipt backend and asserting `/v1/health` returns HTTP 200 with `queue_depth: null`.

### R79 — P2 — Markdown renderer allows nested anchor elements and closes 4-backtick code fences early

- Exposure: standalone Chat and Documents rendered output in `frontend/app/markdown.js`.
- Source: `frontend/app/markdown.js:55-68,208-216`.
- Trigger: model output containing nested markdown links (`[outer [inner](https://b.com)](https://a.com)`) or a 4-backtick fenced code block wrapping an inner 3-backtick markdown snippet.
- Evidence: link parsing recursively calls `appendInline(a, label)` without disallowing nested links, producing invalid nested `<a>` elements in the DOM. Separately, the fenced code parser matches the closing fence using `fence[1][0].repeat(3)` instead of the opening fence's actual character count (`fence[1].length`).
- Consequence: invalid nested anchor DOM breaks click/focus semantics, and outer 4-backtick code blocks displaying markdown examples split prematurely into broken prose and stray code blocks.
- Minimal correction recommendation: pass an `inLink` flag (or plain-text/non-link inline mode) when rendering link labels so nested `<a>` elements are never emitted, and require closing fences to have at least the opening fence's run length (`fence[1].length`). Verify with DOM rendering tests asserting zero `a a` descendants and single-block rendering of a 4-backtick block containing a 3-backtick fence.

### Cumulative total (Session 25)

Cumulative total: **78 retained findings (6 P1, 72 P2)** — 6 P1, 53 Standalone Beta P2, 19 Deferred Worker/K3s P2; `R01` remains withdrawn/policy hold. Execution-batch placement relative to Session 22: fold `R77` into Group 1 (local safety/DB concurrency), `R76` into Group 3 (alongside `R12`/`R13`), `R79` into Group 2 (Chat/Documents/Code correctness), and `R74`, `R75` (paired with `R14`), and `R78` into Group 6 (credentials and worker/peer hardening).

## Session 26 — 2 December 2026 — Deep download-latency, cold-start & OS-compatibility audit (R80–R86)

Requested: go deeper into download latency, partial-resume handling, cold-start performance, and cross-OS (macOS/Windows/Linux) compatibility bugs on `aditya` (`747dbbc`), and record clear handoff expectations so the implementing agent reasons through each finding independently, fixes cautiously with targeted regressions, and runs an end-to-end workflow audit to catch cross-step workflow regressions. Review only; no application source edits, test runs or Git writes performed.

### Implementing-agent protocol (for Fable 5.2 / Opus 5.5)

- **Reason before patching:** treat every `R02`–`R86` entry as a verified lead, not a blind patch spec. Re-read the live producer/consumer code first, confirm the exact trigger and invariants, and note any coupling (for example `R14` + `R75` in `credentials.py`, `R12` + `R13` + `R76` in `verify_public.py`, and `R71` + `R80` + `R81` in `provisioning.py`).
- **Fix in small, testable batches with binary checks:** write a failing regression test for each mechanism before or alongside the fix, run the relevant offline suites, and verify no adjacent invariants regress.
- **Run a full workflow audit after each batch:** after unit tests pass, trace the end-to-end user workflows affected by that batch (Model Browse -> Download -> Resume/Cancel -> Verify -> Load -> Stream; Chat/Documents/Code propose -> validate -> apply -> undo; Update check -> download -> prepare -> apply/rollback) to catch state-machine, UI-sync, or cross-OS edge cases that unit tests miss.

### R80 — P2 — Model downloads and Hub API calls allocate an unclosed `urllib3.PoolManager` per request and do not auto-resume mid-stream drops

- Exposure: standalone model provisioning and Settings → Models Browse (`backend/coordinator/provisioning.py`, `backend/coordinator/hub.py`).
- Source: `backend/coordinator/provisioning.py:97-109,516,556-565`; `backend/coordinator/hub.py:58`.
- Trigger: download a multi-shard GGUF model (or model + vision projector), browse/search/resolve repositories on Hugging Face, or hit a transient TCP reset mid-stream while downloading a multi-GB weight file.
- Evidence: when `self._pool` / `pool` is `None` (production default), `Provisioner._fetch` calls `pool = self._pool or _pool()` on every file and `hub._get` calls `pool = pool or provisioning._pool()` on every API call. Each call constructs a brand-new `urllib3.PoolManager` (calling `tls_context()` and reloading system CA certificates), prevents HTTP/1.1 keep-alive connection reuse across shards and Browse queries, and never calls `pool.clear()`, leaking open sockets until GC. Separately, `urllib3.Retry(read=3)` only retries before streaming begins; once `response.stream(CHUNK)` is iterating, a single transient mid-stream TCP drop or read timeout aborts `_fetch` and marks the entire download `failed` instead of resuming transparently from `have` via `Range`.
- Consequence: higher Browse and multi-shard download latency (repeated DNS + TCP + TLS handshakes), leaked sockets, and brittle multi-GB downloads on consumer/mobile networks that fail instead of resuming.
- Minimal correction recommendation: reuse a shared/cached pool (or close per-operation pools via `pool.clear()` in `finally`) so keep-alive connections and TLS contexts are reused across shards and Browse calls, and add a bounded in-`_fetch` retry loop on transient stream drops that re-issues `Range: bytes={have}-` from the already-flushed byte offset while respecting `operation.cancel` (coordinate with `R71`). Verify with a fake-transport test simulating a mid-stream `ProtocolError` after partial bytes and asserting the download completes with exact SHA-256 and single-pool reuse.

### R81 — P2 — Partial download resume trusts HTTP 206 without validating `Content-Range`, corrupting and discarding multi-GB staged files

- Exposure: standalone resumable model downloads (`backend/coordinator/provisioning.py`).
- Source: `backend/coordinator/provisioning.py:518,546-569,574-581`.
- Trigger: resume an interrupted download (`have > 0`) against a CDN, mirror or proxy that returns `206 Partial Content` with a `Content-Range` starting at an offset other than `have` (or missing `Content-Range`).
- Evidence: `_fetch` sends `Range: bytes={have}-` and checks only `response.status != 206` before opening `staged` in append mode (`open(staged, "ab")`) and updating `digest` with incoming blocks. It never parses or validates the response `Content-Range` header (`bytes {have}-...`).
- Consequence: misaligned bytes are silently appended for the remainder of a multi-GB file, wasting full bandwidth and disk I/O before `_check` fails on SHA-256 mismatch and unlinks the entire staged file (`staged.unlink(missing_ok=True)`), forcing a restart from byte 0.
- Minimal correction recommendation: on HTTP 206 when `have > 0`, parse `Content-Range` and require `bytes {have}-...` (and total length matching `item.size` when declared); if mismatched or missing, refuse the response cleanly (or restart from byte 0 if appropriate) before appending any bytes. Verify with a unit test returning HTTP 206 with `Content-Range: bytes 0-9/100` when `have == 10` and asserting it is rejected without corrupting or deleting the valid staged prefix.

### R82 — P2 — Case-sensitive exclusion checks bypass `.env`, `.git`, and credential deny lists on macOS and Windows

- Exposure: standalone Code surface file listing and file reading on case-insensitive filesystems (default macOS APFS and Windows NTFS).
- Source: `backend/coordinator/repo.py:73-93,273-279,553-575,606-620`.
- Trigger: pass a differently cased path such as `.ENV`, `.Env.local`, `.GIT/config`, `ID_RSA`, `SECRETS.YAML`, or `NODE_MODULES/pkg/index.js` to `normalise_relative` / `read_text_file`, or list a repository containing uppercase-cased excluded names on macOS or Windows.
- Evidence: `EXCLUDED_SUFFIXES` is checked case-insensitively (`PurePosixPath(name).suffix.lower() in EXCLUDED_SUFFIXES`), but `EXCLUDED_DIRECTORIES` and `EXCLUDED_FILENAMES` are compared with exact case (`part in EXCLUDED_DIRECTORIES`, `name in EXCLUDED_FILENAMES`) in `normalise_relative`, `list_text_files`, and `_windows_list`.
- Consequence: on case-insensitive macOS and Windows volumes, any case variant of `.env`, `.git`, `.netrc`, `id_rsa`, `secrets.yaml`, or `node_modules` bypasses the exclusion deny list and resolves to the underlying secret or VCS file on disk.
- Minimal correction recommendation: normalize `EXCLUDED_DIRECTORIES` and `EXCLUDED_FILENAMES` to lowercase/casefolded sets and compare `part.casefold()` and `name.casefold()` across `normalise_relative`, `list_text_files`, and `_windows_list`. Verify with unit tests confirming `.ENV`, `.Git/config`, `ID_RSA`, and `Secrets.YAML` are all refused with `excluded`.

### R83 — P2 — Windows update helper leaks process handles on timeout, leaves dirty registry values on rollback, and leaks `CARRIED` env vars on relaunch

- Exposure: standalone Windows per-user update helper (`desktop/update_windows.py`).
- Source: `desktop/update_windows.py:194-211,235-248,279-287`.
- Trigger: (1) installer times out or `GetExitCodeProcess` fails in `wait_for`; (2) rollback calls `registry_restore` after a failed installer created a subkey under `UNINSTALL_KEY`; (3) update helper relaunches the app via `open_program` while `CARRIED` environment variables are present.
- Evidence: (1) `wait_for` only calls `k.CloseHandle(process["handle"])` after `GetExitCodeProcess` succeeds, leaking the kernel process handle on timeout (`left == 0`), `WAIT_FAILED`, or exception; (2) `registry_restore` calls `winreg.DeleteKey` inside `except OSError: pass` (which fails if any subkey exists) and then opens the dirty key via `CreateKey`, leaving leftover values from the failed installer intact; (3) `open_program` builds `env = dict(os.environ); env.update(environment)` without stripping `update_apply.CARRIED` variables (`REFINIX_QUALIFY_*`, `REFINIX_DATA_ROOT`, `REFINIX_TEST_INSTALL_ROOT`), unlike the Linux/macOS paths in `desktop/update_apply.py:293`.
- Consequence: leaked Windows process handles during failed updates, impure registry state after rollback, and leaked test/qualification environment variables into the relaunched Windows app.
- Minimal correction recommendation: wrap `process["handle"]` cleanup in `try ... finally: k.CloseHandle(...)` in `wait_for`; recursively delete subkeys (or delete all existing values/subkeys) in `registry_restore`; and strip `CARRIED` keys before applying `environment` in `open_program`. Verify with mocked `winreg`/Win32/Popen unit tests covering all three paths.

### R84 — P2 — Bare `os.replace` and `os.access(..., W_OK)` break Windows update recovery, model promotion, and install-location checks

- Exposure: standalone Windows update recovery, model provisioning, and Windows update preflight (`backend/coordinator/recovery.py`, `backend/coordinator/provisioning.py`, `backend/coordinator/install_methods.py`).
- Source: `backend/coordinator/recovery.py:100,133,301`; `backend/coordinator/provisioning.py:127,175`; `backend/coordinator/install_methods.py:204`.
- Trigger: Windows antivirus, Windows Search indexer, or a concurrent reader briefly holds a handle during `recovery` (`_copy_durably`, `_write`, `_finish_restore`) or `provisioning` (`_durable_replace`, `add_plan`), or `WindowsSetup.location` checks writability of `%LOCALAPPDATA%\Programs`.
- Evidence: `desktop/update_apply.py:130-141` already documents that Windows throws transient `PermissionError` on `os.replace` and retries up to 20 times, but `recovery.py` and `provisioning.py` call bare `os.replace` with zero retry. Separately, `WindowsSetup.location` uses `os.access(expected.parent, os.W_OK)`, which on Windows checks only the legacy read-only attribute bit rather than NTFS ACLs (commonly returning false positives on ACL-protected folders or false negatives on folders with the Explorer read-only bit set).
- Consequence: transient Windows file-lock collisions can abort a verified multi-GB model promotion or force an update into `recovery_blocked`, and `WindowsSetup.location` can misreport whether the install directory is writable.
- Minimal correction recommendation: share a small cross-OS `replace_with_retry` helper (short backoff on `PermissionError` when `sys.platform == "win32"`) across `recovery.py`, `provisioning.py`, and `update_apply.py`; on Windows, probe directory writability with an actual temporary-file create/unlink test instead of `os.access(..., os.W_OK)`. Verify with mocked Windows `PermissionError` retry tests and a writability-probe test.

### R85 — P2 — Concurrent cold-start streams double-hash multi-GB model weights simultaneously in `FileChecks.confirm`

- Exposure: standalone managed llama.cpp engine (`backend/coordinator/local_engine.py`).
- Source: `backend/coordinator/local_engine.py:138-154,189-203,262-276`.
- Trigger: two concurrent requests (for example parallel Chat/Code/Documents streams or a self-test alongside a request) target the same `(model_id, files, settings)` lease on cold start before `FileChecks._known` is populated.
- Evidence: `_enter(lease)` permits multiple concurrent callers with the same `lease` (`other != lease` is False), and both enter `self.checks.confirm(record)` concurrently. `FileChecks.confirm` releases `self._lock` before calling `self._hash(path, cancelled)`, so both threads read and SHA-256 hash the entire 4–8 GB GGUF file from disk simultaneously (and `LocalEngine._lock` at line 173 is unused).
- Consequence: doubled disk I/O and cold-start latency on first use after launch, especially severe on laptops or slower SSDs.
- Minimal correction recommendation: deduplicate in-flight `FileChecks.confirm` hashing per `(path, fingerprint)` (for example a per-path condition/event or lock so a second caller waits for the first hash result while still honouring its own `cancelled` callback). Verify with a two-thread test using a counting fake hasher asserting the weights file is hashed exactly once.

### R86 — P2 — Windows and Debian update preparation skip free-disk-space preflight before copying full installers

- Exposure: standalone Windows (`WindowsSetup.prepare`) and Ubuntu (`DebPackage.prepare`) in-app update preparation.
- Source: `backend/coordinator/install_methods.py:152-168,215-227,358-380`.
- Trigger: prepare a verified Windows `.exe` or Ubuntu `.deb` update when free disk space is lower than the installer copy (plus recovery copy on Debian) plus safety margin.
- Evidence: `MacApp.prepare` computes `needed` (expanded app + current app + database + `INSTALL_MARGIN`) and raises `MethodError("disk", ...)` before writing, whereas `WindowsSetup.prepare` calls `shutil.copyfile(verified["package"], setup)` with no disk-space check (and no `fsync`), and `DebPackage.prepare` copies both `package.deb` and `recovery.deb` (including a second copy into `recovery-packages`) with no disk-space check.
- Consequence: low-disk Windows and Ubuntu hosts fail mid-copy with raw `OSError` (`ENOSPC`) instead of a clean, actionable `MethodError("disk", ...)` refusal before writing.
- Minimal correction recommendation: check `shutil.disk_usage(...)` against required copy bytes + `INSTALL_MARGIN` before copying in both `WindowsSetup.prepare` and `DebPackage.prepare` (and flush/`fsync` the copied setup file before hashing/handoff). Verify with mocked low-free-space unit tests asserting both methods fail closed with `MethodError("disk", ...)` without writing files.

### Cumulative total (Session 26)

Cumulative total: **85 retained findings (6 P1, 79 P2)** — 6 P1, 60 Standalone Beta P2, 19 Deferred Worker/K3s P2; `R01` remains withdrawn/policy hold. Execution-batch placement relative to Session 22: fold `R82` into Group 1 (local safety/containment), `R83`, `R84`, and `R86` into Group 3 (updates, recovery & Windows/Ubuntu OS compatibility), and `R80`, `R81`, and `R85` into Group 4 (model download latency, resume integrity & cold-start loading).

## Session 27 — 2 December 2026 — Desktop shell, packaging, document ingestion/OCR & frontend audit (R87–R91)

Requested: audit `desktop/shell.py`, `desktop/build.py`, `backend/coordinator/{docflow,documents,pdfrender,ocr}.py`, and `frontend/app/app.js` on `aditya` (`747dbbc`) without running Git commands. Review only; no application source edits, test runs or Git writes performed.

### R87 — P2 — Windows release signing corrupts quoted `signtool` arguments and `bundle_build` scans hardcoded `desktop/out`

- Exposure: Windows release packaging (`desktop/build.py`).
- Source: `desktop/build.py:534-540,678`.
- Trigger: run `desktop/build.py --channel beta --signing release` on Windows with any quoted argument in `REFINIX_WINDOWS_SIGN_COMMAND` (such as a publisher name `/n "Refinix Inc."` or `"{file}"`), or run `desktop/build.py` with a custom `--out` directory.
- Evidence: `sign_windows_files` parses `REFINIX_WINDOWS_SIGN_COMMAND` using `shlex.split(template, posix=False)`. In Python, `posix=False` preserves surrounding double quotes inside each token, so `subprocess.run(argv)` re-escapes those literal quotes via `list2cmdline` (passing `\"Refinix Inc.\"` and `\"C:\\...\\Refinix.exe\"` to `signtool`). Separately, `main()` calls `bundle_build(..., REPO / "desktop" / "out")` instead of using `args.out`, ignoring prior build records in custom output folders while allowing unrelated local records in `desktop/out` to reject valid build numbers.
- Consequence: Windows Authenticode signing fails on standard quoted `signtool` commands, and `--out` builds can either collide with stale local dev outputs or miss prior build numbers in the chosen output tree.
- Minimal correction recommendation: strip matching outer quotes from non-POSIX `shlex.split` tokens (without mangling Windows backslashes) before substituting `{file}`, and pass `args.out.parent` / `args.out` to `bundle_build`. Verify with a unit test passing a quoted `signtool` command containing spaces and checking the exact argv passed to `run`, plus a `--out` build-number test.

### R88 — P2 — `documents.capability_summary()` omits supported `.xlsx` and image formats

- Exposure: standalone Documents capability reporting (`backend/coordinator/documents.py`).
- Source: `backend/coordinator/documents.py:125-155,194-224`.
- Trigger: call `documents.capability_summary(...)` (used by status/capability surfaces) when `.xlsx` is always supported and/or a vision model is installed for `.png`/`.jpg`/`.jpeg`.
- Evidence: `supported_suffixes()` returns `[*TEXT_SUFFIXES, WORD_SUFFIX, SHEET_SUFFIX]` plus `PDF_SUFFIX` and `IMAGE_SUFFIXES` when available, whereas `capability_summary()["supported"]` hardcodes `[*TEXT_SUFFIXES, WORD_SUFFIX] + ([PDF_SUFFIX] if reads_pdf else [])`—omitting `xlsx` unconditionally and omitting `png`/`jpg`/`jpeg` even when `probe()["ocr"]["formats"]` is non-empty. `probe()` itself also omits a `spreadsheet` / `xlsx` entry despite `_extract_xlsx` being unconditionally available.
- Consequence: surfaces and status diagnostics reading `capability_summary()` falsely omit supported spreadsheet and direct-image formats.
- Minimal correction recommendation: derive `capability_summary()["supported"]` directly from `supported_suffixes(...)` (stripping leading dots) and add a `spreadsheet` capability row in `probe()`. Verify with a unit test asserting `capability_summary()["supported"]` equals `[s.lstrip(".") for s in supported_suffixes(...)]` both with and without an OCR profile.

### R89 — P2 — Native file staging (`stageFromNative`) attaches files into the wrong chat after a conversation switch

- Exposure: standalone desktop app file attachment picker (`frontend/app/app.js`, `desktop/shell.py`).
- Source: `frontend/app/app.js:1347-1387`; `desktop/shell.py:423-448`.
- Trigger: open the native file picker in Chat A, pick files, and switch to Chat B (or click New Chat) while `choose_files()` / `take_files()` is reading and posting attachments to `/v1/attachments`.
- Evidence: browser `stageFiles()` captures `const slot = currentSlot();` before uploading and guards `if (currentSlot() === slot) staged.push(body.attachment);`. By contrast, `stageFromNative()` never captures `slot` and unconditionally executes `for (const record of result.accepted || []) staged.push(record); renderStaged();`, pushing Chat A's attachment records into Chat B's composer state.
- Consequence: files uploaded to Chat A appear staged in Chat B's composer (and do not match Chat B's backend draft slot), misleading the user about which files belong to which chat.
- Minimal correction recommendation: capture `const slot = currentSlot();` in `stageFromNative()` and check `record.chat_id === currentSlot()` (or `currentSlot() === slot`) before pushing into `staged`, reloading `loadStaged()` if the active slot changed mid-upload. Verify with a frontend unit test switching `chatId` before `choose_files()` resolves and asserting Chat B's `staged` list remains untouched.

### R90 — P2 — `_stop_on_sigterm` leaks both pipe file descriptors on every Windows desktop launch

- Exposure: standalone Windows desktop shell startup (`desktop/shell.py`).
- Source: `desktop/shell.py:666-676`.
- Trigger: launch the desktop window on Windows (`desktop/shell.py:run` -> `_stop_on_sigterm`).
- Evidence: `_stop_on_sigterm` unconditionally calls `read_end, write_end = _os.pipe()` and then `_signal.set_wakeup_fd(write_end)`. On Windows, Python's `signal.set_wakeup_fd` rejects pipe file descriptors with `ValueError: the fd must be a socket`, which is caught by `except (ValueError, OSError, AttributeError): return` without closing `read_end` or `write_end`.
- Consequence: every Windows desktop launch leaks two OS file descriptors for the lifetime of the process.
- Minimal correction recommendation: skip `_stop_on_sigterm` immediately when `sys.platform == "win32"` (Windows uses `TerminateProcess`/WM_CLOSE rather than POSIX `SIGTERM`), and close both `read_end` and `write_end` in the `except` path on any setup failure. Verify with a unit test mocking `set_wakeup_fd` to raise `ValueError` and asserting both pipe descriptors are closed.

### R91 — P2 — SSE `onerror` suppresses disconnect indication while a job is running and update-prepare polling aborts on a single fetch blip

- Exposure: standalone frontend SSE status indicator and update-preparation polling (`frontend/app/app.js`).
- Source: `frontend/app/app.js:4522-4536,4552-4563,5720-5731`.
- Trigger: (1) coordinator disconnects or restarts while `jobState === 'running'`; (2) a single transient loopback `loadStatus()` fetch error occurs during the 5–10 minute `prepareUpdate()` or `installAndRestart()` polling loop.
- Evidence: (1) in `connect()`, `es.onerror` checks `if (chip && !['running'].includes(jobState)) chip.classList.add('chip-unknown');`, explicitly suppressing the disconnected/unknown state whenever a job is actively running; (2) in `prepareUpdate()` (lines 4524–4529) and `installAndRestart()` (lines 4553–4558), `await loadStatus()` inside the `for` loop has no per-iteration `try/catch`, so one transient network error jumps straight to the outer `catch` and displays `"The update was not prepared"` while the backend preparation thread is still running.
- Consequence: a lost coordinator during an active generation leaves the UI showing a healthy running state indefinitely, and a single transient status poll failure prematurely aborts update preparation UI feedback.
- Minimal correction recommendation: always reflect SSE disconnection on `job-chip` (and clear `chip-unknown` on `es.onopen` / next event) regardless of `jobState`, and tolerate bounded consecutive transient `loadStatus()` failures inside `prepareUpdate()` / `installAndRestart()` before aborting the poll. Verify with frontend unit tests covering `es.onerror` during `jobState === 'running'` and a single transient `loadStatus()` rejection during `prepareUpdate()`.

### Cumulative total (Session 27)

Cumulative total: **90 retained findings (6 P1, 84 P2)** — 6 P1, 65 Standalone Beta P2, 19 Deferred Worker/K3s P2; `R01` remains withdrawn/policy hold. Execution-batch placement relative to Session 22: fold `R88`, `R89`, and `R91` into Group 2 (Chat/Documents/frontend correctness), `R87` and `R90` into Group 3 (packaging, updates & desktop shell OS compatibility).
