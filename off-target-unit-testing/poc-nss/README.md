# PoC: NSS H2N / N2H ring contract (host)

**What:** Unit-test the Host↔NSS descriptor-ring contract using the public
`qca-nss-drv` shape (`nss_core.h`: `hlos_h2n_desc_rings`, `hlos_n2h_desc_ring`,
`NSS_H2N_DESC_RING_FLAGS_TX_STOPPED`).

**What it is not:** Proprietary NSS firmware or a full `qca-nss-drv` port.
Those stay behind a message stub / HIL. This is Stage‑1 Unit Factory for the
NSS *host* seam.

```bash
make test
```
