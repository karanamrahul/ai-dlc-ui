#!/usr/bin/env python3
"""Optional Hark visual PPT from Unit-Factory-Explained.html screenshots.

Does NOT touch Unit-Factory-Architecture.pptx (the clear 6-slide deck).
Writes: Unit-Factory-Hark-Visual.pptx
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Unit-Factory-Hark-Visual.pptx"
SHOTS = ROOT / "slides-export"

BG = RGBColor(0xF5, 0xF5, 0xF7)
INK = RGBColor(0x1D, 0x1D, 0x1F)
MUTED = RGBColor(0x63, 0x63, 0x66)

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
    panel = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.4), Inches(0.45), Inches(12.5), Inches(6.6),
    )
    panel.adjustments[0] = 0.04
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(0x16, 0x1F, 0x39)
    panel.line.fill.background()

    box = slide.shapes.add_textbox(Inches(0.9), Inches(1.5), Inches(8.2), Inches(4.2))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "Optional visual twin · Hark UI"
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0xF5, 0xF5, 0xF7)

    p = tf.add_paragraph()
    p.space_before = Pt(16)
    r = p.add_run()
    r.text = "Unit Factory — Hark visual deck"
    r.font.size = Pt(34)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0xF5, 0xF5, 0xF7)

    p = tf.add_paragraph()
    p.space_before = Pt(14)
    r = p.add_run()
    r.text = (
        "Screenshots of Unit-Factory-Explained.html.\n"
        "Clear architecture PPT stays separate:\n"
        "Unit-Factory-Architecture.pptx (6 slides)."
    )
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(0xC8, 0xC8, 0xD0)


def add_shot(prs, png: Path, caption: str):
    slide = blank(prs)
    sw, sh = prs.slide_width, prs.slide_height
    margin = Inches(0.28)
    max_w = sw - 2 * margin
    max_h = sh - Inches(0.42)
    try:
        from PIL import Image
        with Image.open(png) as im:
            iw, ih = im.size
    except Exception:
        iw, ih = 2112, 1400
    aspect = iw / ih
    if aspect > (max_w / max_h):
        w, h = max_w, int(max_w / aspect)
    else:
        h, w = max_h, int(max_h * aspect)
    left = int((sw - w) / 2)
    top = int((sh - h - Inches(0.28)) / 2)
    slide.shapes.add_picture(str(png), left, top, width=w, height=h)
    foot = slide.shapes.add_textbox(Inches(0.35), sh - Inches(0.32), Inches(12.5), Inches(0.28))
    r = foot.text_frame.paragraphs[0].add_run()
    r.text = f"{caption}  ·  optional Hark visual  ·  clear PPT untouched"
    r.font.size = Pt(10)
    r.font.color.rgb = MUTED


def main():
    missing = [n for n, _ in SLIDES if not (SHOTS / n).exists()]
    if missing:
        raise SystemExit(f"Missing screenshots {missing}; run: node capture_slides.js")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    title_slide(prs)
    for name, caption in SLIDES:
        add_shot(prs, SHOTS / name, caption)
    prs.save(OUT)
    print("wrote", OUT, "slides=", len(prs.slides))
    print("clear deck untouched:", ROOT / "Unit-Factory-Architecture.pptx")


if __name__ == "__main__":
    main()
