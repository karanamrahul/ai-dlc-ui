# Off-target unit testing

## Present this

1. **Interactive (recommended):** open [`Unit-Factory-Explained.html`](Unit-Factory-Explained.html) — same Hark UI as Wi‑Fi Patch QA (stack layers, factory steps, live SRNG/NSS, Stage 2 SIL, scenario×stage).
2. **PPT for reviews:** [`Unit-Factory-Architecture.pptx`](Unit-Factory-Architecture.pptx) — screenshot deck of that page.
3. **Research dashboard:** [`index.html`](index.html)

Regenerate PPT screenshots:

```bash
node capture_slides.js          # needs puppeteer-core + Chrome
python3 build_architecture_pptx.py
```

## Live proofs

```bash
make -C poc-srng test    # 5,021 / 0
make -C poc-nss test     # 16,023 / 0
```
