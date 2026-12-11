#!/usr/bin/env python3
"""Build a single-slide PPT matching the PDF Unit Factory architecture (§3)."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

OUT = "Unit-Factory-Architecture.pptx"

# PDF-like palette (light technical paper)
BG = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x4A, 0x4A, 0x4A)
LINE = RGBColor(0x33, 0x33, 0x33)
HDR = RGBColor(0x00, 0x00, 0x00)
COL_IN = RGBColor(0xF5, 0xF5, 0xF5)
COL_FACT = RGBColor(0xEE, 0xF3, 0xF8)
COL_EXEC = RGBColor(0xF7, 0xF7, 0xF7)
COL_SIG = RGBColor(0xEE, 0xF6, 0xEE)


def set_run(run, size=11, bold=False, color=INK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Calibri"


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
    tf.auto_size = None
    # margins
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
    tf = box.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    set_run(run, size=14, bold=True, color=HDR)


def add_arrow(slide, x1, y1, x2, y2):
    """Simple rightward chevron between columns."""
    connector = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, x1, y1 - Inches(0.09), x2 - x1, Inches(0.18)
    )
    connector.fill.solid()
    connector.fill.fore_color.rgb = RGBColor(0x66, 0x66, 0x66)
    connector.line.fill.background()


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank

    # White background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()

    # Title
    title = slide.shapes.add_textbox(Inches(0.4), Inches(0.22), Inches(12.5), Inches(0.45))
    tf = title.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = "Off-Target Unit Testing — Unit Factory Architecture"
    set_run(run, size=22, bold=True, color=INK)

    sub = slide.shapes.add_textbox(Inches(0.4), Inches(0.58), Inches(12.5), Inches(0.3))
    tf = sub.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = (
        "CLDI · WLAN host / FW / NSS / HAL / userspace · on-prem · "
        "Inputs → Unit Factory → Execution + selection → Signals"
    )
    set_run(run, size=11, bold=False, color=MUTED)

    # Column geometry (mirrors PDF §3)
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

    # --- Inputs ---
    add_box(
        slide, x0, y0, bw, Inches(1.35),
        "Gerrit",
        ["12.5 / 13.1 repos", "host, FW, NSS, NSS FW,", "HAL, userspace"],
        COL_IN,
    )
    add_box(
        slide, x0, y0 + Inches(1.45), bw, Inches(1.15),
        "Product builds",
        ["compile_commands.json", "per product config"],
        COL_IN,
    )
    add_box(
        slide, x0, y0 + Inches(2.70), bw, Inches(1.45),
        "CR system + rigs",
        ["customer CRs,", "crash dumps,", "WMI / HTT / NSS captures"],
        COL_IN,
    )

    # --- Unit Factory 1–5 ---
    add_box(
        slide, x1, y0, bw, Inches(1.05),
        "1 Seam extractor",
        ["TU + flags → undefined", "symbols, globals, statics"],
        COL_FACT,
    )
    add_box(
        slide, x1, y0 + Inches(1.15), bw, Inches(1.15),
        "2 Host platforms",
        ["kernel shim · RTOS shim", "HAL register-file · NSS shim"],
        COL_FACT,
    )
    add_box(
        slide, x1, y0 + Inches(2.40), bw, Inches(0.95),
        "3 Fake generator",
        ["FFF / CMock fakes,", "regenerated each build"],
        COL_FACT,
    )
    add_box(
        slide, x1, y0 + Inches(3.45), bw, Inches(1.15),
        "4 Test authoring",
        ["human oracles · LLM factory", "compile-repair + coverage loop"],
        COL_FACT,
    )
    add_box(
        slide, x1, y0 + Inches(4.70), bw, Inches(0.95),
        "5 Contract corpus",
        ["TLV golden vectors", "CR repro inputs"],
        COL_FACT,
    )

    # --- Execution 6–10 ---
    add_box(
        slide, x2, y0, bw, Inches(1.05),
        "6 Hermetic host build",
        ["clang/gcc x86, ccache,", "remote exec (Buildbarn)"],
        COL_EXEC,
    )
    add_box(
        slide, x2, y0 + Inches(1.15), bw, Inches(1.05),
        "7 Runners",
        ["unit · invariants ·", "ASan / UBSan / TSan · gcov"],
        COL_EXEC,
    )
    add_box(
        slide, x2, y0 + Inches(2.30), bw, Inches(1.05),
        "8 Deep checks",
        ["libFuzzer / AFL++", "CBMC proofs · Mull mutation"],
        COL_EXEC,
    )
    add_box(
        slide, x2, y0 + Inches(3.45), bw, Inches(0.95),
        "9 Test selection",
        ["CLDI impact + coverage map", "→ tests per patch"],
        COL_EXEC,
    )
    add_box(
        slide, x2, y0 + Inches(4.50), bw, Inches(0.95),
        "10 Cross-branch replay",
        ["run 13.1 CR tests", "on 12.5 / mainline"],
        COL_EXEC,
    )

    # --- Signals ---
    add_box(
        slide, x3, y0, bw, Inches(1.05),
        "Results store",
        ["(repo, commit, config, test)", "→ outcome, coverage"],
        COL_SIG,
    )
    add_box(
        slide, x3, y0 + Inches(1.15), bw, Inches(1.15),
        "Gerrit vote",
        ["pass/fail, changed-line", "coverage, surviving mutants"],
        COL_SIG,
    )
    add_box(
        slide, x3, y0 + Inches(2.40), bw, Inches(0.95),
        "Dashboards",
        ["TU harness %, flake,", "escaped CRs"],
        COL_SIG,
    )
    add_box(
        slide, x3, y0 + Inches(3.45), bw, Inches(0.95),
        "Fix-gap ledger",
        ["Present / Gap / N/A", "per branch"],
        COL_SIG,
    )
    add_box(
        slide, x3, y0 + Inches(4.50), bw, Inches(0.95),
        "CLDI",
        ["impact, twins,", "Time Machine"],
        COL_SIG,
    )

    # Arrows between column midpoints
    mid_y = y0 + Inches(2.9)
    add_arrow(slide, x0 + bw + Inches(0.02), mid_y, x1 - Inches(0.02), mid_y)
    add_arrow(slide, x1 + bw + Inches(0.02), mid_y, x2 - Inches(0.02), mid_y)
    add_arrow(slide, x2 + bw + Inches(0.02), mid_y, x3 - Inches(0.02), mid_y)

    # Footer
    foot = slide.shapes.add_textbox(Inches(0.4), Inches(7.05), Inches(12.5), Inches(0.3))
    tf = foot.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = (
        "Source: Off-Target Unit Testing for the Whole Wi-Fi Stack §3 (Rahul Karanam · CLDI · v1.0) · "
        "on-prem · no code leaves the network"
    )
    set_run(run, size=9, bold=False, color=MUTED)

    prs.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
