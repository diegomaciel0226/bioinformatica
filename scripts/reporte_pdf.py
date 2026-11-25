"""Genera los PDF del curso desde texto y figuras observadas."""
import argparse
from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer

FONTS = Path("/usr/share/fonts/truetype/dejavu")
for font, name in (("DejaVuSans.ttf", "Sans"), ("DejaVuSans-Bold.ttf", "Sans-Bold"),
                   ("DejaVuSansMono.ttf", "Mono")):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / font)))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold")

styles = {
    "title": ParagraphStyle("Título", fontName="Sans-Bold", fontSize=23, leading=27,
                            textColor=colors.HexColor("#172d3f"), spaceAfter=13),
    "heading": ParagraphStyle("Sección", fontName="Sans-Bold", fontSize=13, leading=16,
                              textColor=colors.HexColor("#17677b"), spaceBefore=11,
                              spaceAfter=6, keepWithNext=True),
    "body": ParagraphStyle("Cuerpo", fontName="Sans", fontSize=10, leading=14,
                           textColor=colors.HexColor("#243340"), spaceAfter=6),
    "caption": ParagraphStyle("Pie", fontName="Sans", fontSize=8.5, leading=12,
                              textColor=colors.HexColor("#435866"), spaceBefore=4, spaceAfter=10),
}


def markup(text):
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"`([^`]+)`", r'<font name="Mono">\1</font>', text)


def footer(canvas, doc):
    width, _ = doc.pagesize
    canvas.setStrokeColor(colors.HexColor("#b4c5cb"))
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)
    canvas.setFillColor(colors.HexColor("#435866"))
    canvas.setFont("Sans", 8)
    canvas.drawString(18 * mm, 10 * mm, "Programación Bioinformática")
    canvas.drawRightString(width - 18 * mm, 10 * mm, str(doc.page))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("texto", type=Path)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--figure", action="append", default=[], metavar="PIE=IMAGEN")
    args = parser.parse_args()
    story = []
    for line in args.texto.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            story.append(Paragraph(markup(line[2:]), styles["title"]))
        elif line.startswith("## "):
            story.append(Paragraph(markup(line[3:]), styles["heading"]))
        elif line.startswith("- "):
            story.append(Paragraph("• " + markup(line[2:]), styles["body"]))
        elif line.strip():
            story.append(Paragraph(markup(line), styles["body"]))
    for entry in args.figure:
        caption, filename = entry.split("=", 1)
        figure = Image(filename)
        scale = min(175 * mm / figure.imageWidth, 145 * mm / figure.imageHeight)
        figure.drawWidth = figure.imageWidth * scale
        figure.drawHeight = figure.imageHeight * scale
        figure.hAlign = "CENTER"
        story.extend((Spacer(1, 4 * mm), figure, Paragraph(markup(caption), styles["caption"])))
    args.pdf.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(str(args.pdf), leftMargin=18 * mm, rightMargin=18 * mm,
                                 topMargin=16 * mm, bottomMargin=21 * mm,
                                 title=next(line[2:] for line in args.texto.read_text().splitlines()
                                            if line.startswith("# ")))
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"{args.pdf}: {args.pdf.stat().st_size} bytes")


if __name__ == "__main__":
    main()
