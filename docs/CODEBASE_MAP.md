# Refinix Codebase Map

On-demand technical map of the live codebase (branch `aditya`, Phase 5 Beta 0.1).
Read this to locate modules, routes, tables, tests, and known traps without scanning the whole repo.
Project scope and plans evolve over time — if code changes outgrow this map, ask the user before making small targeted updates.

## 1. Runtime Architecture at a Glance

- **Desktop shell:** `desktop/shell.py` (`pywebview` window) boots `desktop/lifecycle.py` and the local coordinator on `127.0.0.1:8770`.
- **Coordinator:** `backend/coordinator/server.py` (Python stdlib `ThreadingHTTPServer`, 66 `/v1/*` routes) backed by SQLite + FTS5 (`backend/coordinator/db.py`, 26 tables).
- **Frontend:** Vanilla HTML/CSS/JS served from `frontend/app/` (`app.js`, `index.html`, `code.html`, `control.html`). No build bundler required.
- **Model runtimes:** Dual local path — existing Ollama reuse (`runtime.py`) and Refinix-managed `llama.cpp` (`runtime_llamacpp.py`, `local_engine.py`, `engine.py`, `desktop/engine/fetch.py`).
- **Mesh / worker code:** `backend/worker/` and `deploy/k3s/` are currently gated off unless `REFINIX_ENABLE_MESH=1`.

## 2. Module Map (Hotspots & Key Entry Points)

### `backend/coordinator/` (Core Backend)
| Module | Lines | Responsibility |
| :--- | ---: | :--- |
| `server.py` | 4,842 | HTTP router (`127.0.0.1:8770`), request handlers, SSE `/v1/events` |
| `db.py` | 3,137 | SQLite schema, migrations, WAL/FTS5 queries (26 tables) |
| `code_service.py` | 2,064 | Code mode conversations, proposals, diffs, guarded apply/backups |
| `docflow.py` | 1,827 | Document ingestion, chunking, synthesis, and export flow |
| `updates.py` | 1,555 | Beta TUF update state machine, verification (`tuf_offline.py`), quiesce |
| `models.py` | 1,121 | Model catalog, hardware fit, selection, and capability admission |
| `runtime.py` / `runtime_llamacpp.py` | 953 / 253 | Ollama adapter & managed `llama.cpp` HTTP adapter |
| `repo.py` / `winfs.py` | 864 / 524 | Workspace repo access, Windows handle/path safety |
| `documents.py` / `pdfrender.py` / `ocr.py` | 800 / 660 / 593 | Document storage, `pypdfium2` rendering, OCR pipeline |
| `engine.py` / `local_engine.py` / `provisioning.py` | 733 / 428 / 617 | Engine lifecycle, local process ownership, model download/install |
| `dispatch.py` / `pairing.py` / `credentials.py` | 620 / 189 / 505 | Job dispatch, peer pairing state, credential/secret handling |
| `sandbox_local.py` / `sandbox_launcher.py` | 507 / 325 | Local bounded sandbox execution (CPU/RAM/time/networkless) |
| `paths.py` / `capacity.py` / `router.py` | 486 / 435 / 409 | Data-root layout (`config.toml`, runtime `AGENTS.md`, `memory.md`), hardware capacity, task routing |
| `docgen.py` / `pdfgen.py` / `xlsx.py` | 347 / 355 / 397 | Document, PDF, and spreadsheet generation |

### `backend/contracts/` (Shared Schemas)
- `v1.py` (717 lines): Pydantic v2 API/wire contracts.
- `profiles.py` (526 lines) & `qualification.py` (160 lines): Hardware/model profile and qualification schemas.

### `backend/worker/` & `deploy/k3s/` (Mesh & K3s)
- `backend/worker/app.py` (943 lines), `dispatch.py` (534), `executor.py` (482), `packages.py` (444), `redis_client.py` (344), `validate.py` (331), `pairing.py` (275).
- `deploy/k3s/`: K3s manifests (`00-namespace.yaml` → `50-validation.yaml`) + `test_manifests.py`.

### `desktop/` (Shell, Packaging & Updater)
- `desktop/build.py` (1,531 lines), `deb_root.py` (1,062), `packaging_plan.py` (441), `setup_py2app.py` (190): macOS/Windows/Linux packaging.
- `desktop/update_apply.py` (1,279 lines) & `update_windows.py` (327): Atomic update apply and rollback.
- `desktop/shell.py` (1,040 lines) & `lifecycle.py` (802): Native window wrapper, coordinator boot/shutdown, single-instance focus.
- `desktop/updates/beta-root.json`: Committed production Beta TUF root.

### `frontend/app/` (Live UI)
- `app.js` (6,556 lines), `markdown.js` (333), `index.html`, `code.html`, `control.html`, `app.css`, `refinix.css`, `overrides.css`.
- `frontend/design/`: Static design prototypes/mockups (not served as the live app).

