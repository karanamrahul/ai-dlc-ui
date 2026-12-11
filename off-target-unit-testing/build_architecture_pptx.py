#!/usr/bin/env python3
"""Build Unit-Factory-Architecture.pptx from Hark-style slide screenshots.

Primary narrative lives in Unit-Factory-Explained.html (same UI as
Wi-Fi-Patch-QA-Explained). This PPT is the screenshot deck for reviews.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Unit-Factory-Architecture.pptx"
SHOTS = ROOT / "slides-export"

BG = RGBColor(0xF5, 0xF5, 0xF7)
INK = RGBColor(0x1D, 0x1D, 0x1F)
MUTED = RGBColor(0x63, 0x63, 0x66)

# Ordered visual slides (filename, optional caption shown tiny in footer)
SLIDES = [
    ("00-viewport.png", "Hero · live numbers"),
    ("02-idea.png", "Idea · board vs factory"),
    ("03-stack.png", "Stack · where each stage bites"),
    ("04-stages.png", "Three stages · Unit → SIL → HIL"),
    ("05-factory.png", "Factory · code + oracles"),
    ("06-live-srng.png", "Live · ath12k SRNG 5,021/0"),
    ("07-live-nss.png", "Live · NSS H2N/N2H 16,023/0"),
    ("08-sil.png", "Stage 2 SIL · gates fired −7.6%"),
    ("09-scenarios.png", "Scenario × stage matrix"),
    ("10-start.png", "Start · commands"),
]


def blank(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()
    return slide


def title_slide(prs):
    slide = blank(prs)
    # Dark hero panel
    panel = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.4), Inches(0.45), Inches(12.5), Inches(6.6),
    )
    panel.adjustments[0] = 0.04
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(0x16, 0x1F, 0x39)
    panel.line.fill.background()

    box = slide.shapes.add_textbox(Inches(0.9), Inches(1.4), Inches(8.5), Inches(4.5))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "For Rahul · QSDK 12.5 · Unit Factory"
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0xF5, 0xF5, 0xF7)
    r.font.name = "Calibri"

    p = tf.add_paragraph()
    p.space_before = Pt(18)
    r = p.add_run()
    r.text = "Off-target unit testing,\nexplained like the stack itself"
    r.font.size = Pt(36)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0xF5, 0xF5, 0xF7)
    r.font.name = "Calibri"

    p = tf.add_paragraph()
    p.space_before = Pt(16)
    r = p.add_run()
    r.text = (
        "Same UI language as Wi‑Fi Patch QA.\n"
        "Open Unit-Factory-Explained.html for the interactive deck.\n"
        "Slides that follow are live screenshots of that page."
    )
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(0xC8, 0xC8, 0xD0)
    r.font.name = "Calibri"

    call = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(9.0), Inches(1.6), Inches(3.5), Inches(2.8),
    )
    call.adjustments[0] = 0.08
    call.fill.solid()
    call.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    call.line.fill.background()
    ctf = call.text_frame
    ctf.word_wrap = True
    ctf.margin_left = Inches(0.18)
    ctf.margin_top = Inches(0.16)
    p = ctf.paragraphs[0]
    r = p.add_run()
    r.text = "Live on this machine"
    r.font.size = Pt(12)
    r.font.color.rgb = MUTED
    p = ctf.add_paragraph()
    p.space_before = Pt(10)
    r = p.add_run()
    r.text = "SRNG 5,021\nNSS 16,023\nSIL −7.6% WARN\nASan: 0 failures"
    r.font.size = Pt(18)
    r.font.bold = True
    r.font.color.rgb = INK


def add_shot_slide(prs, png: Path, caption: str):
    slide = blank(prs)
    # Fit image into slide with margins, preserve aspect
    sw, sh = prs.slide_width, prs.slide_height
    margin = Inches(0.28)
    max_w = sw - 2 * margin
    max_h = sh - Inches(0.42)

    # python-pptx doesn't read PNG size; assume ~2x retina from puppeteer
    # Use Pillow if available
    try:
        from PIL import Image
        with Image.open(png) as im:
            iw, ih = im.size
    except Exception:
        iw, ih = 2112, 1400

    # Convert px → inches at 192 dpi (deviceScaleFactor 2 @ 96dpi css)
    aspect = iw / ih
    max_aspect = max_w / max_h
    if aspect > max_aspect:
        w = max_w
        h = int(max_w / aspect)
    else:
        h = max_h
        w = int(max_h * aspect)

    left = int((sw - w) / 2)
    top = int((sh - h - Inches(0.28)) / 2)
    slide.shapes.add_picture(str(png), left, top, width=w, height=h)

    foot = slide.shapes.add_textbox(Inches(0.35), sh - Inches(0.32), Inches(12.5), Inches(0.28))
    p = foot.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = f"{caption}  ·  Unit-Factory-Explained.html  ·  Hark UI"
    r.font.size = Pt(10)
    r.font.color.rgb = MUTED
    r.font.name = "Calibri"


def main():
    missing = [n for n, _ in SLIDES if not (SHOTS / n).exists()]
    if missing:
        raise SystemExit(f"Missing screenshots: {missing}. Run capture first.")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    title_slide(prs)
    for name, caption in SLIDES:
        add_shot_slide(prs, SHOTS / name, caption)
    prs.save(OUT)
    print("wrote", OUT, "slides=", len(prs.slides))


if __name__ == "__main__":
    main()
