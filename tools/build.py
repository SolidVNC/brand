"""Build all SolidVNC brand assets from the geometry in marks.py.

Usage: python tools/build.py
"""
import base64
import json
import shutil
import subprocess
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

from marks import FullMark, SmallMark, overlap_v

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "fonts/FamiljenGrotesk-Bold.ttf"
COLORS = json.loads((ROOT / "tokens/colors.json").read_text())
BRAND, STATES = COLORS["brand"], COLORS["states"]
FULL, SMALL = FullMark(), SmallMark()
MARK_COLORS = (BRAND["navy"], BRAND["white"], BRAND["coral"])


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


class Renderer:
    """Collects SVG to PNG jobs and renders them in one browser run."""

    def __init__(self):
        """Create an empty job list."""
        self.jobs = []

    def add(self, source, path, width, height=None):
        """Queue one PNG file.

        source: SVG text. path: output path. width, height: size in pixels.
        """
        path = ROOT / path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.jobs.append({"svg": base64.b64encode(source.encode()).decode(),
                          "path": str(path), "w": width, "h": height or width})
        return path

    def run(self):
        """Render all jobs with tools/render.js."""
        subprocess.run(["node", str(ROOT / "tools/render.js")], check=True,
                       input=json.dumps(self.jobs), text=True)


def write(path, text):
    """Write a text file below the repository root.

    path: relative path. text: file content.
    """
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def ico(path, frames):
    """Write a Windows .ico file.

    path: relative path. frames: list of PNG paths, one for each size.
    """
    images = [Image.open(f).convert("RGBA") for f in sorted(frames, key=lambda f: -Image.open(f).width)]
    images[0].save(ROOT / path, sizes=[i.size for i in images], append_images=images[1:])


def tile(shape, mark_size, body=None):
    """Return an app icon: the mark on a pale blue tile, in a 96-unit box.

    shape: SVG element of the tile, or "". mark_size: size of the mark.
    body: optional mark elements. The default is the color logo.
    """
    offset = (96 - mark_size) / 2
    return svg(shape + place(body or FULL.color(*MARK_COLORS), offset, offset, mark_size))


def build_logos(render):
    """Build the logo files.

    render: Renderer that receives the PNG jobs.
    """
    text, width = outlines("SolidVNC", 64)
    versions = {
        "color": (FULL.color(*MARK_COLORS), BRAND["navy"]),
        "color-on-dark": (FULL.color(BRAND["pale-blue"], BRAND["navy"], BRAND["coral-deep"]), BRAND["white"]),
        "black": (FULL.cutout("#000000"), "#000000"),
        "white": (FULL.cutout("#FFFFFF"), "#FFFFFF"),
    }
    total = 96 + 20 + width
    for name, (mark, ink) in versions.items():
        horizontal = svg(f'{mark}<path fill="{ink}" transform="translate(116 62)" d="{text}"/>', round(total + 1), 96)
        write(f"logo/mark/solidvnc-mark-{name}.svg", svg(mark))
        write(f"logo/horizontal/solidvnc-horizontal-{name}.svg", horizontal)
        render.add(svg(mark), f"logo/mark/solidvnc-mark-{name}.png", 1024)
        render.add(horizontal, f"logo/horizontal/solidvnc-horizontal-{name}.png", round((total + 1) * 6), 576)


def build_app_icons(render):
    """Build the app icons and return the jobs that need the PNG files.

    render: Renderer that receives the PNG jobs.
    """
    pale = BRAND["pale-blue"]
    rounded = tile(f'<rect width="96" height="96" rx="20" fill="{pale}"/>', 66)
    square = tile(f'<rect width="96" height="96" fill="{pale}"/>', 62)
    # The macOS tile fills 824 of 1024 px, so the icon has a transparent margin.
    mac = tile(f'<rect x="9.375" y="9.375" width="77.25" height="77.25" rx="17.3" fill="{pale}"/>', 54)
    # Tiny icons have no tile. The small mark fills the full canvas.
    tiny = svg(SMALL.color(*MARK_COLORS))
    plated = tile(f'<rect width="96" height="96" rx="14" fill="{pale}"/>', 84, SMALL.color(*MARK_COLORS))

    win = [render.add(plated if s < 32 else rounded, f"app-icons/windows/png/solidvnc-{s}.png", s)
           for s in (16, 20, 24, 32, 40, 48, 64, 128, 256)]
    macs = {s: render.add(mac, f"app-icons/macos/png/solidvnc-{s}.png", s) for s in (16, 32, 64, 128, 256, 512, 1024)}
    for s in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        render.add(plated if s < 32 else rounded, f"app-icons/linux/hicolor/{s}x{s}/apps/solidvnc.png", s)
    write("app-icons/linux/hicolor/scalable/apps/solidvnc.svg", rounded)
    render.add(square, "app-icons/ios/solidvnc-1024.png", 1024)

    # Android adaptive icons use a 108 dp canvas. The mark stays in the 66 dp safe zone.
    layers = {"foreground": FULL.color(*MARK_COLORS), "monochrome": FULL.cutout("#000000")}
    for name, body in layers.items():
        layer = svg(place(body, 26.5, 26.5, 43))
        write(f"app-icons/android/ic_launcher_{name}.svg", layer)
        render.add(layer, f"app-icons/android/ic_launcher_{name}.png", 432)
    render.add(square, "app-icons/android/play-store-512.png", 512)

    write("app-icons/web/favicon.svg", tiny)
    fav = [render.add(tiny, f"app-icons/web/favicon-{s}.png", s) for s in (16, 32, 48)]
    render.add(square, "app-icons/web/apple-touch-icon.png", 180)
    for s in (192, 512):
        render.add(rounded, f"app-icons/web/icon-{s}.png", s)

    def finish():
        """Pack the rendered PNG files into .ico and .icns files."""
        ico("app-icons/windows/solidvnc.ico", win)
        ico("app-icons/web/favicon.ico", fav)
        images = {s: Image.open(p) for s, p in macs.items()}
        images[1024].save(ROOT / "app-icons/macos/solidvnc.icns", append_images=[images[s] for s in (32, 64, 128, 256, 512)])
    return finish


