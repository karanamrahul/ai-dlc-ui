#!/usr/bin/env python3
"""Build Unit Factory PPT: architecture + three stages + live worked example."""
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


def set_run(run, size=11, bold=False, color=INK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Calibri"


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
    title = slide.shapes.add_textbox(Inches(0.4), Inches(0.22), Inches(12.5), Inches(0.42))
    p = title.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = text
    set_run(run, size=22, bold=True, color=INK)
    if sub:
        box = slide.shapes.add_textbox(Inches(0.4), Inches(0.58), Inches(12.5), Inches(0.32))
        p = box.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = sub
        set_run(run, size=11, bold=False, color=MUTED)


def add_footer(slide, text):
    foot = slide.shapes.add_textbox(Inches(0.4), Inches(7.05), Inches(12.5), Inches(0.3))
    p = foot.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = text
    set_run(run, size=9, bold=False, color=MUTED)


def add_box(slide, left, top, width, height, title, lines, fill_rgb, title_size=12):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    shape.line.color.rgb = LINE
    shape.line.width = Pt(1.0)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = title
    set_run(run, size=title_size, bold=True, color=INK)
    for line in lines:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(2)
        run = p.add_run()
        run.text = line
        set_run(run, size=10, bold=False, color=MUTED)
    return shape


def add_header(slide, left, top, width, text):
    box = slide.shapes.add_textbox(left, top, width, Inches(0.32))
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    set_run(run, size=14, bold=True, color=HDR)


def add_arrow(slide, x1, y1, x2, _y2):
    connector = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, x1, y1 - Inches(0.09), x2 - x1, Inches(0.18)
    )
    connector.fill.solid()
    connector.fill.fore_color.rgb = RGBColor(0x66, 0x66, 0x66)
    connector.line.fill.background()


