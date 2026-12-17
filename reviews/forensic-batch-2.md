# Batch 2 · Request and document fidelity

## PR 99 review · 17 December 2026

Combined clean LF verification covered 2,371 Python and 259 Node tests. After isolated retries, 2,555 passed, 75 skipped and zero failures or errors remained.

The [verification ledger](forensic-verification.md#pr-99-review) records the combined follow-up on `c53f4ac`. Paths below are relative to `backend/coordinator/` unless specified.

- `docflow.py:221,1009,1788` charges the wrapper, each page label and one cut marker in a single pass. Blank pages do not count as fragments. A skipped item without a filename gets a fallback. Only a valid exchange lost to budget triggers the history warning. See `test_approval_note.py:184,192,202`.
- `xlsx.py:347` reports a sheet-limit omission only when positive. `test_execution4a.py:672` checks both sides of the boundary.
- `pdfrender.py:296,320,570`, `ocr.py:548` and repository path `scripts/engine_parity.py:462` document and enforce generator ownership. The parity reader closes after one page and OCR closes even if transcription aborts. Full exhaustion runs the generator's finally block. Tests are in `test_pdfrender.py:144,595` and `test_ocr.py:573`.
- Installed pypdfium2 5.12.1 flags PDFium as unsafe for simultaneous calls. The process-wide lock protects document open, count, native rendering, text access and close. Pages and bitmaps close before yield. Only detached encoded bytes go to OCR. A separate two-thread check against PDFium 152.0.7947.0 paused both documents after page one and returned ordered pages [1, 2] and [1, 2, 3]. This verifies interleaving on this build. Native crash resistance under sustained load remains unqualified.

## Original batch record

17 December 2026 · Windows · yug · uncommitted changes over f25cf50a4051331cf616731b3a836501fe6f19e7

**2,542 passed, 75 skipped, zero outstanding failures or errors after retries.** This covers section 2 of the [remediation plan](forensic-plan.md). Native acceptance and release qualification remain open.

## Request identity and the interface

| Findings | Change and regression evidence |
|---|---|
| R31–33, R89 | Build the next transcript before changing chats. Check the slot and generation on file-list success and failure. The picker captures the draft before opening and checks the caller's slot. Admission compares ordered upload IDs and revision under the binding lock. The receipt identifies the accepted chat, message, job, slot, uploads and reused files. Regressions cover a failed switch, late file-list rejection, stale selection without a turn, receipt mismatch, new-chat promotion and a simulated native picker. |
| R15, NC07 | Load scoped jobs, sent files, extraction notes and artifacts in batches. Only the same job's extraction counts. Re-extraction cannot establish earlier coverage. SQL trace counts were equal at 50 and 500 job-backed turns. Tests cover reuse, revoked and cross-chat sources, unknown extraction and per-file warnings. |
| R64 | Browser and native intake account for selections above ten without reading the excess files. Both eleven-file cases report the excess selection. |
| R49 | Preview uses cached inventory, the local profile and the runner's context selection and window expansion logic. Display fit as unknown for unavailable profiles, skills or augmented inputs. Tests exercised 4,096 and 16,384 token windows with a simulated profile. Final routing and fallback can still change the budget. |
| R42, R59, R72, R79 | Keyboard folder toggles restore focus by project and path. Search and list refresh share a generation. Unicode case folding maps expanding folds back to original snippets and treats wildcards literally. Fence closing requires a matching marker, sufficient length and valid tail. Tests cover keyboard and pointer behavior, stale search failure, active filters, multilingual matches and nested shorter fences. |
| R91, NC08 | Connection loss displays unknown until reconciliation. Transient preparation errors retry the read only. Settings publishes after dependent reads and ignores older generations. Tests include a dropped running stream, a failed poll and an older jobs response resolving last. |

The revision identifies a slot and its ordered immutable upload IDs. Legacy HTTP sends without IDs can proceed only if the server also sees an empty slot. A lost response leaves acceptance uncertain. Check stored messages before retrying. Roll back the UI, shell and endpoint changes together.

## Documents and extraction

| Findings | Change and regression evidence |
|---|---|
| R03–04, NC04, R88 | Shared formula followers preserve formula identity with or without a cached value. Workbook coverage counts declarations, skipped sheets and omissions. Oversized cell text fails with the address. Tests cover sheet 65, inline and shared strings and formulas at 4,095–4,097 characters, and matching workbook and image support with OCR on and off. |
| R05, R56 | Bound FTS candidates per distinct selected source before round-robin merging. A second matching source survives a dominant first source. A process-wide lock covers native PDFium entry and close, releasing before yielding to OCR. Instrumented count and text access could not overlap. Production latency and native crash behavior remain unmeasured. |
| R18–19, NC02 | Keep the first attachment as the report even when extraction fails. Record supplied pages, fragment lengths and digests, omitted pages, skipped files and history omission in existing validation JSON for new documents. General attribution uses the final fit. An unreadable first attachment produced no note. A withheld page warning appeared in chat and DOCX. The approved export handler returned the stored DOCX bytes exactly. An excluded second source appeared in the limitation and received no positive attribution. |
| R20, R23 | Format results using PDF pages or DOCX paragraphs. A formatter exception removed both record and bytes. A pages-only validation fixture passed. A DOCX round-trip preserved indented code. Conversion tests cover blank lines, literal comments, headings and long prose. Native PDF writing still requires macOS. |
| R21, R70 | General prompts keep recent complete exchanges in chronological order and disclose omission. History fixtures now pair questions and answers. A separate regression excludes orphan replies. A narrow compliance abstention passes while mixed claims remain subject to refusal and citation checks. |

Prompt inclusion cannot establish factual support or comprehension. Existing artifacts and extraction history were not rewritten. Missing historical scope remains unknown. No migration, retention change or dependency addition.

## Clean LF verification

A disposable, detached file-only clone used Git LF settings. The harness checked a clean baseline and all 413 tracked files against their Git blobs before overlaying changes. Corrections were synchronized during testing. The final comparison checked all 371 index-LF files, both indexes and the 22 changed source and test files against the LF-normalized workspace. The binary diff for backend, desktop and frontend matched before the final targeted tests and after testing. Its SHA-256 was `2286439e8cc9df682987c8d73e83a18491a52d17861e5ab875fd9fd5600999e6`. Audit edits are outside this digest.

The [Batch 0 commands and boundaries](forensic-batch-0.md#commands-and-diagnostic-boundaries), [worker adapter](forensic-worker-followup.md#posix-shell-test-adaptation) and [site and launcher adapters](forensic-transcript.md) define the offline selection. Python 3.13.2 and Node 22.17.1. Each method counts once, with reruns replacing earlier outcomes.

| Scope | Ran | Passed | Skipped |
|---|---:|---:|---:|
| Coordinator, 33 modules | 1,549 | 1,510 | 39 |
| Desktop, updates, archive, release and credentials | 309 | 295 | 14 |
| Workers, contracts and deployment simulations | 378 | 358 | 20 |
| Six script modules | 75 | 73 | 2 |
| C07 checkout | 33 | 33 | 0 |
| Site, launcher and APT simulations | 14 | 14 | 0 |
| Node | 259 | 259 | 0 |
| **Total** | **2,617** | **2,542** | **75** |

### Reconciliation and remaining risks

- The first runs exposed a prompt fragment lost to marker overhead, long prose split inside words, a changed save label and fixtures assuming orphan messages or incomplete receipts. Corrected these and reran the affected suites. The final extraction-label changes received a separate 172-method Python run with three skips, a repeat of the first coordinator range and the complete Node suite.
- Four Windows hard-link and junction cases hit access denial inside the sandbox. All four passed in the isolated Windows rerun. The 34-method byte run passed the 33 C07 cases plus the checkout method skipped in the desktop group.
- The silent-run cancellation check exceeded four seconds under load, including 4.92 seconds in the last grouped run. Both subcases passed together in isolation under the original limit. Timing variability remains unresolved.
- The 32 Git Bash simulations initially had eleven 30-second cluster guard timeouts and one wrapper exit-code mismatch (137 instead of 124). A two-method retry still failed. All twelve then passed separately from the heavy suites in 194.011 seconds with unchanged limits and fake commands. The 217 worker methods used the normal Windows temporary directory and skipped 18. Contract export, desktop inventory, three workflow permission checks and diff whitespace checks passed.
- The [108 previously excluded methods](forensic-continuation.md#reconciliation-to-source) remain outside the totals. Two create commits. The other 106 need unavailable TUF tooling or Debian facilities. Neither tuf nor securesystemslib was installed. No installs, migrations, live model calls, remote-device checks, deployment or host changes were performed.
- Still open are native keyboard, zoom and picker behavior on WebView2, WKWebView and WebKitGTK, macOS PDF generation and approved PDF export, and device-level runtime and performance qualification. Local simulations do not establish release acceptance.
