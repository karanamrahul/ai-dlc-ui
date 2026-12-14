## Factory AI architecture (in depth)

**[`Factory-Architecture-In-Depth.html`](Factory-Architecture-In-Depth.html)** — org loop, Droid, Enterprise Controls, autonomy ladder, Missions roles, safety, knowledge surfaces.

## Deep review (Devin / Factory / Claude / Codex)

**[`AI-DLC-Production-Deep-Review.html`](AI-DLC-Production-Deep-Review.html)**

# Off-target unit testing

## AI-native factory (new)

**[`AI-Native-Factory-Explained.html`](AI-Native-Factory-Explained.html)** — **AI DLC = SDLC with AI**; two paths (**crash fix** | **feature**); shared review+test loop; no SME .md farm. Notes: [`AI-Native-Factory-Research.md`](AI-Native-Factory-Research.md).


## Explain Stage 1 / 2 / 3 to the team

**[`Three-Stages-Explained.html`](Three-Stages-Explained.html)** — focused walkthrough: pitch, stack ownership, Stage 1 / 2 / 3, compare table, what to say in the room.

## Keep both decks

| File | What |
|------|------|
| **[`Unit-Factory-Architecture.pptx`](Unit-Factory-Architecture.pptx)** | **Clear 6-slide PPT** — architecture, stages, code, live SRNG, live NSS, Stage 2 SIL. Primary for reviews. |
| **[`Unit-Factory-Hark-Visual.pptx`](Unit-Factory-Hark-Visual.pptx)** | **Hark visual PPT** — screenshot twin of the interactive page. |
| **[`Unit-Factory-Explained.html`](Unit-Factory-Explained.html)** | Interactive Hark UI (same language as Wi‑Fi Patch QA). |
| [`index.html`](index.html) | Research dashboard |

Rebuild (they do not overwrite each other):

```bash
python3 build_architecture_pptx.py   # clear 6-slide
node capture_slides.js && python3 build_hark_visual_pptx.py   # Hark visual
```

## Live proofs

```bash
make -C poc-srng test    # 5,021 / 0
make -C poc-nss test     # 16,023 / 0
```
