# Off-Target Unit Testing for OpenWrt / Bree SDK Wi-Fi — Research Addendum

**Status:** v1.3 research addendum to *Off-Target Unit Testing for the Whole Wi-Fi Stack* (Rahul Karanam, CLDI, 11 Dec 2026)  
**This package:** measured experiments on upstream Linux **v7.4-rc6**, fact-check of the 17 citations, OpenWrt-specific path, **unit→SIL→HIL strategy**, simulator build steps, **WLAN FW / NSS / HAL simulation boundaries**, and interactive visuals (`index.html`).  
**On-prem constraint unchanged:** nothing in this design needs a cloud service.

## One-paragraph verdict

The v1.0 architecture is directionally right and production-grade in spirit: **seams → host platforms → generated fakes → human oracles + filtered LLM drafts → sanitizers/fuzz/mutation → impact-based selection → cross-branch CR replay**. Primary CI should be **Unit Factory + OpenWrt SIL** (QEMU image + mac80211_hwsim / hostapd hwsim); **HIL on Entwood boards is residual**. What this research changes vs a board-first plan is the *kernel path* (prefer **KUnit/UML** for driver lifecycle; userspace shim for pure-logic HAL/TLV), the *OpenWrt integration points* (package `UNIT_TESTING`, hostapd hwsim, Config-kernel.in gaps), and a handful of **citation corrections**. Measured today: **146/146** cfg80211+mac80211 KUnit cases pass under UML with no hardware; ath12k exposes **~858 unique undefined symbols across 46 TUs** (seam cost); a transcribed SRNG host test runs **5021 checks under ASan with 0 failures**.

## 0. High-level strategy (unit → SIL → HIL)

| Layer | What | When in CI |
|---|---|---|
| **1. Unit (primary)** | Off-target Unit Factory: KUnit/UML, host shim, ASan, fuzz, CR regressions | Every patch (selected), p90 &lt; 10 min |
| **2. SIL (primary)** | QEMU OpenWrt (`x86/64`, later `armsr`) + `mac80211_hwsim` + hostapd hwsim (EHT/MLO) + ubus/netifd smoke | Merge / nightly; optional fast boot smoke on patch |
| **3. HIL (secondary)** | Real Entwood/IPQ: WLAN FW, NSS, RF, DMA, suspend | Selected by CLDI impact; nightly residual |

You do not invent a greenfield “OpenWrt simulator.” Compose **QEMU + hwsim + Unit Factory** — that composition *is* the simulator. Same pyramid as Pigweed (host first), Zephyr (`native_sim` + Twister), FreeRTOS (CMock + POSIX sim), Project Mu (host tests required), Intel wireless (KUnit under UML), and OpenWrt/hostapd (QEMU + hwsim). Step-by-step SIL build order is in `index.html` § Simulator steps.

### 0.1 Bombadil Broadband WLAN FW / NSS / hardware-specific simulation

Closed firmware means no perfect virtual IPQ on day 1. Simulate at the boundary:

| Tier | What | Primary use |
|---|---|---|
| **① Message FW stub** | Stateful WMI/HTT (and NSS msgs) from CR/golden corpus + fault inject | Host lifecycle & contract bugs without silicon |
| **② HAL + NSS fakes** | Register-file, SRNG RAM, fake shm rings, golden MMIO traces | Programming order, ring math, NSS control path |
| **③ FW/NSS logic on host** | RTOS shim for buildable `.c` (parsers, tables, classifiers) | ASan/fuzz/CBMC on firmware logic |
| **④ Optional ISS / rehost** | Vendor ISS or HALucinator-class binary rehost | R&D / deep fuzz — not primary Gerrit gate |
| **⑤ HIL residual** | Real Entwood FW assert, NSS load, RF, DMA | Physics only |

Diagram, fidelity table, and phased steps: `index.html` § FW / NSS sim.

---

## 1. What we measured (2026-12-11, America/Los_Angeles)

