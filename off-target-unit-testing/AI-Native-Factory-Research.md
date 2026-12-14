# AI-native software factory — research notes

Purpose: architecture inputs for automating AI-native development at Qualcomm.
Companion visual: [`AI-Native-Factory-Explained.html`](AI-Native-Factory-Explained.html).

## Sources (primary)

| System | What we took | Link |
|--------|----------------|------|
| **Devin / Cognition** | Brain + isolated Devbox VM; snapshot sleep/wake across CI/review; org orchestration + identity/audit; junior-scale verifiable work at parallel; humans for ambiguity | [Enterprise deployment](https://docs.devin.ai/enterprise/deployment/overview), [Cloud agents lessons](https://cognition.com/blog/what-we-learned-building-cloud-agents), [2025 performance review](https://cognition.com/blog/devin-annual-performance-review-2025), [Blockdiff / otterlink](https://cognition.com/blog/blockdiff) |
| **Factory** | Software factory loop; Missions = orchestrator / workers / independent validators; validation contract **before** features; externalized shared state; model specialization; autonomy spectrum; enterprise hierarchical controls | [Factory 2.0](https://factory.com/news/software-factory), [Missions architecture](https://factory.com/news/missions-architecture), [Enterprise docs](https://docs.factory.com/enterprise) |
| **Google software factory** | Tech-lead orchestrator; DEV session vs fresh QA session; black-box tests from spec only; remediation loop with new QA session each round | [Codelab](https://codelabs.developers.google.com/codelabs/software-factory-end-to-end) |
| **Microsoft agentic SDLC** | Spec as source of truth; assessor → specifier → generator; resolution gates | [Agentic platform](https://developer.microsoft.com/blog/learn-from-microsoft-transform-software-development-through-an-agentic-platform/), [agentic-sdlc-starter](https://github.com/microsoft/agentic-sdlc-starter) |
| **OpenSearch “Ralph”** | Harness-first: live local stack; coordinator + parallel developers + QA + validator; catch integration in seconds | [Blog](https://opensearch.org/blog/harness-first-agentic-sdlc-how-opensearch-builds-software-using-its-own-search-engine/) |
| **AI-SDLC protocol (arxiv)** | Producer ≠ reviewer at infrastructure level; validator quorum; disagreement → human | [arXiv](https://arxiv.org/html/2606.20615v1) |

## Non‑negotiable design rules (org level)

1. **Isolation** — Agent execution gets its own kernel (VM or equivalent), not a shared-kernel multi-tenant container for untrusted code.
2. **Contract before code** — Behavioral assertions define done before workers implement.
3. **Builder ≠ judge** — Validators start with fresh context; they do not patch; orchestrator issues fix work.
4. **Async survival** — Snapshot/sleep across Gerrit CI and review; do not burn compute waiting.
5. **Verifiability gate** — Autonomy only where harness can PASS/FAIL (Unit Factory Stage 1–2, then residual HIL).
6. **Human merge** — Especially near proprietary WLAN/NSS FW and RF.
7. **Learn the corpus** — Escaped CRs, twins, and gate failures feed the next contract library.

## Qualcomm Wave 1 backlog (recommended)

- Agent VM image with QSDK host toolchain + `compile_commands.json`
- Mission template: “add Stage‑1 host test for TU X” with ASan contract
- Fleet: Coverity/SAST fix PRs with human merge
- CLDI impact → scenario selection draft comments on Gerrit
- First-pass review agent (comment only)

## What not to automate first

- Silent FW binary changes
- RF / HIL without human scenario ownership
- Ambiguous cross-layer architecture redesigns without a written contract
