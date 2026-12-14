# PoC: ath12k SRNG ring math on the host

Tiny demonstration of the Unit Factory idea from the architecture doc:

- Take the **real algorithms** from upstream `ath12k/hal.c` (HP/TP produce/consume/`num_free`)
- Compile them as a normal x86 program
- Run under **ASan + UBSan**
- Drive a **property-based** loop (5 000 random produce/reap steps) that asserts `free ∈ [0, n−1]`

No kernel headers, no hardware, no UML.

```bash
make test          # ASan+UBSan
make coverage      # gcov (expect ~100% line on the transcribed math)
```

Measured here (2026-12-11): **5021 checks, 0 failures**; gcov **100% lines** of the ring helpers.
