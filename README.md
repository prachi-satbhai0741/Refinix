<div align="center">

<img src="frontend/app/assets/refinix-wordmark.png" alt="Official Refinix wordmark" width="460">

# Refinix

**Sovereign, offline-first AI workbench for confidential documents, engineering decisions, and controlled code changes.**

Run local open-weight models on your own hardware—with request-bound document reading, reviewable code diffs, explicit human approval gates, and verifiable Proof Cards—while keeping workspace state and action authority on your machine.

[Screenshots](#a-look-at-refinix) · [Download Beta 0.1](#download-refinix-beta-01) · [How it works](#how-refinix-works) · [Architecture](#architecture) · [Security boundary](#security-and-trust-boundary) · [Developer setup](#developer-setup-from-source)

</div>

## A look at Refinix

Real screenshots of Refinix running offline with Ollama's `qwen3.5:4b-q4_K_M` on a 16 GB Apple-silicon Mac, using synthetic example content (an invented pump-monitor project and inspection report). The window frame is not shown.

| Chat | Documents |
|---|---|
| ![Chat with a local model](docs/images/refinix-chat.png) | ![A document answer with source references](docs/images/refinix-documents.png) |
| **Code (diff + approval gate)** | **Settings, models & signed updates** |
| ![A reviewable Code change](docs/images/refinix-code.png) | ![Model setup and updates in Settings](docs/images/refinix-settings.png) |

## What Refinix delivers

- **Offline-first desktop app (macOS, Windows, Ubuntu):** Native `pywebview` shell, Python coordinator, and SQLite canonical state. Reuses existing local [Ollama](https://ollama.com) models or runs a bundled `llama.cpp` engine—with no silent network calls or cloud fallback.
- **Controlled workflows & Proof Cards:** Request-bound document ingestion (`.txt`, `.md`, `.csv`, `.json`, `.docx`, `.xlsx`, `.pdf`, plus local vision/OCR for scans and images), SQLite FTS5 citation lookup, repo-aware Code proposals with explicit `Approve / Deny` writes and Undo backups, and per-attempt Proof Cards.
- **Hybrid edge-to-server path:** Standalone desktop Beta 0.1 runs completely offline on one machine, while the retained authenticated worker and K3s validation profile (`backend/worker/`, `deploy/k3s/`) supports bounded offload to dedicated on-prem Linux nodes.

## Download Refinix Beta 0.1

Refinix Beta 0.1 is a standalone desktop app for Apple-silicon Macs, Windows 11 (x64) and Ubuntu 24.04 (x86_64). Download it from the **[Refinix website](https://refinix.runs-on.dev/#get)** or the **[GitHub release page](https://github.com/prachi-satbhai0741/Refinix/releases)** (every file includes its SHA-256 in `SHA256SUMS`).

| Platform | Package | Quick note |
|---|---|---|
| Mac with Apple silicon (M1 or later) | `Refinix-…-macos-arm64.dmg` | Drag Refinix to Applications (unsigned Beta — see first-open steps below) |
| Windows 11, x64 | `Refinix-…-windows-x64-setup.exe` | Per-user installer, no admin password (unsigned Beta — see SmartScreen note below) |
| Ubuntu 24.04, x86_64 | `refinix_…_amd64.deb` | Open with App Center; installs GTK/WebKitGTK dependencies |

<details>
<summary>Install verification, unsigned-app first-open steps & Beta scope</summary>

**First open (unsigned Beta warnings):**
- **macOS:** Not signed or notarised by Apple, so macOS blocks the first open. Open **System Settings → Privacy & Security**, choose **Open Anyway** for Refinix, then confirm.
- **Windows:** Not code-signed. Microsoft Defender SmartScreen may warn: choose **More info → Run anyway**. With **Smart App Control** turned on, Windows blocks unsigned programs and this setup cannot be installed; Refinix does not ask you to turn that protection off.
- **Ubuntu:** Packages carry no platform signature; App Center asks for your password and installs the GTK/WebKitGTK parts Refinix needs.

**Verify checksums before opening:** Check each file with `shasum -a 256 <file>` (macOS), `Get-FileHash <file>` (Windows), or `sha256sum <file>` (Ubuntu) and compare with `SHA256SUMS`. Each download card also lists the minimum system measured for that build.

**What this Beta is:** Built from a reviewed commit. Before publication each package was installed and started on GitHub-hosted test machines (Windows Server, Ubuntu 24.04, and macOS runners), exercising updating, undoing a failed update, and recovering an interrupted update with test builds of the same source. **Testing on people's own computers is still pending**; please report what you see. Refinix is a student-maintained, open-source project, not a product approved by Apple or Microsoft.

**First run:** Graphical setup checks the computer and recommends a local model. If you already use [Ollama](https://ollama.com), Refinix reuses installed models without copying weights; otherwise it downloads Refinix's managed model when you ask (~3.4 GB for the recommended 4B model + vision file) and runs it with the bundled `llama.cpp` engine. Measurements were made on 16 GB machines; setup recommends what fits yours and you can choose differently.

**Updates and recovery:** Refinix checks for updates only when you ask. Updates are verified against signed update metadata before installation, conversations/documents/settings are preserved, and the previous version is kept for rollback if the new build does not start. On Ubuntu each install step asks for your administrator password.

**Uninstalling:** Move Refinix to the Bin (macOS), use Settings → Apps (Windows), or App Center (Ubuntu). Saved work stays in `~/Library/Application Support/Refinix` (macOS), `%LOCALAPPDATA%\Refinix` (Windows), or `~/.local/share/refinix` (Ubuntu) until you remove it.

**Current Beta scope & experimental features:** Reading scans and pictures (OCR) is labelled Beta and requires a local vision model. Running a Code change's tests in a local sandbox is available provisionally on Ubuntu only; elsewhere Code changes are applied with the label "not sandbox tested". Working across several computers is not part of this Beta.

**Help and reports:** Open an issue at [github.com/prachi-satbhai0741/Refinix/issues](https://github.com/prachi-satbhai0741/Refinix/issues) with your OS and version, Refinix version (Settings → Updates), and the message you saw. Do not attach private documents.

</details>

## Why Refinix

An inspection report can contain equipment conditions. A procedure can describe restricted operating practices. An internal repository can expose designs or business logic. Sending this material to an external AI service changes who receives it and which infrastructure processes it—decisions an organization needs to control.

Refinix provides a workspace for using local AI on that work. Chat handles questions and document tasks; Code handles selected repository files and reviewable changes. The coordinator manages context, workflow steps, permissions, saved state, and deliverables around the model.

The useful output may be an answer with source references, an approval-note draft, a Word document, or a proposed code change. The model generates content; Refinix determines which inputs it receives and which actions the workflow can perform.

### The core idea

```mermaid
flowchart LR
    subgraph E["External-service workflow"]
        E1["Internal task and information"] --> E2["External AI service"]
        E2 --> E3["Response"]
    end
    subgraph R["Refinix local workflow"]
        R1["Task and selected sources"] --> R2["Workspace coordinator"]
        R2 --> R3["Local model or document tool"]
        R3 --> R4["Workflow checks and action policy"]
        R4 --> R5["Answer, document, or reviewed change"]
    end
```

This describes the intended data-handling choice. Whether an installation enforces an offline boundary still depends on its runtime, network controls, and observed behavior. Refinix's evidence surfaces make those distinctions explicit.

## How Refinix works

The current harness follows named workflows. A request's surface, selected skill, attachments, and workflow settings determine its execution path. It does not require a separate model to classify every request.

```mermaid
flowchart TD
    A["User task in Chat or Code"] --> B["Identify the workflow and its requirements"]
    B --> C["Build allowed context: history, selected files, or document pages"]
    C --> D{"Does this step need a model?"}
    D -->|Yes| E["Use the configured model for the workflow and check its execution profile"]
    D -->|No| F["Run local keyword search or prior-answer conversion"]
    E --> G["Bounded inference and workflow-controlled processing"]
    F --> H["Check the result for this workflow"]
    G --> H
    H --> I["Answer, document artifact, or code proposal"]
    I --> J["Apply the action policy before export or file changes"]
    J --> K["Deliver the result and retain job records"]
```

1. **Establish the task boundary.** The coordinator records the request and a job. A document request binds its selected sources; Code binds a connected repository and selected files. Instructions inside those files remain untrusted task data.
2. **Prepare useful context.** Saved conversation history is selected within a context budget. Document extraction preserves source identity and page associations; keyword retrieval finds passages from the selected documents. A bounded prompt can omit context without deleting saved history.
3. **Execute the eligible path.** Model steps use the configured workflow model, runtime settings, and capability/profile checks. Some operations, including keyword search and copying a completed answer into a document, need no new model generation. Unless the person picked a model, the coordinator chooses one automatically from the task's needs and the compatible models installed on this computer, and records the choice and its reason.
4. **Check and deliver.** Validators check the relevant structure, paths, hashes, references, or artifact format. File changes and artifact export follow their action policy. Attempts and events retain the result, failures, and available evidence.

## From an inspection report to an approval-note draft

Consider an engineer preparing a maintenance review. The inputs are a selected inspection report and supporting procedures. The request is: “Prepare an approval-note draft from these sources; keep missing facts and unresolved references visible.”

The repository implements this named document workflow as `inspection_report_to_approval_note`. It is available only with an eligible structured Documents profile and the required local reading tools.

```mermaid
sequenceDiagram
    actor Engineer
    participant Coordinator
    participant Reader as Local document reader
    participant Search as SQLite FTS5
    participant Model as Local model
    participant Artifact as Document artifact
    Engineer->>Coordinator: Select report, supporting procedures, and task
    Coordinator->>Reader: Verify source hashes and extract pages
    Reader-->>Coordinator: Text, page mapping, and reading limitations
    Coordinator->>Search: Find relevant wording in supporting sources
    Search-->>Coordinator: Passages with source and page identifiers
    Coordinator->>Model: Bounded request with selected context
    Model-->>Coordinator: Structured approval-note draft
    Coordinator->>Coordinator: Check schema, references, and unresolved items
    Coordinator->>Artifact: Write and reopen a DOCX for structural validation
    Coordinator-->>Engineer: Show draft, source references, and artifact
    Engineer->>Coordinator: Approve an export of this artifact
    Coordinator-->>Engineer: Return the approved copy
```

The draft does not approve maintenance or establish that equipment is safe. The engineer reviews its conclusions. A reference resolving to a real page is useful traceability, but it does not prove that the page supports every interpretation.

### Organizational knowledge and memory

Today, document knowledge is **scoped to the sources selected for a request**. Text, Word, spreadsheet, PDF, and supported image readers feed extracted material into the workflow. PDF text is read locally; scans and images need an eligible local vision/OCR path. Unavailable reading capabilities are reported rather than replaced with invented content.

Retrieval uses [SQLite FTS5](https://www.sqlite.org/fts5.html) keyword matching. Source identifiers, hashes, and page records connect retrieved passages to their origin. Earlier attachments require explicit same-chat reuse and revalidation. General document drafts and prior-answer conversions do not acquire the citation guarantees of the structured approval-note workflow.

Saved conversations and drafts provide continuity. They are separate from document indexes, and neither constitutes model training. A governed organization corpus with access-aware hybrid retrieval is part of the target architecture.

## Architecture

The application UI is plain HTML, CSS, and JavaScript, served by the Python coordinator. A [pywebview](https://pywebview.flowrl.com/) shell supplies the native window and a small bridge for actions such as file and repository selection. The coordinator uses Python's HTTP server, SQLite, and shared Pydantic contracts; the retained worker API uses FastAPI.

```mermaid
flowchart TB
    subgraph LOCAL["Local workspace"]
        UI["Chat / Code / Settings"] --> API["Loopback HTTP API and SSE events"]
        API --> CO["Python coordinator"]
        CO --> CTX["Context and document retrieval"]
        CO --> WF["Named workflow runners"]
        WF --> RT["Runtime adapters"]
        RT --> OL["Local Ollama API"]
        RT --> LL["Managed llama.cpp server"]
        WF --> POLICY["Action policy"]
        POLICY --> TOOLS["Document readers / artifact writers / bounded file operations"]
        TOOLS --> VAL["Workflow validators"]
        CTX --> DB[("SQLite canonical state")]
        CO --> DB
        VAL --> DB
        TOOLS --> FILES[("Attachments, artifacts, and backups")]
        DB --> PROOF["Job history and Proof Cards"]
        PROOF --> UI
    end
    subgraph MANAGED["Retained managed-worker profile"]
        WA["Authenticated worker API"] --> Q["Redis dispatch and leases"]
        Q --> EX["Executor"]
        EX --> KV["Restricted Kubernetes validation Jobs"]
    end
    CO -.->|"Explicit bounded dispatch"| WA
    EX -.->|"Results and observations"| CO
```

The coordinator holds the canonical request, conversation, approvals, and final-write authority. Redis carries disposable coordination state in the managed-worker profile; it is not the workspace database. Worker results return to the coordinator for acceptance.

The two runtime adapters serve both installation paths. Models already installed in a local Ollama are used through Ollama's own local API, without copying their weights. Models Refinix downloads run on its managed llama.cpp engine: pinned files, checked before launch, with a loopback listener and a per-launch API key. A model's origin decides which engine runs it.

The current curated model artifacts are `qwen3.5:4b-q4_K_M` for Ollama and a pinned Unsloth Qwen3.5 4B Q4_K_M GGUF with a vision projector for the managed engine. Their source revisions, licences, hashes, and workflow evidence are recorded separately in the [model catalogue](docs/model-catalog.md). The catalogue does not imply that every capability is ready on every computer.

Desktop work does not require Docker, Kubernetes, or Redis. The worker infrastructure is retained for bounded managed execution and later trusted-device support.

## Controlled agent execution

Refinix's current agent behavior is implemented through workflow-specific steps and output contracts. The harness owns tool use. For Code, the model receives labelled selected-file content and returns proposed replacements; it receives no command runner or authority to alter the access mode.

```mermaid
flowchart LR
    A["Connected folder and selected files"] --> P{"Access policy"}
    P -->|Denied| STOP["Record refusal"]
    P -->|"Approval required"| APPROVE["User decision"]
    APPROVE -->|Approved| M["Local model proposes replacements"]
    P -->|Automatic| M
    M --> V["Check JSON, selected paths, base hashes, and size limits"]
    V --> D["Complete reviewable diff"]
    D --> G{"Write policy"}
    G -->|"Approval required"| REVIEW["Approve the exact change"]
    G -->|Automatic| WRITE["Bounded file write with backup record"]
    REVIEW --> WRITE
```

The default **Partial access** mode permits selected reads and proposals, then requires approval for writes. **Ask before actions** also requires approval for reads. **Full access** permits eligible existing-file replacements inside the connected folder without asking each time; it does not enable project commands, Git, installs, network access, or file creation/deletion/renaming.

Local Apply/Undo is explicitly labelled **not sandbox tested**. The retained worker route has a bounded Python validation path with separate results. Neither a well-formed proposal nor a successful write proves the generated code is correct.

## Security and trust boundary

The boundary is defined by what each component can read, send, and write.

| Boundary | Mechanism and scope |
|---|---|
| UI to coordinator | A loopback listener, local Host/Origin checks, bounded requests, and a native bridge that does not accept arbitrary commands or filesystem paths from the page. |
| Documents to model | Request-bound sources, hash revalidation, page mapping, bounded context, and untrusted-data framing. Prompt framing helps describe the boundary; policy and validators enforce actions. |
| Model to files | Strict output parsing and selected-path/base-hash checks. The coordinator applies the access policy; model output cannot approve itself. |
| Artifact to user | Generated files remain in local artifact storage until a recorded, single-use export approval bound to the digest allows a copy out. |
| Coordinator to worker | The retained path uses pairing credentials, pinned TLS identity, bounded task packages, and receiver checks. Pairing does not merge workspaces or grant final-write authority. |
| Code to execution environment | On Ubuntu, a provisional sandbox runs the selected tests in a transient systemd user service with no network, Landlock-confined files and capped resources; a pass is bound to the exact inputs. macOS and Windows have no desktop sandbox in this Beta. Retained Kubernetes validation jobs have restricted resources and network policy. |
| Setup to upstream sources | Model downloads and update checks are user initiated. Managed files have recorded provenance and integrity checks. Connected setup is distinct from ordinary task execution. |

Canonical state lives in SQLite and adjacent local storage outside replaceable application files. The path resolver supports platform data roots, an explicit portable root, and legacy `.aegisforge` state without silently relocating it. Selected Code files remain in the connected repository; writes there use the Code policy and recovery records.

Local inference is the product requirement. A loopback endpoint alone cannot prove model locality or block traffic from another process. The current observer watches coordinator connections and samples the owned engine's sockets; it does not block traffic, cover the whole host, or observe externally owned Ollama as an owned engine. Network isolation claims need named enforcement and observation evidence.

See the [security contract](docs/security.md) for the detailed boundaries.

## Evidence and traceability

Refinix records jobs, attempts, lifecycle events, model/profile information, document sources, approvals, validation results, and artifact hashes where those records exist. A Proof Card assembles evidence for an attempt from those records and identifies the source of each displayed value.

A reviewer can inspect the recorded request and route, the document references or selected-file authorization, the resulting artifact or proposal, and the associated approvals. This is a local application record, not a certified immutable audit service.

Evidence has a scope. A missing observation stays **unavailable**. A validation attempt that ran no model has no model evidence. A configured network policy is not a measured traffic count. An observed count covers its stated window and processes, not permanent host-wide isolation.

## Current Implementation

Refinix Beta 0.1 is a standalone desktop app for macOS, Windows and Ubuntu. Its current paths include local Chat, request-bound document reading/search, document generation, Code proposals and Apply/Undo, durable state and recovery, model management, signed in-app updates, and Proof Cards.

| State | What the checkout contains |
|---|---|
| Implemented paths | Native shell and served UI; Ollama reuse and the managed llama.cpp engine; automatic local model choice; compatible-model admission with conservative bounds; persisted conversations/jobs; FTS5 retrieval; DOCX artifacts; Code policy, proposals, backups, approvals and Undo; signed, user-initiated updates with recovery on all three platforms. Availability still depends on the installed models and this computer's capacity. |
| Beta-labelled or provisional | Scan/image reading needs a local vision model and is labelled Beta. The Ubuntu Code sandbox is provisional; macOS and Windows have none. PDF generation uses macOS frameworks. Installing updates is checked on hosted test machines; testing on people's own computers is pending. |
| Retained prototype infrastructure | Worker API/executor, pairing/revocation, Redis coordination, and Kubernetes validation. Working across several computers is deferred from the first Beta. |
| Target capabilities | Device-accepted packages, qualified sandbox profiles beyond the provisional Ubuntu one, and governed organizational retrieval. |

A model the team never measured can still run on the computer that owns the workspace when its runtime says it can do the work; it gets conservative context and reply limits and is labelled as checked here rather than measured. Exact measured profiles are used when they exist.

Synthetic fixtures and frontend test surfaces are available for verification. They are distinct from ordinary application inference and do not establish customer deployments or model accuracy.

## Target Architecture

The first Beta is intended to provide a complete standalone journey on qualified Windows, macOS, and Linux profiles. It reuses the existing coordinator and workflow harness.

```mermaid
flowchart TD
    TASK["Task, attachments, and workflow requirements"] --> ROUTER["Automatic local capability and model routing"]
    MODELS["Compatible installed models and published evidence"] --> ROUTER
    HW["Lightweight hardware facts and current capacity"] --> ROUTER
    POLICY["Data scope and action policy"] --> ROUTER
    KNOW["Authorized document retrieval"] --> ROUTER
    ROUTER --> LOCAL["Local Ollama or managed llama.cpp"]
    LOCAL --> TOOLS["Bounded workflow tools"]
    TOOLS --> CHECK["Validators and action authorization"]
    CHECK --> OUT["Deliverable and attempt evidence"]
    ROUTER -.->|"After standalone Beta"| PEER["Trusted peer or private-server execution"]
    PEER -.->|"Validated bounded result"| CHECK
```

**Local model routing.** Choose an eligible installed model from task needs, supported capabilities, current resources, and published evidence. Record the choice and reason. Users retain preferences and may choose beyond recommendations; there is no claim of an optimal choice for every task.

**Standalone operation.** Complete graphical setup, compatible model provisioning/reuse, supported document and Code workflows, local isolation on eligible profiles, and authenticated user-initiated updates. Package/device/recovery evidence must support each advertised platform profile.

**Organizational knowledge.** Extend selected-document keyword retrieval into authorized corpus ingestion and qualified lexical/semantic retrieval, preserving source identity, version, and access scope. Indexing remains separate from training.

**Trusted compute after Beta.** Send complete jobs or bounded steps to authenticated peers or private servers, with receiver capacity admission and minimal inputs. The requesting coordinator retains canonical state and final writes. This direction does not shard a model across laptops or pool their VRAM.

The [project contract](docs/PROJECT.md), [model catalogue](docs/model-catalog.md), and [release contract](docs/releases.md) define this direction.

## Industrial use cases

| Work | Refinix's role | Human responsibility |
|---|---|---|
| Inspection review | Prepare a structured approval-note draft from a selected report and supporting procedures, on an eligible Documents profile. | Confirm source applicability, technical findings, and the final decision. |
| Procedure and internal-document lookup | Find wording across selected documents and return source/page references; use local generation where supported. | Check that the selected documents are current and sufficient. |
| Internal technical maintenance | Propose changes to selected existing code files, expose the diff, and apply according to the repository access mode. | Review correctness and arrange appropriate execution tests. |

These describe product workflows and intended organizational use, not reported customer installations.

## Developer setup (from source)

To use Refinix, [download it](#download-refinix-beta-01) instead. This section is for working on the source.

Run commands from the repository root. This is a **developer source setup**. Release packages build with Python 3.13 on macOS and Windows (python.org's installers) and Ubuntu's Python 3.12; source development works with either. A native window also requires the platform's WebView dependencies. Inference needs compatible local weights and an eligible runtime/profile.

Create an environment:

```sh
python -m venv .venv
```

Activate it with `. .venv/bin/activate` on macOS/Linux or `.venv\Scripts\Activate.ps1` in Windows PowerShell. Install the shared source dependencies, then open the app:

```sh
python -m pip install -r desktop/requirements-desktop.txt
python -m pip install --require-hashes -r backend/requirements-runtime.lock
python -m desktop
```

These dependency installs use network access unless suitable packages are already available locally. The desktop [platform lockfiles and setup notes](desktop/README.md) describe the more constrained build environments, including native dependencies.

For services without a native window:

```sh
python -X utf8 -m desktop --no-window
```

Or run the coordinator alone:

```sh
python -m backend.coordinator
```

The coordinator defaults to `http://127.0.0.1:8770`. The desktop startup checks the local runtime and reports model readiness; the coordinator-only command does not provide that desktop startup sequence.

The current Ollama baseline is `qwen3.5:4b-q4_K_M`. Reuse installed weights when available. Obtaining missing weights is a separate, explicit connected action; the catalogue records this baseline command:

```sh
ollama pull qwen3.5:4b-q4_K_M
```

A source checkout without a managed engine uses the local Ollama path. Managed model/engine setup follows its recorded manifests and provisioning path. Hardware suitability depends on weights, context, runtime buffers, and available memory; no universal hardware minimum is release-accepted.

### Configuration

| Setting | Purpose |
|---|---|
| `--state` | Select an explicit SQLite workspace database outside the repository. |
| `--port` | Set the preferred loopback port. Desktop startup selects another free port when necessary. |
| Settings → Models | Select workflow models, inspect readiness/provenance, and run available explicit self-tests. |
| `REFINIX_ENGINE=ollama` | Choose the external Ollama development path in a source checkout. |
| `REFINIX_DATA_ROOT` | Select an explicit absolute data root; legacy-store conflicts are handled separately by the path resolver. |

## Verification

The [CI workflow](.github/workflows/ci.yml) contains offline source checks and their dependency lockfiles. Representative commands are:

```sh
python -m unittest discover -s backend/contracts -t . -p 'test_*.py' -q
python -m unittest discover -s backend/coordinator -p 'test_*.py' -q
node --test frontend/app/test-*.cjs
```

The retained worker suite is intended for a suitable Unix/Linux environment:

```sh
python -m unittest discover -s backend/worker -p 'test_*.py' -q
```

The frontend glob is the form used in Linux CI. On shells that do not expand it, pass the individual test filenames.

<details>
<summary>Observed Windows checks from the October 2026 README review</summary>

- Frontend: **203/203 passed**.
- Shared contracts: **20/20 passed** with normal temporary-file access.
- Local desktop services reached `127.0.0.1:8770` using UTF-8 console output. The temporary service was stopped afterward and the listener was confirmed closed.
- Ollama 0.30.10 and the installed Qwen model were detected. This host lacked a checked execution profile, so inference was unavailable; no model-response verification passed.
- The coordinator suite terminated without a completed result on Windows with an access-violation exit. The worker suite could not run fully because its validator imports Unix-only `resource`.
- Earlier sandboxed attempts were also blocked by temporary-file and loopback permissions. Those runs are not passes.

These are bounded observations from one environment. They do not establish package acceptance, model quality, standalone sandbox qualification, or host-wide network isolation. See the [evaluation record](docs/evaluation.md) for separately recorded evidence.

</details>

## Repository structure

| Path | Responsibility |
|---|---|
| [`frontend/app/`](frontend/app) | Served Chat, Code, Settings UI and frontend checks. |
| [`desktop/`](desktop) | Native shell, lifecycle, engine/build inputs, platform packaging. |
| [`backend/coordinator/`](backend/coordinator) | API, context, document/Code workflows, runtime adapters, policy, state, artifacts, and evidence. |
| [`backend/contracts/`](backend/contracts) | Typed job/attempt/event/approval records and execution profiles. |
| [`backend/worker/`](backend/worker) | Retained worker API, dispatch, executor, and validation. |
| [`deploy/k3s/`](deploy/k3s) | Optional managed worker, Redis, and restricted validation manifests. |
| [`fixtures/c07/`](fixtures/c07) | Synthetic document and Code examples with expected results. |
| [`docs/PROJECT.md`](docs/PROJECT.md) | Current product contract, with focused security, model, and release documents beside it. |

The [design reference](frontend/design) is separate from the application UI served by the coordinator. Contributions follow [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Refinix source is licensed under [Apache License 2.0](LICENSE). Model weights, runtimes, dependencies, and organizational corpora retain their own licences and provenance requirements. The repository licence does not grant rights to third-party data.
