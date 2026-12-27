"""Geometry of the SolidVNC marks. All shapes use a 96 x 96 unit grid."""
from dataclasses import dataclass


def _path(points):
    """Return SVG path data for a closed polygon.

    points: list of (x, y) tuples.
    """
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + "Z"


def _round_rect(x, y, w, h, r):
    """Return SVG path data for a rectangle with rounded corners.

    x, y: top left corner. w, h: size. r: corner radius.
    """
    return (f"M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}"
            f"A{r} {r} 0 0 1 {x + w - r} {y + h}H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}"
            f"V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z")


def overlap_v(x, y, w, h, stroke, gap):
    """Return the left and right strokes of the V as SVG path data.

    x, y, w, h: box that contains the V. stroke: stroke width, measured
    horizontally. gap: horizontal space between the two strokes.
    """
    foot = x + w / 2 - stroke / 2
    right = [(x + w - stroke, y), (x + w, y), (foot + stroke, y + h), (foot, y + h)]
    # The left stroke stops one gap before the inner edge of the right stroke.
    slope_right = (foot - (x + w - stroke)) / h
    slope_left = (foot - x) / h
    edge = x + w - stroke - gap
    y1 = y + (edge - (x + stroke)) / (slope_left - slope_right)
    y2 = y + (edge - x) / (slope_left - slope_right)
    left = [(x, y), (x + stroke, y), (edge + slope_right * (y1 - y), y1)]
    if y2 <= y + h:
        left.append((edge + slope_right * (y2 - y), y2))
    else:
        left += [(edge + slope_right * h, y + h), (foot, y + h)]
    return _path(left), _path(right)


@dataclass(frozen=True)
class Mark:
    """Base mark: a monitor with a V. Subclasses set the geometry.

    screen, corner: screen box and corner radius. stand: stand box.
    v: arguments for overlap_v.
    """
    screen: tuple = ()
    corner: float = 0
    stand: tuple = ()
    v: tuple = ()

    def body(self):
        """Return path data for the screen and the stand."""
        return _round_rect(*self.screen, self.corner) + _round_rect(*self.stand, 0.01)

    def color(self, screen, left, right):
        """Return SVG elements for the color mark.

        screen, left, right: fill colors of the screen and the two strokes.
        """
        a, b = overlap_v(*self.v)
        return f'<path fill="{screen}" d="{self.body()}"/><path fill="{left}" d="{a}"/><path fill="{right}" d="{b}"/>'

    def cutout(self, fill):
        """Return a one-color mark. The V is a transparent hole.

        fill: color of the mark.
        """
        a, b = overlap_v(*self.v)
        return f'<path fill="{fill}" fill-rule="evenodd" d="{self.body()}{a}{b}"/>'


@dataclass(frozen=True)
class FullMark(Mark):
    """Logo for sizes of 32 px and larger."""
    screen: tuple = (2, 5, 92, 70)
    corner: float = 8
    stand: tuple = (24, 81, 48, 10)
    v: tuple = (18, 15, 60, 50, 19, 4)


@dataclass(frozen=True)
class SmallMark(Mark):
    """Logo for the tray. The edges align with the pixels of a 16 px icon."""
    screen: tuple = (0, 6, 96, 66)
    corner: float = 12
    stand: tuple = (24, 78, 48, 12)
    v: tuple = (15, 15, 66, 48, 21, 5)

    def outline(self, fill):
        """Return the one-color 'ready' icon: an outlined screen with a V.

        fill: color of the mark.
        """
        x, y, w, h = self.screen
        a, b = overlap_v(18, 18, 60, 42, 20, 5)
        frame = self.body() + _round_rect(x + 6, y + 6, w - 12, h - 12, 3)
        return f'<path fill="{fill}" fill-rule="evenodd" d="{frame}{a}{b}"/>'

    def alert(self, fill):
        """Return the one-color 'problem' icon: a screen with a '!' hole.

        fill: color of the mark.
        """
        return f'<path fill="{fill}" fill-rule="evenodd" d="{self.body()}M42 18H54V42H42ZM42 48H54V60H42Z"/>'
