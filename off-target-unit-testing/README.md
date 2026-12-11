# Off-target unit testing

## Present this (clear)

1. **Slide deck (keep this):** [`Unit-Factory-Architecture.pptx`](Unit-Factory-Architecture.pptx)  
   Clear 6-slide architecture PPT: Unit Factory diagram · three stages · factory+code · live SRNG · live NSS · Stage 2 SIL.

2. **Optional interactive page:** [`Unit-Factory-Explained.html`](Unit-Factory-Explained.html)  
   Same content in Hark UI (like Wi‑Fi Patch QA). Separate from the PPT.

3. **Research dashboard:** [`index.html`](index.html)

Rebuild the PPT (does not touch the Hark HTML):

```bash
python3 build_architecture_pptx.py
```

## Live proofs

```bash
make -C poc-srng test    # 5,021 / 0
make -C poc-nss test     # 16,023 / 0
```
