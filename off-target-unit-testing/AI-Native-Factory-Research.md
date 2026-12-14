# AI DLC — crash-fix path & feature path

Companion: [`AI-Native-Factory-Explained.html`](AI-Native-Factory-Explained.html).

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
