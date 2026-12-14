# Refinix LAN Peer-Compute Specification (Phase 3)

> **Living spec:** Project plans and scope evolve over time. Treat this as the active technical design for offline LAN peer-compute (SIH26117 / MRPL) — ask the user before making small targeted updates as requirements shift.
> The earlier initial planning draft is preserved at [`../archive/distributed-architecture-initial-plan.md`](../archive/distributed-architecture-initial-plan.md).

## 1. Goal & Non-Negotiable Constraints

Allow Refinix users on the **same local network (Wi-Fi or Ethernet, zero Internet required)** to discover nearby Refinix installations, pair with explicit two-sided consent, and run heavier local models hosted on another paired device — without merging workspaces, pooling VRAM, or installing Kubernetes/Redis on ordinary laptops.

- **Same-network zero-config:** Both devices have Refinix installed and sit on the same LAN/Wi-Fi. No manual IP/subnet pre-configuration required for normal discovery (with a guided direct-IP fallback when router AP/client isolation blocks multicast).
- **Offline-first & license-clean:** Zero public Internet calls; zero LGPL dependencies (`python-zeroconf` is LGPL-2.1 and avoided in favor of pure-stdlib UDP multicast).
- **Whole-job distribution only:** Dispatch complete jobs or bounded validated steps to a peer that holds the full model. Never shard model weights or pool VRAM across Wi-Fi laptops.
- **Strict workspace isolation:** Each coordinator owns its canonical chats, approvals, jobs, artifacts, and final writes. Pairing never merges workspaces.

## 2. Discovery (Same-Wi-Fi, Zero LGPL)

- **Primary mechanism (stdlib UDP multicast):** LocalSend-style lightweight JSON beacon over a dedicated LAN multicast group/port (pure Python stdlib `socket`, zero third-party license risk), advertising only non-sensitive metadata:
  - `device_id` (persistent local node UUID), `display_name`, `os_family`, `hardware_tier` (e.g., RAM/GPU summary), `availability` (`available` | `busy` | `paused`), `shared_model_count`, and HTTPS/mTLS port.
  - **Never broadcast** prompts, chat history, corpus contents, or credentials.
- **Discovery grants no trust:** Discovered peers are unauthenticated locators only.
- **Guided fallback:** Manual `IP:port` entry in the Connect overlay for networks with AP/client isolation or blocked multicast.
- **OS platform notes:**
  - **Windows:** Prompt/guide user if the Wi-Fi profile is set to *Public* (Windows Firewall blocks inbound LAN discovery/ports unless *Private* or explicitly allowed).
  - **macOS:** Bundle `Info.plist` must declare `CFBundleIdentifier` and `NSLocalNetworkUsageDescription`, and the LAN socket must be opened by the `.app` process so macOS Local Network Privacy persists cleanly.

## 3. Connect Overlay UI (Ola/Uber-Style)

- **Trigger:** Dedicated **Connect** button in the main app shell opens a compact floating overlay on top of the active workspace (no full-page redirect).
- **Peer list / radar view:** Shows reachable Refinix devices on the LAN with clear live badges:
  - **Active / Available** vs **Busy** (never show fabricated physical distance).
  - Hardware summary, runtime status, and number of shared models.
- **One-click request:** Clicking an available device sends a pairing request and shows a pending state until accepted or declined.

## 4. Two-Sided MITM-Proof Pairing

1. **Incoming consent popup (receiver):** Displays `"<Device Name> wants to connect — accept pairing?"` alongside a **6-digit Short Authentication String (SAS)** derived from both peers' ephemeral/mTLS handshake keys (or MIT pure-Python SPAKE2).
2. **Mutual verification:** Both users confirm the matching 6-digit code and click **Accept**.
3. **Scoped credentials:** Exchange revocable relationship tokens over self-signed mTLS, stored in OS-protected credential storage (`backend/coordinator/credentials.py`).
4. **Reversible:** Either side can **Pause Sharing** or **Revoke** at any time; revocation immediately rejects new requests and cancels/reconciles active remote attempts without deleting local workspace data.

## 5. Model Picker Split & Owner Approval

Once paired, the requester's **Models** dropdown/picker cleanly separates two sections:

1. **My Models:** Local Ollama models and Refinix-managed `llama.cpp` models on this device.
2. **Connected Device Models:** Owner-approved models exposed by currently connected peers, clearly badged with the host device name and live status (`Available` / `Busy`).

Receivers explicitly choose which local models (if any) are shared with paired peers — local models are not automatically exposed without owner opt-in.

## 6. Execution, Receiver Controls & Storage

- **Lightweight peer receiver (no K3s/Redis required):** Desktop peers run a bounded receiver module backed by local SQLite admission state (reusing existing `backend/contracts/v1.py`, `backend/coordinator/dispatch.py`, and `backend/coordinator/pairing.py` semantics). Retained K3s/Redis (`backend/worker/`, `deploy/k3s/`) remain optional managed-server infrastructure.
- **Receiver-wide admission:** Enforce per-device concurrency and memory budgets across all paired requesters so a host laptop is never overcommitted.
- **Receiver visibility & override:** While executing a peer job, the receiver's UI shows who is using compute, the task type (never full prompt contents by default), and one-click **Stop Job**, **Pause Sharing**, and **Revoke** controls.
- **Bounded context & recovery:** Remote Chat carries bounded selected context; remote Code returns patches + validation evidence (never direct canonical writes on the requester); lost connections reconcile receipts before retrying so final writes remain idempotent.

## 7. Incremental Build Order (3 Slices)

1. **Slice 1 — Discovery, Connect Overlay & Two-Sided Pairing:**
   - Pure-stdlib UDP multicast beacon + direct-IP fallback.
   - Floating Connect overlay UI (Available / Busy peer cards).
   - Two-sided pairing popup with 6-digit SAS over mTLS + OS credential storage + Revoke.
2. **Slice 2 — Connected Device Models & Whole-Job Chat Dispatch:**
   - Receiver model-sharing opt-in and capability advertisement to paired peers.
   - Model picker split (`My Models` + `Connected Device Models`).
   - Streaming whole-job Chat dispatch, cancellation, and SQLite receiver admission.
3. **Slice 3 — Receiver Controls, Code/Document Routing & Offline Proof:**
   - Live receiver status banner (`Stop Job`, `Pause Sharing`).
   - Bounded remote Code/Documents routing where policy/capability permits.
   - Two-device offline verification window and Proof Card binding (`trusted LAN` vs `public egress = 0`).