| Experiment | Result |
|---|---|
| Upstream tree | `torvalds/linux` **v7.4-rc6** (`03b7d7c0643b…`) |
| KUnit cfg80211 + mac80211 under UML | **11 suites, 146 cases, 0 fail** (~3 s rebuild+run once UML image exists; first configure/build ~100 s). Requires `/dev/shm` **without** `noexec` (UML needs `PROT_EXEC` mmap). |
| ath10k/11k/12k x86_64 module build | Success in ~30 s (`make drivers/net/wireless/ath/ath{10,11,12}k/`) |
| Seam scan (`nm -u` per `.o`) | ath12k: **46 TUs / 858 unique U**; ath11k: **30 / 729**; ath10k: **22 / 500** |
| Hardest TUs (ath12k) | `mac.o` (196), `core.o` (111), `pci.o` (96), `wmi.o` (90) |
| Amortized fake set | Top symbols span many TUs: spinlock_bh, kfree/kmalloc, ath12k_warn/dbg, RCU, dma_map/unmap, mutex, skb |
| Host PoC (`poc-srng/`) | SRNG HP/TP math under ASan+UBSan: **5021 checks, 0 fail**; gcov **100% lines** on helpers |

Raw JSON: `experiments/seams-refined.json`. KUnit suite list: `experiments/kunit-wifi-suites.txt`.

---

## 2. Citation audit (corrections for v1.0)

