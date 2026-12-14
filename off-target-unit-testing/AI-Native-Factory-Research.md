# AI DLC — research notes

**Single HTML:** [`AI-DLC-Deep-Analysis.html`](AI-DLC-Deep-Analysis.html)

# AI DLC — crash-fix path & feature path

Companion: [`AI-DLC-Deep-Analysis.html`](AI-DLC-Deep-Analysis.html).

Lore: **Bombadil Broadband** · **Bree SDK** · **Entwood** boards.

## Definition

**AI DLC = SDLC with AI.** Same software development life cycle; agents perform scoped work inside the stages.

It is **not** another name for Unit/SIL/HIL. Those are **verification layers** used on both AI DLC paths.

## The two paths

| | Crash fix | Feature |
|--|-----------|---------|
| Intake | Dump, assert, CR, failed gate | Ticket, RFC, product intent |
| Contract | Repro that fails then passes | Done bullets **before** code |
| Change | Minimal patch | Often multi-step |
| Prove | Regression + related scenarios | New tests + scenarios |
| AI sweet spot | Clear verifiable junior-scale fix (Devin pattern) | Contract → worker → fresh validator (Factory Mission pattern) |

## Shared inner loop (the “AI” part)

Change → review (fresh) → verify (Unit → SIL → Entwood residual) → iterate → human merge → learn (one policy bullet on escapes).

## No SME markdown farm

Knowledge = indexed codebase + ticket/diff + harness + thin `AGENTS.md`/`REVIEW.md`. SMEs merge and clarify when blocked; they do not author a .md per AI DLC.

## Related pages

- [`Three-Stages-Explained.html`](Three-Stages-Explained.html) — verification only (Unit / SIL / HIL)
- [`Unit-Factory-Architecture.pptx`](Unit-Factory-Architecture.pptx) — clear architecture deck

## Deep review page

See [`AI-DLC-Deep-Analysis.html`](AI-DLC-Deep-Analysis.html) for production examples:

| Example | Path | System |
|---------|------|--------|
| Nubank ETL migration 8–12× | Feature | Devin |
| Goldman pilot / human+CI merge | Org controls | Devin |
| Comarch XSLT 10k person-days → 45 days | Feature | Factory Missions |
| You.com MCP timeout | Crash/debug | Factory |
| HubSpot 7k AI PRs / 50k reviews | Feature + review | Claude harness |
| Spotify 650+/mo migration PRs | Feature | Claude Agent SDK |
| CircleCI Chunk fail→green PR | Crash | Claude |
| Datadog 22% incident catch in replay | Review | Codex |
| Rakuten ~50% MTTR | Crash/ops | Codex |