### `scripts/` (Release & Qualification Tooling)
- `update_repository.py` (1,335 lines), `release_assemble.py` (489), `verify_public.py` (144).
- Qualification runners: `qualify_execution.py`, `qualify_deb.py`, `qualify_update_journey.py`, `qualify_macos.py`, `qualify_windows.py`, `qualify_package_launch.py`, `qualify_sandbox.py`.

## 3. Coordinator HTTP API Groups (`backend/coordinator/server.py`)

66 `/v1/*` routes grouped by domain:
- **Chat & Messages:** `/v1/chats`, `/v1/chat/{delete,pin,rename}`, `/v1/messages`, `/v1/draft`, `/v1/search`, `/v1/context`, `/v1/export`
- **Jobs & Events:** `/v1/job`, `/v1/jobs`, `/v1/jobs/active`, `/v1/cancel`, `/v1/events` (SSE), `/v1/status`, `/v1/capabilities`, `/v1/setup`, `/v1/proof`
- **Models & Runtime:** `/v1/model/{download,enabled,impact,plan,provisioning/cancel,reasoning,...}` (9 routes), `/v1/hub/{repository,resolve,search}`, `/v1/runtime/ollama/start`
- **Code Mode:** `/v1/code/*` (15 routes: `conversations`, `conversation`, `conversation/context`, `decision`, `apply`, `cancel`, etc.)
- **Attachments & Artifacts:** `/v1/attachments`, `/v1/attachment/delete`, `/v1/artifacts`, `/v1/artifact/{export,approve-export}`
- **Updates:** `/v1/updates` + `/{check,check-folder,acknowledge,cancel,cancel-install,...}` (8 routes)
- **Pairing & Worker (mesh):** `/v1/pair`, `/v1/pair/revoke`, `/v1/pairing/confirm`, `/v1/pairing/{relationship_id}`, `/v1/worker`, `/v1/worker/selftest`
- **Desktop:** `/v1/desktop/focus`

## 4. SQLite Schema (`backend/coordinator/db.py` — 26 Tables)

`meta`, `chats`, `drafts`, `messages`, `jobs`, `attempts`, `events`, `attachments`, `model_prefs`, `model_selections`, `model_selftests`, `model_installs`, `repositories`, `proposals`, `proposal_validations`, `proposal_edits`, `approvals`, `write_backups`, `write_operations`, `write_operation_files`, `code_audit`, `document_sources`, `document_pages`, `document_pages_fts` (FTS5), `relationships`, `artifacts`.

## 5. Verification & CI Commands

Main CI (`.github/workflows/ci.yml`, Python 3.13 + Node 24) runs:

```bash
python -m unittest discover -s desktop -p 'test_dependency_pins.py' -q
python -m unittest discover -s backend/contracts -t . -p 'test_*.py' -q
python -m unittest discover -s backend/coordinator -p 'test_*.py' -q
python -m unittest discover -s backend/worker -p 'test_*.py' -q
python -m unittest discover -s deploy/k3s -p 'test_*.py' -q
python -m unittest discover -s fixtures/c07 -p 'test_*.py' -q
python -m unittest discover -s scripts -p 'test_*.py' -q
node --test frontend/app/test-*.cjs
```

**CI gap to watch:** Main CI only runs `desktop/test_dependency_pins.py` inside `desktop/`. When changing shell, packaging, or updater code, also run the remaining `desktop/test_*.py` suites (`test_lifecycle.py`, `test_update_apply.py`, `test_packaging.py`, `test_install_flow.py`, `test_build.py`, `test_deb_root.py`, `test_review_fixes.py`, `test_update_methods.py`, `test_update_windows_native.py`).

## 6. Known Traps & Open Audit Hotspots

- **Hash-pinned lock sync:** Any dependency bump in `backend/requirements.txt` or `desktop/requirements-desktop.txt` must also regenerate all matching `--require-hashes` locks (`backend/worker-image/requirements.lock`, `backend/requirements-render.lock`, `backend/requirements-runtime.lock`, and desktop OS locks) or `desktop/test_dependency_pins.py` fails.
- **Open P1 findings (see [`reviews/OPEN_FINDINGS.md`](../reviews/OPEN_FINDINGS.md) for the compact 72-item triage index, and `reviews/codebase-audit.md` for full evidence):**
  - `R07` — Ubuntu `backend/coordinator/sandbox_local.py` concurrent journal race.
  - `R48` — Windows `backend/coordinator/winfs.py` zero-access directory handle pinning gap.
  - `R12` — `scripts/verify_public.py` untrusted filename path traversal.
  - `R09`/`R10` — Deferred `backend/worker/` Redis capacity & recovered sequence reuse.
