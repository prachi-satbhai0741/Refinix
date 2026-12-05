# Refinix documentation

This directory contains the product contract, focused authorities, evidence/reference material and
historical records for Refinix.

The documentation structure is deliberately designed so an agent does **not** need to read a large
stack of overlapping design documents before every implementation task.

## Start here

Normal agent/developer context order:

1. [`../AGENTS.md`](../AGENTS.md) — repository-wide agent rules, permissions, Git boundaries, and Refinix invariants.
2. [`CODEBASE_MAP.md`](CODEBASE_MAP.md) — on-demand technical map of modules, routes, SQLite tables, tests, and known traps.
3. [`PROJECT.md`](PROJECT.md) — current product, architecture and workflow contract.
4. [`../tasks.md`](../tasks.md) — active implementation phase and sequencing.
5. Read **one focused authority only when relevant**: [`security.md`](security.md), [`model-catalog.md`](model-catalog.md), or [`releases.md`](releases.md).

Plans and project scope evolve over time — treat roadmaps as snapshots, and ask the user for permission before applying small targeted doc updates when work shifts.

Do not preload the entire documentation tree, archives or ledgers unless the current task genuinely
needs them.

## Authority map

| Document | Role |
|---|---|
| [`../AGENTS.md`](../AGENTS.md) | Repository-wide agent rules, protected docs, Git boundaries, and Refinix invariants |
| [`CODEBASE_MAP.md`](CODEBASE_MAP.md) | On-demand source map of modules, API routes, SQLite schema, CI/test commands, and traps |
| [`PROJECT.md`](PROJECT.md) | **Current canonical product/architecture/workflow contract** |
| [`security.md`](security.md) | Focused authority for security, privacy, trust, sandbox, supply chain and sovereignty evidence |
| [`model-catalog.md`](model-catalog.md) | Focused authority for model manifests, provisioning, selection and qualification |
| [`releases.md`](releases.md) | Focused authority for installers/packages, GitHub publication, application updates and recovery |
| [`../tasks.md`](../tasks.md) | Active implementation phase and acceptance outcomes |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Human branch/review contribution flow |

If a focused authority contradicts `PROJECT.md` at the product level, report the conflict rather
than silently changing product behaviour. `AGENTS.md` defines the full conflict order.

## Current execution status

The active implementation phase is **Phase 5 — Refinix Beta 0.1 publication and device acceptance**.

Source work for Phases 1, 2, local Phase 4, and Phase 5 is implemented and Segment 1 native
qualification passed on hosted Windows, Ubuntu, and macOS runners; physical-device walkthroughs
remain open on all three platforms (see [`../tasks.md`](../tasks.md) and [`evaluation.md`](evaluation.md)).

Existing distributed mesh/worker source and contracts (`backend/worker/`, `deploy/k3s/`) are
preserved for reuse as peer-compute and future features evolve. Phase identifiers remain unchanged
so historical references still resolve.

See [`../tasks.md`](../tasks.md) for active outcomes and [`PROJECT.md`](PROJECT.md#13-runtime-and-resource-policy) for the runtime contract.

## Protected documentation

Core contracts (`AGENTS.md`, `CONTRIBUTING.md`, `PROJECT.md`, `security.md`, `model-catalog.md`,
and `releases.md`) require explicit user approval before editing, as defined in
[`../AGENTS.md`](../AGENTS.md). Living reference and status docs (`README.md`, `CODEBASE_MAP.md`,
`tasks.md`, `evaluation.md`, `devicespecifications.md`, `worker-operations.md`) may be updated
when directly relevant to an approved task.

If an agent believes a core requirement should change, briefly explain what changed, why, and which
file(s) would be updated before editing.

`agent-memory/` is frozen read-only history — do not append to it. Capture change context in
commit bodies and PR descriptions ([`../.github/pull_request_template.md`](../.github/pull_request_template.md)).

## Evidence and reference material

These files are valuable, but they are **not current product authorities**.

### [`evaluation.md`](evaluation.md)

Source/runtime/evaluation evidence, acceptance observations, historical measurements and prototype
records. Read it for a specific evidence question rather than as normal startup context.

Implementation/source presence and historical test counts do not automatically establish current
runtime or release acceptance.

If an uploaded/cached historical copy contains merge-conflict markers or contradictory branches,
do not pick one silently and promote it into current requirements. Recover the accepted state from
the authoritative contract/current repository evidence or ask the user when necessary.

### [`devicespecifications.md`](devicespecifications.md)

Historical/current-reported device inventory and measurements. Device measurements are useful for
qualification planning but are not permanent product roles and may become stale. Fresh release
claims require current device/profile evidence.

### [`worker-operations.md`](worker-operations.md)

Operational runbook for the retained managed Linux/Kubernetes backend. It is not a second task board
and is not a desktop-user setup guide.

### `archive/`

Historical reproduction procedures, handoffs and retired task material. Open only for a specific
historical measurement/reproduction question.

## Legacy compatibility/reference snapshots

The following retired or superseded files are preserved under `docs/archive/` for historical
reference and older links:

- [`archive/prd.md`](archive/prd.md)
- [`archive/architecture.md`](archive/architecture.md)
- [`archive/workflows.md`](archive/workflows.md)
- [`archive/TechStack.md`](archive/TechStack.md)
- [`archive/beta-execution-handoff.md`](archive/beta-execution-handoff.md)
- [`archive/beta-user-direction-2026-10-05.md`](archive/beta-user-direction-2026-10-05.md)

They are **not part of the normal active authority chain anymore**.

Their current production requirements have been consolidated into [`PROJECT.md`](PROJECT.md). Do not
keep editing all four simply to mirror every product decision; that duplicated synchronization work
is exactly what the consolidation removes.

When one of these snapshots disagrees with `PROJECT.md`, current product truth comes from
`PROJECT.md` unless the user explicitly approves a new change.

## Presentation and research material

Presentation/research documents such as the workflow diagram may explain the idea and the demo
story. They are non-normative.

Presentation copy may describe the broader product vision, but claims about current functionality
must preserve the distinction between:

- Working now;
- Beta/experimental;
- Planned.

Presentation work cannot silently change product requirements.

## Agent memory (frozen archive)

`../agent-memory/userprompts.md` and `../agent-memory/agentchangelog.md` are **frozen read-only historical
ledgers**. Do not append new entries to them and do not read them end-to-end during startup — search
them only when recovering past context. Ongoing handoffs belong in structured commit bodies and PR
descriptions ([`../.github/pull_request_template.md`](../.github/pull_request_template.md)).

## Documentation rules

- Record current product requirements once in `PROJECT.md` and link to them instead of copying them
  into several active design documents.
- Keep specialist implementation/security/model/release detail in its focused authority.
- Keep evidence in evidence/reference material rather than rewriting it as product truth.
- Label planned, source-present, tested, device-observed and release-accepted states honestly.
- Do not create new planning/handoff documents for routine agent sessions.
- Do not create empty placeholder documents.
- Preserve historical records instead of rewriting them to make the past look current.
- Core documentation changes require the user permission described in `AGENTS.md`.

## Repository-level documents

- [`../README.md`](../README.md) — public/project entry point.
- [`../AGENTS.md`](../AGENTS.md) — repository-wide agent rules.
- [`../tasks.md`](../tasks.md) — active five-phase implementation plan.
- [`../CONTRIBUTING.md`](../CONTRIBUTING.md) — branch/review process.
- [`../LICENSE`](../LICENSE) — repository licence.
- `../agent-memory/` — historical searchable request/change records.

Tool-specific local instruction files remain separate/local as configured by the repository; shared
project rules belong in `AGENTS.md`.
