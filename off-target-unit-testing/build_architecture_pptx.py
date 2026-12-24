#!/usr/bin/env python3
"""Unit Factory PPT: architecture, stages, factory walkthrough+code, live SRNG, live NSS, Stage-2 SIL."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

OUT = "Unit-Factory-Architecture.pptx"

BG = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x4A, 0x4A, 0x4A)
LINE = RGBColor(0x33, 0x33, 0x33)
HDR = RGBColor(0x00, 0x00, 0x00)
COL_IN = RGBColor(0xF5, 0xF5, 0xF5)
COL_FACT = RGBColor(0xEE, 0xF3, 0xF8)
COL_EXEC = RGBColor(0xF7, 0xF7, 0xF7)
COL_SIG = RGBColor(0xEE, 0xF6, 0xEE)
COL_UNIT = RGBColor(0xE8, 0xF8, 0xF0)
COL_SIL = RGBColor(0xE8, 0xF1, 0xFA)
COL_HIL = RGBColor(0xFD, 0xF0, 0xE6)
COL_OK = RGBColor(0xE6, 0xF6, 0xEA)
COL_STEP = RGBColor(0xF4, 0xF7, 0xFB)
COL_CODE = RGBColor(0xF0, 0xF0, 0xF0)
COL_WARN = RGBColor(0xFF, 0xF4, 0xE0)


def set_run(run, size=11, bold=False, color=INK, name="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = name


def blank_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()
    return slide


def add_title(slide, text, sub=None):
    title = slide.shapes.add_textbox(Inches(0.35), Inches(0.18), Inches(12.6), Inches(0.4))
    p = title.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = text
    set_run(run, size=20, bold=True, color=INK)
    if sub:
        box = slide.shapes.add_textbox(Inches(0.35), Inches(0.52), Inches(12.6), Inches(0.35))
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = sub
        set_run(run, size=11, bold=False, color=MUTED)


def add_footer(slide, text):
    foot = slide.shapes.add_textbox(Inches(0.35), Inches(7.08), Inches(12.6), Inches(0.28))
    p = foot.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = text
    set_run(run, size=9, bold=False, color=MUTED)


def add_box(slide, left, top, width, height, title, lines, fill_rgb, title_size=12, mono=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    shape.line.color.rgb = LINE
    shape.line.width = Pt(1.0)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    set_run(run, size=title_size, bold=True, color=INK)
    font = "Consolas" if mono else "Calibri"
    body = 9 if mono else 10
    for line in lines:
        p = tf.add_paragraph()
        p.space_before = Pt(1)
        run = p.add_run()
        run.text = line
        set_run(run, size=body, bold=False, color=MUTED, name=font)
    return shape


def add_header(slide, left, top, width, text):
    box = slide.shapes.add_textbox(left, top, width, Inches(0.28))
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    set_run(run, size=13, bold=True, color=HDR)


def add_arrow(slide, x1, y1, x2, _y2):
    connector = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, x1, y1 - Inches(0.08), x2 - x1, Inches(0.16)
    )
    connector.fill.solid()
    connector.fill.fore_color.rgb = RGBColor(0x66, 0x66, 0x66)
    connector.line.fill.background()


def slide1_architecture(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "1 · Unit Factory Architecture (PDF §3)",
        "Inputs → Unit Factory (1–5) → Execution + selection (6–10) → Signals · on-prem",
    )
    gap = Inches(0.16)
    col_w = Inches(2.98)
    x0 = Inches(0.3)
    x1 = x0 + col_w + gap
    x2 = x1 + col_w + gap
    x3 = x2 + col_w + gap
    y_hdr = Inches(0.9)
    y0 = Inches(1.2)
    bw = col_w

    add_header(slide, x0, y_hdr, bw, "Inputs")
    add_header(slide, x1, y_hdr, bw, "Unit Factory")
    add_header(slide, x2, y_hdr, bw, "Execution + selection")
    add_header(slide, x3, y_hdr, bw, "Signals")

    add_box(slide, x0, y0, bw, Inches(1.3), "Gerrit",
            ["12.5 / 13.1 repos", "host, FW, NSS, NSS FW, HAL, userspace"], COL_IN)
    add_box(slide, x0, y0 + Inches(1.4), bw, Inches(1.1), "Product builds",
            ["compile_commands.json", "per product config"], COL_IN)
    add_box(slide, x0, y0 + Inches(2.6), bw, Inches(1.35), "CR system + rigs",
            ["customer CRs, crash dumps", "WMI / HTT / NSS captures"], COL_IN)

    add_box(slide, x1, y0, bw, Inches(1.0), "1 Seam extractor",
            ["TU + flags → undefined symbols", "→ unit.json"], COL_FACT)
    add_box(slide, x1, y0 + Inches(1.1), bw, Inches(1.1), "2 Host platforms",
            ["kernel / RTOS / HAL / NSS shim", "+ KUnit/UML where allowed"], COL_FACT)
    add_box(slide, x1, y0 + Inches(2.3), bw, Inches(0.9), "3 Fake generator",
            ["FFF / CMock · regen each build"], COL_FACT)
    add_box(slide, x1, y0 + Inches(3.3), bw, Inches(1.1), "4 Test authoring",
            ["human oracles · LLM + filters", "build / 5×pass / coverage↑"], COL_FACT)
    add_box(slide, x1, y0 + Inches(4.5), bw, Inches(0.95), "5 Contract corpus",
            ["TLV golden + CR repro inputs"], COL_FACT)

    add_box(slide, x2, y0, bw, Inches(1.0), "6 Hermetic host build",
            ["clang/gcc x86 · ccache · REAPI"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(1.1), bw, Inches(1.0), "7 Runners",
            ["unit · invariants · ASan/UBSan · gcov"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(2.2), bw, Inches(1.0), "8 Deep checks",
            ["libFuzzer/AFL++ · CBMC · Mull"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(3.3), bw, Inches(0.95), "9 Test selection",
            ["CLDI impact × coverage map"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(4.35), bw, Inches(0.95), "10 Cross-branch replay",
            ["13.1 CR tests on 12.5 / mainline"], COL_EXEC)

    add_box(slide, x3, y0, bw, Inches(1.0), "Results store",
            ["outcome + coverage per test"], COL_SIG)
    add_box(slide, x3, y0 + Inches(1.1), bw, Inches(1.1), "Gerrit vote",
            ["pass/fail · changed-line cov · mutants"], COL_SIG)
    add_box(slide, x3, y0 + Inches(2.3), bw, Inches(0.9), "Dashboards",
            ["TU harness % · flake · escaped CRs"], COL_SIG)
    add_box(slide, x3, y0 + Inches(3.3), bw, Inches(0.95), "Fix-gap ledger",
            ["Present / Gap / N/A per branch"], COL_SIG)
    add_box(slide, x3, y0 + Inches(4.35), bw, Inches(0.95), "CLDI",
            ["impact · twins · Time Machine"], COL_SIG)

    mid_y = y0 + Inches(2.85)
    add_arrow(slide, x0 + bw + Inches(0.01), mid_y, x1 - Inches(0.01), mid_y)
    add_arrow(slide, x1 + bw + Inches(0.01), mid_y, x2 - Inches(0.01), mid_y)
    add_arrow(slide, x2 + bw + Inches(0.01), mid_y, x3 - Inches(0.01), mid_y)
    add_footer(slide, "Source: Off-Target Unit Testing for the Whole Wi-Fi Stack §3 · CLDI · on-prem")


def slide2_stages(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "2 · Three stages — what runs where",
        "Stage 1+2 = primary CI. Stage 3 = residual physics on Entwood boards.",
    )
    w, h, y = Inches(3.95), Inches(5.0), Inches(1.05)
    add_box(slide, Inches(0.35), y, w, h, "STAGE 1 — UNIT (primary)", [
        "Every patch · p90 < 10 min · no board",
        "",
        "WHAT: real .c algorithms on x86",
        "  · ath12k SRNG HP/TP math",
        "  · NSS H2N/N2H ring contract",
        "  · WMI/HTT TLV parse (corpus)",
        "  · KUnit mac80211/cfg80211",
        "",
        "HOW: seam → host platform → fakes",
        "  → oracles → ASan/UBSan/gcov",
        "",
        "LIVE TODAY:",
        "  SRNG  5021 checks · 0 fail",
        "  NSS  16023 checks · 0 fail",
        "  KUnit  146/146 pass (UML)",
    ], COL_UNIT, title_size=13)
    add_box(slide, Inches(4.5), y, w, h, "STAGE 2 — SIL (primary)", [
        "Merge / nightly · QEMU / sim",
        "",
        "WHAT: whole image + fake Wi-Fi",
        "  · QEMU OpenWrt x86/64 boot",
        "  · ubus / netifd smoke",
        "  · mac80211_hwsim + hostapd",
        "    EHT/MLO assoc / rekey",
        "  · CLDI testbed sim scenarios",
        "    (nss_offload_traffic, …)",
        "",
        "LIVE TODAY (testbed --backend sim):",
        "  nss_offload_traffic gates FIRED",
        "  throughput −7.6% WARN",
        "  nss wifili.tx_drops jumped",
        "  → candidate vs baseline caught",
    ], COL_SIL, title_size=13)
    add_box(slide, Inches(8.65), y, w, h, "STAGE 3 — HIL (secondary)", [
        "Selected / nightly · real boards",
        "",
        "WHAT only Stage 1–2 cannot see",
        "  · Real WLAN FW asserts",
        "  · NSS line-rate / PPE",
        "  · DMA coherency · RF",
        "  · Suspend / thermal",
        "",
        "HOW: same scenario IDs as SIL",
        "  CLDI impact selects which run",
        "",
        "NOT shown live here (no Entwood",
        "  attached to this agent).",
        "  Goal: shrink this set over time.",
    ], COL_HIL, title_size=13)
    add_footer(slide, "Same pyramid as Pigweed / Zephyr / FreeRTOS / Intel KUnit / OpenWrt hwsim")


def slide3_factory_code(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "3 · Unit Factory step-by-step — what code, what we assert",
        "One module walkthrough. Boxes 1→7 from the architecture, with the actual test surface.",
    )
    add_box(slide, Inches(0.3), Inches(1.0), Inches(4.2), Inches(5.7),
            "Factory steps (clear)", [
        "① SEAM — measure cost",
        "   nm -u ath12k/mac.o → 196 undefs",
        "   Pick pure-logic first (SRNG, rings)",
        "",
        "② HOST PLATFORM — cut hardware",
        "   Rings/registers = normal RAM",
        "   No PCIe / no FW blob required",
        "",
        "③ FAKES — only if symbols remain",
        "   FFF for printk/lock later",
        "",
        "④ ORACLES — what we claim",
        "   fill/wrap + invariant free∈[0,n−1]",
        "   NSS: TX_STOPPED blocks enqueue",
        "",
        "⑥⑦ BUILD+RUN with sanitizers",
        "   gcc -fsanitize=address,undefined",
        "   Fail the patch if ASan fires",
        "",
        "⑨ SELECT via CLDI when scaled",
        "   Only tests covering touched TUs",
    ], COL_STEP, title_size=13)

    add_box(slide, Inches(4.7), Inches(1.0), Inches(8.2), Inches(2.7),
            "CODE UNDER TEST — ath12k SRNG (from upstream hal.c)", [
        "/* produce: advance HP unless ring full (TP) */",
        "next_hp = (srng->u.src_ring.hp + entry_size) % ring_size;",
        "if (next_hp == srng->u.src_ring.cached_tp) return NULL;",
        "desc = ring_base_vaddr + srng->u.src_ring.hp;",
        "srng->u.src_ring.hp = next_hp;",
        "",
        "WE ASSERT: after N produces + M reaps, free slots ∈ [0, n−1]; full refuses produce",
    ], COL_CODE, title_size=12, mono=True)

    add_box(slide, Inches(4.7), Inches(3.85), Inches(8.2), Inches(2.85),
            "CODE UNDER TEST — NSS H2N ring (public qca-nss-drv shape)", [
        "/* host enqueue into H2N; NSS FW drains nss_index */",
        "if (flags & NSS_H2N_DESC_RING_FLAGS_TX_STOPPED) return -1;",
        "if (h2n_free(r) == 0) { tx_q_full_cnt++; return -1; }",
        "descs[hlos_index] = d;  hlos_index = (hlos_index+1) % size;",
        "",
        "WE ASSERT: full refuses; TX_STOPPED blocks; indices never overwrite unread descs",
        "NOTE: proprietary NSS FW binary is NOT executed — contract of the host ring is",
    ], COL_CODE, title_size=12, mono=True)
    add_footer(slide, "poc-srng/ + poc-nss/ · dual-target real algorithms · sanitizers are the reason to leave the board")


def slide4_live_srng(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "4 · LIVE example A — ath12k SRNG (WLAN HAL)",
        "Re-run on this machine · Stage 1 proof · no hardware",
    )
    add_box(slide, Inches(0.3), Inches(1.0), Inches(6.4), Inches(5.7),
            "What / why / how", [
        "MODULE: ath12k HAL shared rings (TCL/REO/CE path)",
        "BUG CLASS: index wrap, full/empty confusion → UAF / stuck TX",
        "",
        "STEPS WE RAN:",
        "  1. Seam scan → SRNG helpers are low-HW pure math",
        "  2. Transcribe get_next + num_free to host C",
        "  3. gcc -fsanitize=address,undefined",
        "  4. Tests: fill/wrap + 5000-step random produce/reap",
        "",
        "COMMAND:",
        "  make -C off-target-unit-testing/poc-srng test",
        "",
        "LIVE OUTPUT:",
        "  srng host tests: 5021 checks, 0 failures",
        "  Exit 0 · ASan clean · UBSan clean",
    ], COL_OK, title_size=13)
    add_box(slide, Inches(6.9), Inches(1.0), Inches(5.95), Inches(5.7),
            "Maps to factory boxes", [
        "1 Seam     — chose SRNG over mac.o (196 undefs)",
        "2 Host     — ring buffer in malloc'd RAM",
        "4 Oracle   — free ∈ [0,n−1] property",
        "6 Build    — host gcc",
        "7 Runner   — ASan+UBSan executable",
        "",
        "NEXT for WLAN HAL:",
        "  · More ring types (REO/TCL/CE)",
        "  · Golden MMIO init traces from Entwood",
        "  · Mull on changed ring lines in Gerrit",
        "",
        "THIS IS NOT:",
        "  · Full ath12k driver under QEMU yet",
        "  · Real DMA — that stays HIL",
    ], COL_FACT, title_size=13)
    add_footer(slide, "Artifact: off-target-unit-testing/poc-srng · algorithms from torvalds/linux v7.4-rc6 ath12k/hal.c")


def slide5_live_nss(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "5 · LIVE example B — NSS H2N / N2H rings (host contract)",
        "Public qca-nss-drv ring shape · not proprietary NSS FW · Stage 1 for NSS layer",
    )
    add_box(slide, Inches(0.3), Inches(1.0), Inches(6.4), Inches(5.7),
            "What / why / how", [
        "MODULE: NSS host ↔ FW descriptor rings",
        "  (nss_core.h: hlos_h2n_desc_rings,",
        "   hlos_n2h_desc_ring, TX_STOPPED flag)",
        "",
        "BUG CLASS: queue-full races, TX stop ignored,",
        "  overwrite unread N2H → corrupt offload path",
        "  (see also fixture CR-peer-delete-nss-race)",
        "",
        "STEPS WE RAN:",
        "  1. Model H2N enqueue + NSS consume",
        "  2. Model N2H produce + host dequeue",
        "  3. Fault: TX_STOPPED blocks enqueue",
        "  4. 8000-step random invariant on indices",
        "",
        "COMMAND:",
        "  make -C off-target-unit-testing/poc-nss test",
        "",
        "LIVE OUTPUT:",
        "  nss H2N/N2H host tests: 16023 checks, 0 failures",
    ], COL_OK, title_size=13)
    add_box(slide, Inches(6.9), Inches(1.0), Inches(5.95), Inches(5.7),
            "Honest scope + next", [
        "THIS PROVES:",
        "  · NSS host ring contract is unit-testable",
        "  · Same factory as ath12k SRNG",
        "  · ASan watches the ring buffers",
        "",
        "THIS DOES NOT EXECUTE:",
        "  · Proprietary NSS firmware ELF",
        "  · Real PPE / line-rate datapath",
        "",
        "NEXT (still Stage 1–2):",
        "  · Message stub for nss_wifi_peer_*",
        "  · Corpus from CR-peer-delete-nss-race",
        "  · Wire into Stage 2 nss_offload_traffic",
        "",
        "HIL keeps real NSS load tests",
    ], COL_FACT, title_size=13)
    add_footer(slide, "Artifact: off-target-unit-testing/poc-nss · ring constants/flags from public qca-nss-drv nss_core.h")


def slide6_stage2_sil(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "6 · Stage 2 SIL — how we show it (and a live sim run)",
        "Two tracks: (A) QEMU OpenWrt + hwsim  ·  (B) CLDI testbed sim scenarios — we ran B live",
    )
    add_box(slide, Inches(0.3), Inches(0.95), Inches(6.35), Inches(3.35),
            "How to stand up Stage 2 (checklist)", [
        "A. QEMU OpenWrt image",
        "   1. Build target x86/64 (or armsr) from Bree SDK/OpenWrt",
        "   2. Enable kmod-mac80211-hwsim, hostapd, ubus, netifd",
        "   3. qemu-system-x86_64 -nographic … boot rootfs",
        "   4. Smoke: ubus call system board",
        "   5. hwsim: create radios → hostapd MLO tests",
        "      (tests/hwsim/test_eht.py / parallel-vm.py)",
        "",
        "B. CLDI testbed SIL (available in-repo today)",
        "   python3 -m testbed run --backend sim --build baseline \\",
        "       --scenarios nss_offload_traffic,slo_assoc_basic …",
        "   same for candidate → compare → gates",
    ], COL_SIL, title_size=12)
    add_box(slide, Inches(6.85), Inches(0.95), Inches(6.05), Inches(3.35),
            "LIVE Stage 2 run (just now)", [
        "$ python3 -m testbed run --backend sim …",
        "  baseline:  nss_offload_traffic PASS",
        "  candidate: nss_offload_traffic PASS (ran)",
        "$ python3 -m testbed compare baseline candidate",
        "",
        "overall: WARN  ← gates fired (good!)",
        "  throughput  −7.6% vs baseline (warn>5%)",
        "  nss wifili.tx_drops  919 → 12849",
        "",
        "Seeded candidate fault = 7% NSS dip",
        "→ proves SIL catches NSS regressions",
        "  without a board attached",
    ], COL_WARN, title_size=12)
    add_box(slide, Inches(0.3), Inches(4.45), Inches(12.6), Inches(2.35),
            "How this appears in CI (slide-ready story)", [
        "Presubmit: Stage 1 selected unit tests (SRNG/NSS/KUnit) + optional QEMU boot smoke",
        "Merge/nightly: Stage 2 full — QEMU image + hwsim MLO pack + testbed scenarios (incl. nss_offload_traffic)",
        "Gerrit comment: unit JUnit + SIL compare JSON (throughput/nss/peer_leak gates) + link to artifacts",
        "Label every sim artifact SIMULATED (testbed already does) so nobody confuses it with Entwood HIL",
        "When Entwood exists: same scenario IDs, --backend ssh, Stage 3 residual only",
    ], COL_STEP, title_size=12)
    add_footer(slide, "Live SIL log: experiments/live-sil-*.txt · cldi-testbed --backend sim · QEMU hwsim is the production OpenWrt path")


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide1_architecture(prs)
    slide2_stages(prs)
    slide3_factory_code(prs)
    slide4_live_srng(prs)
    slide5_live_nss(prs)
    slide6_stage2_sil(prs)
    prs.save(OUT)
    print("wrote", OUT, "slides=", len(prs.slides))


if __name__ == "__main__":
    main()