def slide1_architecture(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "Off-Target Unit Testing — Unit Factory Architecture",
        "CLDI · WLAN host / FW / NSS / HAL / userspace · on-prem · "
        "Inputs → Unit Factory → Execution + selection → Signals",
    )
    gap = Inches(0.18)
    col_w = Inches(2.95)
    x0 = Inches(0.35)
    x1 = x0 + col_w + gap
    x2 = x1 + col_w + gap
    x3 = x2 + col_w + gap
    y_hdr = Inches(0.95)
    y0 = Inches(1.28)
    bw = col_w

    add_header(slide, x0, y_hdr, bw, "Inputs")
    add_header(slide, x1, y_hdr, bw, "Unit Factory")
    add_header(slide, x2, y_hdr, bw, "Execution + selection")
    add_header(slide, x3, y_hdr, bw, "Signals")

    add_box(slide, x0, y0, bw, Inches(1.35), "Gerrit",
            ["12.5 / 13.1 repos", "host, FW, NSS, NSS FW,", "HAL, userspace"], COL_IN)
    add_box(slide, x0, y0 + Inches(1.45), bw, Inches(1.15), "Product builds",
            ["compile_commands.json", "per product config"], COL_IN)
    add_box(slide, x0, y0 + Inches(2.70), bw, Inches(1.45), "CR system + rigs",
            ["customer CRs,", "crash dumps,", "WMI / HTT / NSS captures"], COL_IN)

    add_box(slide, x1, y0, bw, Inches(1.05), "1 Seam extractor",
            ["TU + flags → undefined", "symbols, globals, statics"], COL_FACT)
    add_box(slide, x1, y0 + Inches(1.15), bw, Inches(1.15), "2 Host platforms",
            ["kernel shim · RTOS shim", "HAL register-file · NSS shim"], COL_FACT)
    add_box(slide, x1, y0 + Inches(2.40), bw, Inches(0.95), "3 Fake generator",
            ["FFF / CMock fakes,", "regenerated each build"], COL_FACT)
    add_box(slide, x1, y0 + Inches(3.45), bw, Inches(1.15), "4 Test authoring",
            ["human oracles · LLM factory", "compile-repair + coverage loop"], COL_FACT)
    add_box(slide, x1, y0 + Inches(4.70), bw, Inches(0.95), "5 Contract corpus",
            ["TLV golden vectors", "CR repro inputs"], COL_FACT)

    add_box(slide, x2, y0, bw, Inches(1.05), "6 Hermetic host build",
            ["clang/gcc x86, ccache,", "remote exec (Buildbarn)"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(1.15), bw, Inches(1.05), "7 Runners",
            ["unit · invariants ·", "ASan / UBSan / TSan · gcov"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(2.30), bw, Inches(1.05), "8 Deep checks",
            ["libFuzzer / AFL++", "CBMC proofs · Mull mutation"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(3.45), bw, Inches(0.95), "9 Test selection",
            ["CLDI impact + coverage map", "→ tests per patch"], COL_EXEC)
    add_box(slide, x2, y0 + Inches(4.50), bw, Inches(0.95), "10 Cross-branch replay",
            ["run 13.1 CR tests", "on 12.5 / mainline"], COL_EXEC)

    add_box(slide, x3, y0, bw, Inches(1.05), "Results store",
            ["(repo, commit, config, test)", "→ outcome, coverage"], COL_SIG)
    add_box(slide, x3, y0 + Inches(1.15), bw, Inches(1.15), "Gerrit vote",
            ["pass/fail, changed-line", "coverage, surviving mutants"], COL_SIG)
    add_box(slide, x3, y0 + Inches(2.40), bw, Inches(0.95), "Dashboards",
            ["TU harness %, flake,", "escaped CRs"], COL_SIG)
    add_box(slide, x3, y0 + Inches(3.45), bw, Inches(0.95), "Fix-gap ledger",
            ["Present / Gap / N/A", "per branch"], COL_SIG)
    add_box(slide, x3, y0 + Inches(4.50), bw, Inches(0.95), "CLDI",
            ["impact, twins,", "Time Machine"], COL_SIG)

    mid_y = y0 + Inches(2.9)
    add_arrow(slide, x0 + bw + Inches(0.02), mid_y, x1 - Inches(0.02), mid_y)
    add_arrow(slide, x1 + bw + Inches(0.02), mid_y, x2 - Inches(0.02), mid_y)
    add_arrow(slide, x2 + bw + Inches(0.02), mid_y, x3 - Inches(0.02), mid_y)

    add_footer(
        slide,
        "Source: Off-Target Unit Testing for the Whole Wi-Fi Stack §3 (Rahul Karanam · CLDI · v1.0) · on-prem",
    )


def slide2_three_stages(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "Three stages — Unit → SIL → HIL",
        "Primary CI is off-target unit tests + OpenWrt/QEMU/hwsim SIL. Boards are a thin residual for physics.",
    )

    # Three big stage cards
    w = Inches(3.9)
    y = Inches(1.15)
    h = Inches(4.55)
    add_box(
        slide, Inches(0.4), y, w, h,
        "STAGE 1 — UNIT (primary)",
        [
            "Every patch · p90 < 10 min",
            "",
            "• Seam extract (nm -u / unit.json)",
            "• KUnit/UML + host shim",
            "• FFF/CMock fakes",
            "• ASan / UBSan / gcov",
            "• Contract corpus (WMI/HTT)",
            "• CR regressions + Mull",
            "• FW message stub (no silicon)",
            "",
            "Proves: logic, memory, contracts",
            "No board required",
        ],
        COL_UNIT, title_size=14,
    )
    add_box(
        slide, Inches(4.55), y, w, h,
        "STAGE 2 — SIL (primary)",
        [
            "Merge / nightly · minutes+",
            "",
            "• QEMU OpenWrt x86/64 (armsr later)",
            "• Image boot + ubus/netifd smoke",
            "• mac80211_hwsim radios",
            "• hostapd hwsim (EHT/MLO)",
            "• Same corpus injected where possible",
            "• Package UNIT_TESTING + *-san",
            "",
            "Proves: integration without RF",
            "Full userspace + kernel, fake Wi-Fi",
        ],
        COL_SIL, title_size=14,
    )
    add_box(
        slide, Inches(8.7), y, w, h,
        "STAGE 3 — HIL (secondary)",
        [
            "Selected / nightly · scarce",
            "",
            "• Alder / IPQ real boards",
            "• Real WLAN FW asserts",
            "• NSS offload under load",
            "• DMA coherency · RF",
            "• Suspend / thermal",
            "• Same scenario IDs as SIL",
            "",
            "Proves: physics & silicon only",
            "CLDI impact selects what runs",
        ],
        COL_HIL, title_size=14,
    )

    # Flow note
    note = slide.shapes.add_textbox(Inches(0.4), Inches(5.85), Inches(12.5), Inches(0.9))
    tf = note.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = (
        "Order matters: Stage 1 + 2 are the daily gate. Stage 3 shrinks as stubs/hwsim absorb scenarios. "
        "Same pattern as Pigweed (host first), Zephyr (native_sim), FreeRTOS (CMock + sim), "
        "Intel wireless (KUnit/UML), OpenWrt/hostapd (QEMU + hwsim)."
    )
    set_run(run, size=12, bold=False, color=MUTED)

    add_footer(slide, "CLDI / QSDK · unit + simulator first · boards last · escaped-CR rate is the scoreboard")


def slide3_live_example(prs):
    slide = blank_slide(prs)
    add_title(
        slide,
        "Live worked example — ath12k SRNG on the host (no board)",
        "Real run on this machine · proves Stage 1 of the factory · 11 Dec 2026",
    )

    # Left: steps
    add_box(
        slide, Inches(0.35), Inches(1.05), Inches(6.3), Inches(5.7),
        "Step-by-step (what we actually did)",
        [
            "1. Pick a pure-logic surface from the seam scan",
            "    ath12k SRNG HP/TP math in drivers/.../hal.c",
            "    (hardest TUs are mac/core — start easier)",
            "",
            "2. Dual-target the algorithms (PDF principle #1)",
            "    Transcribe src/dst get_next + num_free to host C",
            "    No kernel headers · register/ring as normal memory",
            "",
            "3. Hermetic host build with sanitizers (boxes 6–7)",
            "    gcc -O1 -g -fsanitize=address,undefined …",
            "",
            "4. Author oracles (box 4) — not just smoke",
            "    Fill/wrap tests + 5,000-step invariant:",
            "    free ∈ [0, n−1] after every produce/reap",
            "",
            "5. Run · collect signal (Results store)",
            "    LIVE:  srng host tests: 5021 checks, 0 failures",
            "    gcov:  100% lines on transcribed helpers",
            "",
            "6. Same factory pattern already measured for wireless",
            "    KUnit UML: 146/146 cfg80211+mac80211 pass",
            "    Seam day-1: ath12k 46 TUs / 858 unique undefs",
        ],
        COL_STEP, title_size=14,
    )

    # Right: proof panel
    add_box(
        slide, Inches(6.85), Inches(1.05), Inches(5.95), Inches(2.35),
        "LIVE OUTPUT (re-run just now)",
        [
            "$ make -C poc-srng test",
            "gcc … -fsanitize=address,undefined -o test_srng_host",
            "./test_srng_host",
            "srng host tests: 5021 checks, 0 failures",
            "",
            "Exit code: 0   ·   ASan clean   ·   UBSan clean",
        ],
        COL_OK, title_size=14,
    )
    add_box(
        slide, Inches(6.85), Inches(3.55), Inches(5.95), Inches(1.55),
        "What this proves",
        [
            "• Real ath12k algorithms run off-target today",
            "• Sanitizers catch memory/UB without a board",
            "• Property tests find orderings humans miss",
            "• This is Unit Factory boxes 2→4→6→7 in action",
        ],
        COL_FACT, title_size=13,
    )
    add_box(
        slide, Inches(6.85), Inches(5.25), Inches(5.95), Inches(1.5),
        "Next live proofs (same pipeline)",
        [
            "• WMI/HTT message stub + CR corpus (FW SIL)",
            "• QEMU OpenWrt boot + hwsim MLO (Stage 2)",
            "• One customer CR: fail pre-fix / pass post-fix",
        ],
        COL_SIL, title_size=13,
    )

    add_footer(
        slide,
        "Artifact: off-target-unit-testing/poc-srng · upstream algorithms from torvalds/linux v7.4-rc6 ath12k/hal.c · no hardware",
    )


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide1_architecture(prs)
    slide2_three_stages(prs)
    slide3_live_example(prs)
    prs.save(OUT)
    print("wrote", OUT, "slides=", len(prs.slides))


if __name__ == "__main__":
    main()
