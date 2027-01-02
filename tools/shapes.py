"""SVG documents, positions and text. The pictures of the brand use these."""
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT = Path(__file__).resolve().parent.parent / "fonts/FamiljenGrotesk-Bold.ttf"


def svg(body, w=96, h=96, title="SolidVNC"):
    """Wrap SVG elements in a document.

    body: SVG elements. w, h: view box size. title: accessible name.
    """
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" '
            f'width="{w:g}" height="{h:g}" role="img"><title>{title}</title>{body}</svg>\n')


def place(body, x, y, size):
    """Move and scale a 96-unit mark.

    body: SVG elements. x, y: new top left corner. size: new size in units.
    """
    return f'<g transform="translate({x:g} {y:g}) scale({size / 96:g})">{body}</g>'


def outlines(text, size, tracking=-0.03):
    """Return a text as outlines in the brand font, and its width.

    text: the text. size: font size in units. tracking: letter spacing in em.
    """
    font = TTFont(FONT)
    scale = size / font["head"].unitsPerEm
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb.Font(hb.Face(FONT.read_bytes())), buf)
    glyphs, order, x, out = font.getGlyphSet(), font.getGlyphOrder(), 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (scale, 0, 0, -scale, x, 0)))
        out.append(pen.getCommands())
        x += pos.x_advance * scale + tracking * size
    return "".join(out), x - tracking * size