| Ref | Verdict | Correction |
|---|---|---|
| [1] Pigweed host + sanitizers | **PARTLY** | Facades/backends and host tests with ASan/TSan/UBSan/fuzzers: confirmed ([pigweed.dev](https://pigweed.dev/showcases/sense/host_tests.html), [analysis](https://pigweed.dev/get_started/analysis.html)). **MSan is not supported** in Pigweed today (`b/234876100`). Drop MSan from the Pigweed bullet or mark “when available”. |
| [2][3] Project Mu / EDK2 | Treat as **CONFIRMED in spirit** (host tests + cmocka/GoogleTest are real); re-verify the exact “build stops if missing” wording against Mu overview before gating language goes external. |
| [4][5] FreeRTOS Unity/CMock + CBMC | **CONFIRMED** pattern (kernel CMock tests; CBMC proofs on parsers in AWS workflow). |
| [6][7] Wireless KUnit in all-tests | **CONFIRMED** by running them: cfg80211 + mac80211 suites exist and pass under UML; `tools/testing/kunit/configs/all_tests.config` enables Intel iwlwifi for CI. |
| [8] ath11k KUnit “got … in Nov 2026” | **CONTRADICTED / overstated** | Patch **posted** 2026-11-02 ([PATCH 3/3](https://lists.openwall.net/linux-kernel/2026/11/02/1491)). On 2026-12-08 Baochen Qiang replied he is **not sure ath11k should introduce KUnit**, and it should **not** ride a bugfix series ([reply](https://lists.openwall.net/linux-kernel/2026/12/08/498)). **Not in v7.4-rc6.** Rewrite as: “proposed; under maintainer discussion; pattern is the right one for us to adopt in-tree or out-of-tree.” |
| [9] Zephyr native_sim / Twister / bus emulators | **CONFIRMED** (docs). |
| [10] coreboot cmocka + memory-struct mocks | **CONFIRMED** (tutorial). |
| [11] AMD openSIL LLM tests 73/76, 98.8% | Verify arXiv `2606.19725` before external use; treat numbers as **paper-claimed** until PDF opened in your environment. |
| [12] Meta TestGen-LLM | **CONFIRMED** | Filters: build → pass → pass **5/5** (flake filter) → **must increase coverage**. Deployment: improved ~**10%** of classes touched; **73%** of improvements accepted ([arXiv:2402.09171](https://arxiv.org/html/2402.09171)). Note: mutant-kill is *your* stronger filter, not TestGen-LLM’s published filter. |
| [13] Meta JiT catching tests (589 / 60% / 74) | Spot-check engineering.fb.com / arXiv `2601.22832` before quoting externally; keep as “Meta-reported 2026”. |
| [14] Predictive test selection | **CONFIRMED** direction (Machalica et al. 2019); keep “>99.9% faulty changes” only with the paper’s exact definition of recall. |
| [15] Google TAP 1.23% | **PARTLY — wording** | Sources describe **~1.23% of tests / test targets** that ever found a real breakage (after flake filtering), **not** “1.23% of test executions”. Distance finding stands: targets **>10 dependency hops** almost never transition. ([ICST keynote slides](https://www.aster.or.jp/conference/icst2017/program/jmicco-keynote.pdf); Memon et al. ICSE-SEIP 2017). |
| [16] Mutation 16.9M / 776K / 15%→89% | **CONFIRMED** | 16,935,148 mutants over 776,740 changelists; arid-node suppressions raised productive mutants from ~**15% to 89%** ([arXiv:2102.11378](https://arxiv.org/html/2102.11378v2)). |
| [17] syzbot >13,500; fix 52%→24% | **CONFIRMED** | LPC’25 slides: >13,500 since 2017; fix rate by time-to-discover: **52% (<7d) … 24% (>1y)** ([PDF](https://lpc.events/event/19/contributions/2195/attachments/1876/4021/%5BLPC'25%5D%20syzbot%20ci.pdf)). |

**Must-fix before the doc leaves the building:** [1] MSan, [8] ath11k status, [15] “tests” vs “executions”.

---

## 3. Architecture upgrades (keep the factory, sharpen the seams)

### 3.1 Two host platforms for kernel code (not one)

| Surface | Primary host | Why |
|---|---|---|
| Peer/MLO lifecycle, crash recovery, mac80211 callbacks, RCU-ish paths | **KUnit under UML** (and `kunit.py --arch=x86_64` when you need KASAN/KCSAN) | Matches Intel iwlwifi + mac80211/cfg80211; static stubs (`kunit_activate_static_stub`); VISIBLE_IF_KUNIT; real `sk_buff` / locking semantics |
| SRNG index math, TLV encode/decode, pure tables, idempotent helpers | **Userspace link-seam** (this repo’s `poc-srng/`) | Tiny binaries, ASan/UBSan/libFuzzer trivial, content-keyed cache, works on **5.4-era** Bree SDK trees where KUnit may be absent |

v1.0’s “kernel shim as the only path” is still valid as a *fallback* for vendor trees, but it is the expensive way to get lifecycle fidelity. Prefer KUnit where the kernel is ≥5.5 or where you can carry KUnit tests against a newer backports tree.

### 3.2 OpenWrt / Bree SDK integration (missing from v1.0)

1. **Userspace daemons already have a pattern:** `libubox` / `ubus` gate tests with `-DUNIT_TESTING=ON`, ship CTest + **cram** shell tests, and build `*-san` binaries with `-fsanitize=undefined,address,leak`. Mirror that in any OpenWrt package Makefile you own (`CMAKE_OPTIONS += -DUNIT_TESTING=ON` + a `Build/Check` or CI job). netifd today has **no** unit-test hook — opportunity, not blocker.
2. **Do not reinvent hostapd:** upstream `tests/hwsim` already covers association/rekey and **EHT/MLO** (`test_eht.py`, `HWSimRadio(use_mlo=True)`), runnable via `tests/hwsim/vm/parallel-vm.py`. Treat hwsim as the userspace/MLO contract suite; put unit tests under it, not beside a second framework.
3. **Wireless drivers arrive via `package/kernel/mac80211` backports**, not the target kernel tree. Seam extraction and KUnit must run against the **backports** source (or upstream equivalent), with OpenWrt’s patch stack applied. `compile_commands.json` via the kernel’s `scripts/clang-tools/gen_compile_commands.py` or `bear` around the package build.
4. **Config-kernel.in today exposes** `KERNEL_KASAN`, `KERNEL_UBSAN`, `KERNEL_KCOV`, `KERNEL_PROVE_LOCKING` — but **not** `KERNEL_KUNIT`, `KERNEL_KFENCE`, or `KERNEL_DEBUG_KMEMLEAK`. For on-router oracles you either add those options or keep heavy memory checking on the **off-target** KUnit/UML and host-shim paths (which is the point of this design).
5. **QEMU targets** (`x86/64`, `armsr/armv8`) + projects like `openwrt-tests` (labgrid) are the *system* layer above unit tests — use them for netifd/ubus integration, not for SRNG math.

### 3.3 Seam economics (from the measurement)

- **~50 symbols cover most TUs** once smart fakes exist for: allocator, spinlock_bh/mutex/RCU, skb lifecycle, dma map/unmap, ieee80211_*/cfg80211_*, printk/ratelimited warn paths, workqueue/timer.
- Roll out by **(CR density from Time Machine) ÷ (undef count)** — mac/wmi/peer/dp_rx first; leave pci/ahb/mhi for later or KUnit-with-stubs.
- `mac.o` at ~196 undefs is **not** day-1 host-shim material; it is day-1 **KUnit fixture** material (fake `ath12k_base`, stub firmware exchange) — exactly what the Nov 2026 ath11k series attempted.

### 3.4 Bug class → technique (production map)

| Bug class | Best off-target technique | Evidence |
|---|---|---|
| Parser / TLV memory safety | libFuzzer/AFL++ + ASan; CBMC on hot parsers | FreeRTOS/AWS CBMC; OSS-Fuzz; hostapd fuzz targets |
| Host↔FW contract drift | Shared golden byte corpus decoded on both sides | Differential testing; your contract corpus box |
| Lifecycle / ordering (peer, MLO, recovery) | Invariant / deterministic simulation under KUnit or shim; optional P/TLA+ for the protocol | Hughes PBT; TigerBeetle/Antithesis idea; ath11k recovery KUnit proposal |
| Data races | TSan on host fakes; KCSAN on `kunit.py --arch=x86_64` | Pigweed TSan; kernel KCSAN |
| Missing fixes across 12.5 / 13.1 / mainline | **Executable** CR regression replay (not patch-id matching) | Stronger than Vanir-style text match |
| Register programming order | Register-file fake + golden traces from a rig | coreboot; HALucinator-class rehosting for deep FW |
| Plain logic (ring math, rate tables) | Host unit + mutation on changed lines | This PoC; Google Mull-style review mutants |

### 3.5 Quality gates (defensible numbers)

Aligned with Google’s public guidance ([Code Coverage Best Practices](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html)):

| Gate | Start | Raise when |
|---|---|---|
| Report-only → block on new failures | weeks 1–6 | flake **<1%** for 2 weeks |
| Changed-line coverage floor | **60%** warn (Google “acceptable”) | **75%** commendable on crash/peer/MLO paths; aim **90%+ on new lines** in those paths |
| Surviving mutants on changed lines | comment-only | require review on crash/peer/MLO (Google arid-suppressed mutants) |
| LLM-drafted tests | never merge raw | build + **5/5 pass** + coverage↑ **or** mutant kill (Meta filter + your bar) |

---

## 4. Revised roadmap notes (OpenWrt-aware)

| Phase | Add beyond v1.0 |
|---|---|
| 0 (w1–2) | Ship `poc-srng`-style host tests for HAL ring + one TLV; stand up **mac80211/cfg80211 KUnit** in CI (proven today); one ath12k KUnit fixture sketch for peer or recovery; 5 CR regressions |
| 1 (w3–6) | RTOS shim for FW; **shared WMI/HTT corpus**; Gerrit Checks comment; cross-branch replay; wire `UNIT_TESTING` into owned OpenWrt packages |
| 2 (m2–3) | Full seam scan over Bree SDK `compile_commands.json`; NSS; nightly fuzz; hostapd hwsim MLO job in the same dashboard |
| 3 (m4–6) | Diff mutation; CBMC on parsers; catching tests; escaped-CR dashboard; optional OpenWrt `KERNEL_KUNIT` Kconfig patch upstream |

---

## 5. Honest limits (unchanged, restated)

Off-target will not see real RF, DMA coherency, or FW/HW races — Entwood boards stay. Fakes can lie — validate smart fakes against rig traces. Vendor FW toolchains may block host clang — shim intrinsics or skip. LLM tests are shallow without mutant/coverage filters.

---

## 6. Package layout

```
off-target-unit-testing/
  index.html              interactive visuals
  RESEARCH.md             this document
  Off-Target-Unit-Testing-Architecture.pdf   original v1.0
  experiments/            seam JSON, KUnit summary
  poc-srng/               host ASan demo of SRNG math
```

Open `index.html` for the architecture diagrams, measured charts, and gating ladder.
