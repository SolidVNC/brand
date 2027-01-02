"""The social images: the picture that a service shows for a link to a repository."""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from marks import FullMark, _round_rect, overlap_v
from shapes import outlines, place, svg

COLORS = json.loads((Path(__file__).resolve().parent.parent / "tokens/colors.json").read_text())
BRAND, STATES = COLORS["brand"], COLORS["states"]
NAVY, PALE, CORAL, WHITE = (BRAND[name] for name in ("navy", "pale-blue", "coral", "white"))
FULL = FullMark()

WIDTH, HEIGHT, MARGIN = 1280, 640, 88
CENTER = (930, 320)  # The middle of the drawing.


def box(x, y, w, h, r, fill):
    """Return a rectangle with rounded corners.

    x, y: top left corner. w, h: size. r: corner radius. fill: color.
    """
    return f'<path fill="{fill}" d="{_round_rect(x, y, w, h, r)}"/>'


def text(line, x, y, size, fill=NAVY, center=False, tracking=-0.02):
    """Return one line of text as outlines.

    line: the text. x, y: start of the baseline, or its middle if center is
    true. size: font size. fill: color. tracking: letter spacing in em.
    """
    path, width = outlines(line, size, tracking)
    return f'<path fill="{fill}" transform="translate({x - width / 2 if center else x:.2f} {y})" d="{path}"/>'


def mark(x, y, size, screen=NAVY, left=WHITE, right=CORAL):
    """Return the logo with its middle at a point.

    x, y: the middle. size: width of the 96 unit grid. screen, left, right: colors.
    """
    return place(FULL.color(screen, left, right), x - size / 2, y - size / 2, size)


def letter(x, y, w, h, stroke, gap, left=WHITE, right=CORAL):
    """Return the V without a screen. A color of None hides that stroke.

    x, y, w, h, stroke, gap: refer to overlap_v. left, right: colors.
    """
    paths = zip(overlap_v(x, y, w, h, stroke, gap), (left, right))
    return "".join(f'<path fill="{fill}" d="{path}"/>' for path, fill in paths if fill)


def pointer(x, y, scale, fill):
    """Return a mouse pointer with a pale border.

    x, y: the point of the arrow. scale: size factor. fill: color.
    """
    return (f'<path transform="translate({x} {y}) scale({scale})" fill="{fill}" stroke="{PALE}" stroke-width="5" '
            f'stroke-linejoin="round" paint-order="stroke" d="M0 0V46L12 35L20 53L30 49L22 31H38Z"/>')


def tag_row(tags, x, y, size=25, height=46, pad=18, gap=12):
    """Return the topics of a repository as a row of labels.

    tags: the topics. x, y: top left corner. size: font size. height: height
    of a label. pad: space at the two sides of the text. gap: space between labels.
    """
    row = ""
    for tag in tags:
        path, width = outlines(tag, size, 0)
        row += (box(x, y, width + 2 * pad, height, height / 2, WHITE)
                + f'<path fill="{NAVY}" transform="translate({x + pad:.2f} {y + height / 2 + size * 0.3:.2f})" d="{path}"/>')
        x += width + 2 * pad + gap
    return row


@dataclass(frozen=True)
class SocialCard:
    """Base image: text at the left and a drawing at the right.

    title: name of the part. lines: the description, one string for each line.
    tags: some of the topics of the repository on GitHub.
    Subclasses draw the picture in art().
    """
    title: str = ""
    lines: tuple = ()
    tags: tuple = ()
    baseline: ClassVar[int] = 342  # Of the title. The description is below it.

    def art(self):
        """Return the SVG elements of the drawing."""
        return mark(*CENTER, 520)

    def heading(self):
        """Return the logo and the name of the part."""
        name, _ = outlines("SolidVNC", 46)
        return (place(FULL.color(NAVY, WHITE, CORAL), MARGIN, 84, 64)
                + f'<path fill="{NAVY}" transform="translate({MARGIN + 80} 130)" d="{name}"/>'
                + text(self.title, MARGIN - 5, self.baseline, 136, tracking=-0.035))

    def svg(self):
        """Return the complete image."""
        body = "".join(text(line, MARGIN, self.baseline + 74 + 50 * i, 38, tracking=-0.01)
                       for i, line in enumerate(self.lines))
        return svg(box(0, 0, WIDTH, HEIGHT, 0, PALE) + self.art() + self.heading() + body
                   + tag_row(self.tags, MARGIN, self.baseline + 160), WIDTH, HEIGHT,
                   f"SolidVNC {self.title}".strip())


class ClientCard(SocialCard):
    """The other computer is on the screen of this one."""

    def art(self):
        """Return a large screen with a second computer and a pointer in it."""
        x, y = CENTER
        return (place(f'<path fill="{NAVY}" d="{FULL.body()}"/>', x - 270, y - 260, 540)
                + mark(x, y - 30, 300, PALE, NAVY, BRAND["coral-deep"]) + pointer(x + 118, y + 52, 1.9, CORAL))