def build_social(render):
    """Build the profile picture for GitHub and other services.

    render: Renderer that receives the PNG jobs.
    """
    # Services crop the picture to a circle or a rounded square. The mark stays inside both.
    picture = tile(f'<rect width="96" height="96" fill="{BRAND["pale-blue"]}"/>', 66)
    render.add(picture, "social/profile-picture.png", 512)


def build_tray_icons(render):
    """Build the tray icons and return the job that packs the .ico files.

    render: Renderer that receives the PNG jobs.
    """
    one_color = {"ready": SMALL.outline, "connected": SMALL.cutout, "problem": SMALL.alert}
    packs = {}
    for state, c in STATES.items():
        for theme in ("light", "dark"):
            v = c["v"]
            color = svg(SMALL.color(c[theme], v, v), title=f"SolidVNC {state}")
            base = f"solidvnc-{state}-{theme}"
            frames = [render.add(color, f"tray/windows/png/{base}-{s}.png", s) for s in (16, 20, 24, 32, 40, 48, 64)]
            packs[f"tray/windows/{base}.ico"] = frames
            write(f"tray/linux/color/{base}.svg", color)
            for s in (22, 24, 48):
                render.add(color, f"tray/linux/color/png/{base}-{s}.png", s)
        mono = one_color[state]
        write(f"tray/linux/symbolic/solidvnc-{state}-symbolic.svg",
              svg(place(mono("#000000"), 0, 0, 16), 16, 16, f"SolidVNC {state}"))
        # AppKit treats a file name that ends in 'Template' as a template image.
        template = svg(mono("#000000"), title=f"SolidVNC {state}")
        name = f"SolidVNC{state.capitalize()}Template"
        write(f"tray/macos/{name}.svg", template)
        for scale, suffix in ((1, ""), (2, "@2x"), (3, "@3x")):
            render.add(template, f"tray/macos/{name}{suffix}.png", 16 * scale)
    return lambda: [ico(path, frames) for path, frames in packs.items()]


def disk_image(line, arrow=""):
    """Return the background for a macOS disk image, 680 x 440 units.

    line: the instruction below the logo. arrow: optional SVG path data.
    """
    w, h = 680, 440
    name, name_width = outlines("SolidVNC", 30)
    text, text_width = outlines(line, 19, 0)
    left = (w - 44 - 10 - name_width) / 2
    # The strokes are lighter than the tile of the app icon, so the icon stays visible.
    strokes = "".join(f'<path fill="{color}" d="{path}"/>' for color, path in
                      zip(("#F0F5FF", "#E9F1FF"), overlap_v(30, 130, 620, 520, 190, 14)))
    drawn = (f'<path d="{arrow}" fill="none" stroke="{BRAND["coral-deep"]}" stroke-width="7" '
             'stroke-linecap="round" stroke-linejoin="round"/>') if arrow else ""
    return svg(
        f'<rect width="{w}" height="{h}" fill="{BRAND["white"]}"/>{strokes}'
        + place(FULL.color(*MARK_COLORS), left, 26, 44)
        + f'<path fill="{BRAND["navy"]}" transform="translate({left + 54:g} 57)" d="{name}"/>'
        + f'<path fill="{BRAND["navy"]}" transform="translate({(w - text_width) / 2:g} 108)" d="{text}"/>'
        + drawn, w, h)


def build_installers(render):
    """Build the pictures for the macOS disk images and the macOS installer.

    render: Renderer that receives the PNG jobs.
    """
    pictures = {
        "client": disk_image("Drag both programs to Applications", "M405 232H461M441 212L461 232L441 252"),
        "server": disk_image("Open the installer to start"),
    }
    for name, picture in pictures.items():
        write(f"installers/macos/{name}.svg", picture)
        for scale, suffix in ((1, ""), (2, "@2x")):
            render.add(picture, f"installers/macos/{name}{suffix}.png", 680 * scale, 440 * scale)
    # The installer shows this in the bottom left corner, on its own background.
    render.add(tile(f'<rect width="96" height="96" rx="20" fill="{BRAND["pale-blue"]}"/>', 66),
               "installers/macos/installer.png", 128)


def build_css():
    """Write the color tokens as CSS custom properties."""
    lines = [f"  --solidvnc-{k}: {v};" for k, v in BRAND.items()]
    lines += [f"  --solidvnc-state-{s}-{t}: {v};" for s, c in STATES.items() for t, v in c.items()]
    write("tokens/colors.css", ":root {\n" + "\n".join(lines) + "\n}\n")


def main():
    """Delete the old output and build all assets."""
    for folder in ("logo", "app-icons", "social", "tray", "installers"):
        shutil.rmtree(ROOT / folder, ignore_errors=True)
    render = Renderer()
    build_logos(render)
    build_social(render)
    build_installers(render)
    finishers = [build_app_icons(render), build_tray_icons(render)]
    build_css()
    render.run()
    for finish in finishers:
        finish()
    print(f"Built {len(render.jobs)} PNG files.")


if __name__ == "__main__":
    main()
