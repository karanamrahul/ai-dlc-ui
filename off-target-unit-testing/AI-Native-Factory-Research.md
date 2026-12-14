# AI DLC — code review & test iteration (no SME markdown farm)

Companion: [`AI-Native-Factory-Explained.html`](AI-Native-Factory-Explained.html).

Lore names in this repo: **Bombadil Broadband** (org), **Bree SDK** (platform tree), **Entwood** (lab boards).

## The question

Can we run AI development life-cycles (build → review → test → fix) on a complete codebase **without** asking every subject-matter expert to write `.md` files per module / per DLC?

**Yes.** That is how production systems ship.

## How knowledge works without SME novels

| Layer | Source | Human cost |
|-------|--------|------------|
| Codebase index / auto-wiki | Source, headers, tests, call graphs (DeepWiki-style) | Near zero after connect repo |
| Per-change brief | Ticket + diff + linked crash/CR | Already exists |
| Harness truth | Unit / ASan / SIL gates / CI logs | Already the definition of done |
| Thin policy | One `AGENTS.md` + optional `REVIEW.md` | Small, Fellowship-owned |
| Escape learning | One bullet when a bug slips | Only on failures |

SMEs do **not** author per-DLC design encyclopedias. They merge, and occasionally append anti-patterns to the thin policy.

## Code review loop

1. Change opens on the forge  
2. Review agent reads **diff + nearby code + thin REVIEW/AGENTS** (Devin Review pattern)  
3. CI / Unit Factory / SIL run  
4. Optional auto-fix for clear failures  
5. Human merges; wrong agent call → one policy bullet  

Refs: [Devin Review](https://docs.devin.ai/work-with-devin/devin-review), [AGENTS.md](https://docs.devin.ai/onboard-devin/agents-md), [DeepWiki](https://docs.devin.ai/work-with-devin/deepwiki)

## Test iteration loop

Factory Missions / Google software-factory pattern:

1. Contract from ticket + gates (not SME prose)  
2. Worker: tests first, then code (fresh context)  
3. Harness judges  
4. **Fresh** validator — never the builder — checks contract  
5. Fix features until pass or escalate  

Refs: [Factory Missions](https://factory.com/news/missions-architecture), [Google software factory](https://codelabs.developers.google.com/codelabs/software-factory-end-to-end)

## What not to do

- Staff a documentation factory before agents can work  
- Block Wave 1 on “complete module markdown coverage”  
- Let the implementing agent be the final judge of its own tests  

## Wave 1 (Bombadil)

- Repo index + thin AGENTS/REVIEW  
- Review agent comments on forge (no merge rights)  
- Worker ↔ Stage 1/2 harness loop on host-safe changes  