class ServerCard(SocialCard):
    """A shared computer: red, as its tray icon, and with two users."""

    def art(self):
        """Return a red screen with the pointers of two users."""
        x, y = CENTER
        return (mark(x, y, 520, STATES["connected"]["light"], WHITE, WHITE)
                + pointer(x - 168, y + 20, 2, NAVY) + pointer(x + 122, y - 40, 2, CORAL))


class AppCard(SocialCard):
    """A telephone in front of a tablet."""

    def art(self):
        """Return a tablet, and a telephone in front of it."""
        return (box(700, 128, 500, 360, 34, NAVY) + letter(800, 196, 300, 224, 92, 20)
                + box(660, 212, 208, 372, 44, PALE) + box(674, 226, 180, 344, 32, NAVY)
                + letter(704, 340, 120, 100, 38, 8) + box(734, 544, 60, 8, 4, PALE))


class CoreCard(SocialCard):
    """The V itself, which is in all of the other parts."""

    def art(self):
        """Return a large V."""
        return letter(670, 96, 530, 448, 168, 36, NAVY, CORAL)


class GatewayCard(SocialCard):
    """Each of the two computers has one stroke of the V."""

    def art(self):
        """Return two computers and the dots between them."""
        def computer(x, left, right):
            """Return a computer. x: left edge. left, right: colors of the strokes."""
            return (box(x, 198, 214, 188, 20, NAVY) + box(x + 53, 403, 108, 24, 0.01, NAVY)
                    + letter(x + 25 + (17 if left else -17), 230, 164, 124, 53, 12, left, right))

        line = "".join(f'<circle cx="{942 + 20 * i}" cy="292" r="6" fill="{CORAL}"/>' for i in (-1, 0, 1))
        return computer(686, WHITE, None) + computer(984, None, CORAL) + line


class SupportCard(SocialCard):
    """Somebody tells the code of a computer."""

    def art(self):
        """Return a computer with a code in a speech bubble."""
        bubble = (box(690, 84, 500, 132, 30, CORAL) + f'<path fill="{CORAL}" d="M880 206H960L880 262Z"/>')
        return mark(930, 410, 330) + bubble + text("482-915-306", 940, 174, 74, NAVY, True)


class BrandCard(SocialCard):
    """The three states of the tray icon, above the colors."""

    def art(self):
        """Return the state icons and the color samples."""
        icons = "".join(mark(742 + 188 * i, 232, 164, state["light"], WHITE, WHITE)
                        for i, state in enumerate(STATES.values()))
        colors = (NAVY, WHITE, CORAL, BRAND["coral-deep"])
        return icons + "".join(box(664 + 136 * i, 376, 124, 124, 20, color) for i, color in enumerate(colors))


class WebsiteCard(SocialCard):
    """The logo in a browser window."""

    def art(self):
        """Return a browser window with the logo."""
        dots = "".join(f'<circle cx="{702 + 28 * i}" cy="150" r="8" fill="{PALE}"/>' for i in range(3))
        return (box(660, 110, 540, 420, 28, NAVY) + dots + box(800, 130, 368, 40, 20, PALE)
                + text("solidvnc.github.io", 984, 158, 25, NAVY, True, 0) + box(676, 190, 508, 324, 16, WHITE)
                + mark(930, 354, 250))


class OrganizationCard(SocialCard):
    """The logo only. The name takes the place of the title."""

    baseline = 300

    def heading(self):
        """Return the name at the size of a title."""
        return text("SolidVNC", MARGIN - 5, self.baseline, 136, tracking=-0.035)


CARDS = {
    "client": ClientCard("Client", ("See and control a different", "computer from your own"),
            ("vnc", "rdp", "citrix", "retrocomputing", "cpp")),
    "server": ServerCard("Server", ("Share your Windows,", "macOS or Linux computer"),
            ("vnc-server", "screen-sharing", "cpp")),
    "app": AppCard("App", ("Your computers on iPhone,", "iPad and Android"),
            ("ios", "android", "swift", "kotlin")),
    "core": CoreCard("Core", ("The shared engine for", "VNC, RDP and Citrix"),
            ("cpp", "library", "protocol", "rfb")),
    "gateway": GatewayCard("Gateway", ("Connect two computers", "with a short code"),
            ("nat-traversal", "stun", "self-hosted", "go")),
    "support": SupportCard("Support", ("Get help from a person", "whom you trust"),
            ("remote-support", "remote-desktop")),
    "brand": BrandCard("Brand", ("The logo, colors", "and icons"),
            ("logo", "icons", "design-tokens")),
    "solidvnc.github.io": WebsiteCard("Website", ("The source of", "solidvnc.github.io"),
            ("website", "github-pages")),
    ".github": OrganizationCard("", ("A remote desktop for", "old and new computers"),
            ("github-actions", "organization-profile")),
}
