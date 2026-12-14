# Refinix — Agent Rules

Repository-wide rules for every AI agent working on Refinix.

## Precedence & Evidence

- **Authority order:** Current user request > `AGENTS.md` > [`docs/PROJECT.md`](docs/PROJECT.md) > [`docs/security.md`](docs/security.md), [`docs/model-catalog.md`](docs/model-catalog.md), [`docs/releases.md`](docs/releases.md) > [`tasks.md`](tasks.md) > [`CONTRIBUTING.md`](CONTRIBUTING.md) > current source/tests > `docs/archive/` & `agent-memory/`.
- **Honest verification:** Keep states distinct (`planned -> source-present -> tested -> device-observed -> release-accepted`). Never claim a test or check passed unless you ran it under current permission and saw it pass.
- **Model-agnostic:** The user assigns tasks across models dynamically. Never hardcode model roles, vendor plugins, or agent-specific workflows into repo docs.

## Protected Documentation

Get explicit user approval (with a brief preview of the change) before editing core contracts:

- `AGENTS.md`, `CONTRIBUTING.md`, `docs/PROJECT.md`, `docs/security.md`, `docs/model-catalog.md`, `docs/releases.md`

Living reference and status docs (`README.md`, `tasks.md`, `docs/README.md`, `docs/CODEBASE_MAP.md`, `docs/evaluation.md`, `docs/devicespecifications.md`, `docs/worker-operations.md`) may be updated when directly relevant to an approved task.

- **Evolving plans & small doc updates:** Project plans and scope evolve over time. Treat roadmaps as snapshots, not permanent locks — when work outgrows a core contract, propose a small, targeted update so docs stay synced with reality.

`docs/archive/` and `agent-memory/` are frozen read-only history — do not edit or append to them unless explicitly requested. Capture user intent, plan/trade-offs, executed changes, and verified vs. unverified evidence in structured commit bodies (`Intent`, `Why`, `Verified / Unverified`) and PR descriptions ([`.github/pull_request_template.md`](.github/pull_request_template.md)).

## Git

- **Allowed freely (read-only & remote inspection):** `git status`, `git diff`, `git log`, `git show`, `git fetch`, `git check-ignore`, `git branch --list`, `git branch --show-current`, `git rev-parse`, `git ls-files`, and read-only `gh` queries (`pr list/view/checks`, `issue list/view`).
- **Ask before shared or destructive actions:** Require explicit approval before `git push`, `git pull`, `merge`, `rebase`, `reset`, `restore`, `clean`, `stash`, branch create/switch/delete, `tag`, or GitHub writes (creating/merging/editing PRs, releases, or settings).
- **Local commits on the current branch:** Stage exact file paths (never `git add -A` or `git add .`) and commit only after the changes are approved — never commit unapproved edits.
- **Stay on the current working branch:** Never create new branches or agent branches (e.g., `codex/*`, `claude/*`) unless explicitly requested.
- **No AI watermarks:** Never add `Co-Authored-By` trailers or AI attribution footers (Claude, Codex, Gemini, etc.) to commits or PRs.
- **Branch & tree hygiene:** Flow is `member branch -> dev -> main` (never push directly to `dev` or `main`). Preserve unrelated dirty-tree changes.

## Permission-Gated Actions

- **Allowed freely:** Local offline unit/regression tests and linters to verify work.
- **Require explicit user approval:** Installers, migrations, deployments, model downloads, live model calls, remote-device checks, or host/network changes.

## Non-Negotiable Refinix Invariants

- **Offline-first:** Normal work requires no public Internet or cloud inference. No silent telemetry, analytics, crash uploads, update checks, or background downloads.
- **Network & workspace boundaries:** Local model runtimes bind to loopback; LAN peers use only the minimum authenticated encrypted surface. Each coordinator owns its canonical chats, approvals, jobs, artifacts, and final writes — pairing never merges workspaces.
- **Sandboxed execution:** Workers run in bounded temporary workspaces with no arbitrary host access. Untrusted/generated code runs networkless with bounded CPU, memory, process, time, filesystem, and output limits.
- **Approval & authority:** Models and tools cannot expand their own authority; consequential actions follow explicit approval policy.
- **Whole-job distribution:** Preserve existing worker/mesh code and trust boundaries. Distribution moves complete jobs or bounded validated steps — no VRAM pooling, no weight sharding across laptops, no merged context windows. K3s/Redis are optional managed infrastructure, not desktop peer prerequisites.
- **Runtimes & provenance:** Support both existing local Ollama models and managed `llama.cpp` without duplicate weights. Use real format/capability/resource checks (team measurements are evidence, not a blanket refusal gate). Verify source, license, version, and offline behavior before adding dependencies.
- **Release & secrets hygiene:** A commit on `main` is not a user update (packages must pass release gates). Never commit model weights, installers, signing keys, credentials, private docs, chat DBs, or secret `.env` files.
