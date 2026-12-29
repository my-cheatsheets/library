"""The sheet's drawings: one per shape, each with its lengths labelled.

Every drawing is 240 wide, with lengths labelled by the same letters as the
formula. Heights are dashed and marked with a right angle where they meet the
base. The backgrounds are transparent, so the colours are mid-tones that read
on a light or a dark screen.

    python3 drawings.py out-dir   # writes each drawing as an .svg, to look at
"""

import sys
from math import cos, sin, radians, hypot
from pathlib import Path

from glyphs import label

W = 240

# The colours, which a style can change.
STYLES = {
    # Transparent background, mid-tone colours that read in a light or dark theme.
    "mid-tone": {"line": "#3b7dd8", "fill": "#3b7dd8", "fill_opacity": 0.16, "face_opacity": 0.32,
                 "mark": "#e8590c", "card": None},
    # Dark lines on a white card, as on paper.
    "card": {"line": "#1f2933", "fill": "#d6e6fa", "fill_opacity": 1, "face_opacity": 1,
             "face": "#a9cbf2", "mark": "#d0342c", "card": "#ffffff"},
    # One mid grey, no fill: plain, like a textbook's line drawing.
    "grey": {"line": "#8c8c8c", "fill": "#8c8c8c", "fill_opacity": 0, "face_opacity": 0.2,
             "mark": "#8c8c8c", "card": None},
}

LINE = 2.4    # outlines
THIN = 1.6    # dimension lines, hidden edges
DASH = "5 4"


class Drawing:
    def __init__(self, style, h):
        self.s = STYLES[style]
        self.h = h
        self.parts = []

    # Shapes ---------------------------------------------------------------
    def _fill(self, face=False):
        s = self.s
        colour = s.get("face", s["fill"]) if face else s["fill"]
        op = s["face_opacity"] if face else s["fill_opacity"]
        if op == 0:
            return "fill='none'"
        return f"fill='{colour}'" + (f" fill-opacity='{op}'" if op < 1 else "")

    def poly(self, pts, fill=True, face=False, stroke=True):
        p = " ".join(f"{x:g},{y:g}" for x, y in pts)
        f = self._fill(face) if fill else "fill='none'"
        st = f" stroke='{self.s['line']}' stroke-width='{LINE}' stroke-linejoin='round'" if stroke else ""
        self.parts.append(f"<polygon points='{p}' {f}{st}/>")

    def path(self, d, fill=True, face=False, stroke=True, dashed=False, width=None, colour=None, rule=None):
        f = self._fill(face) if fill else "fill='none'"
        st = ""
        if stroke:
            st = (f" stroke='{colour or self.s['line']}' stroke-width='{width or LINE}'"
                  " stroke-linejoin='round' stroke-linecap='round'")
            if dashed:
                st += f" stroke-dasharray='{DASH}'"
        r = f" fill-rule='{rule}'" if rule else ""
        self.parts.append(f"<path d='{d}' {f}{st}{r}/>")

    def ellipse(self, cx, cy, rx, ry, fill=True):
        f = self._fill() if fill else "fill='none'"
        self.parts.append(f"<ellipse cx='{cx:g}' cy='{cy:g}' rx='{rx:g}' ry='{ry:g}' {f} "
                          f"stroke='{self.s['line']}' stroke-width='{LINE}'/>")

    def edge(self, a, b, hidden=False):
        """An edge of a solid. Hidden edges are thin and dashed."""
        if hidden:
            self.parts.append(f"<line x1='{a[0]:g}' y1='{a[1]:g}' x2='{b[0]:g}' y2='{b[1]:g}' "
                              f"stroke='{self.s['line']}' stroke-width='{THIN}' stroke-dasharray='{DASH}'/>")
        else:
            self.parts.append(f"<line x1='{a[0]:g}' y1='{a[1]:g}' x2='{b[0]:g}' y2='{b[1]:g}' "
                              f"stroke='{self.s['line']}' stroke-width='{LINE}' stroke-linecap='round'/>")

    def half_ellipse(self, cx, cy, rx, ry, front=True):
        """The front (lower) half of an ellipse, solid, or the back (upper) half, dashed."""
        sweep = 0 if front else 1
        d = f"M{cx - rx:g},{cy:g} A{rx:g},{ry:g} 0 0 {sweep} {cx + rx:g},{cy:g}"
        if front:
            self.path(d, fill=False)
        else:
            self.path(d, fill=False, dashed=True, width=THIN)

    # Marks ----------------------------------------------------------------
    def mark_line(self, a, b, dashed=False):
        """A length that's measured: a radius, a height, a diagonal."""
        d = f" stroke-dasharray='{DASH}'" if dashed else ""
        self.parts.append(f"<line x1='{a[0]:g}' y1='{a[1]:g}' x2='{b[0]:g}' y2='{b[1]:g}' "
                          f"stroke='{self.s['mark']}' stroke-width='{THIN + 0.2}' stroke-linecap='round'{d}/>")

    def dot(self, p, r=2.8):
        self.parts.append(f"<circle cx='{p[0]:g}' cy='{p[1]:g}' r='{r}' fill='{self.s['mark']}'/>")

    def right_angle(self, corner, u, v, size=9):
        """A small square in the corner between unit directions u and v."""
        x, y = corner
        a = (x + u[0] * size, y + u[1] * size)
        b = (x + (u[0] + v[0]) * size, y + (u[1] + v[1]) * size)
        c = (x + v[0] * size, y + v[1] * size)
        self.parts.append(f"<polyline points='{a[0]:g},{a[1]:g} {b[0]:g},{b[1]:g} {c[0]:g},{c[1]:g}' "
                          f"fill='none' stroke='{self.s['mark']}' stroke-width='{THIN}'/>")

    def angle(self, corner, a1, a2, r=24):
        """An arc for the angle at corner, from direction a1 to a2 in degrees (anticlockwise on screen)."""
        x, y = corner
        p1 = (x + r * cos(radians(a1)), y - r * sin(radians(a1)))
        p2 = (x + r * cos(radians(a2)), y - r * sin(radians(a2)))
        large = 1 if (a2 - a1) % 360 > 180 else 0
        self.parts.append(f"<path d='M{p1[0]:.2f},{p1[1]:.2f} A{r},{r} 0 {large} 0 {p2[0]:.2f},{p2[1]:.2f}' "
                          f"fill='none' stroke='{self.s['mark']}' stroke-width='{THIN + 0.2}'/>")

    def text(self, t, x, y):
        self.parts.append(label(t, x, y, self.s["mark"]))

    def side(self, a, b, t, off=13, toward=None):
        """Labels the side from a to b, off its middle, away from the point toward (the shape's centre)."""
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        if toward is not None and (nx * (toward[0] - mx) + ny * (toward[1] - my)) > 0:
            nx, ny = -nx, -ny
        self.text(t, mx + nx * off, my + ny * off)

    def svg(self):
        s = self.s
        body = "".join(self.parts)
        if s["card"]:
            # Shrink the drawing a little, so labels near the edge stay inside the card.
            k = 0.88
            body = (f"<rect x='1' y='1' width='{W - 2}' height='{self.h - 2}' rx='10' fill='{s['card']}' "
                    f"stroke='#c8ccd2' stroke-width='1.5'/>"
                    f"<g transform='translate({W * (1 - k) / 2:g} {self.h * (1 - k) / 2:g}) scale({k})'>{body}</g>")
        return (f"<svg viewBox='0 0 {W} {self.h}' xmlns='http://www.w3.org/2000/svg' width='{W}' height='{self.h}'>"
                + body + "</svg>")


# Flat shapes --------------------------------------------------------------

def square(st):
    d = Drawing(st, 170)
    d.poly([(60, 25), (180, 25), (180, 145), (60, 145)])
    d.right_angle((60, 145), (1, 0), (0, -1))
    d.text("s", 120, 160)
    d.text("s", 45, 85)
    return d.svg()


def rectangle(st):
    d = Drawing(st, 160)
    d.poly([(35, 30), (195, 30), (195, 125), (35, 125)])
    d.right_angle((35, 125), (1, 0), (0, -1))
    d.text("l", 115, 141)
    d.text("w", 212, 78)
    return d.svg()


def triangle(st):
    d = Drawing(st, 170)
    A, B, C = (25, 140), (200, 140), (145, 25)
    d.poly([A, B, C])
    foot = (C[0], B[1])
    d.mark_line(C, foot, dashed=True)
    d.right_angle(foot, (-1, 0), (0, -1))
    d.text("h", C[0] + 11, 95)
    d.text("b", 112, 156)
    cen = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    d.side(B, C, "a", toward=cen)
    d.side(A, C, "c", toward=cen)
    return d.svg()


def heron(st):
    d = Drawing(st, 165)
    A, B, C = (25, 135), (205, 135), (80, 30)
    d.poly([A, B, C])
    cen = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    d.side(A, B, "b", toward=cen)
    d.side(B, C, "a", toward=cen)
    d.side(A, C, "c", toward=cen)
    return d.svg()


def sine_area(st):
    d = Drawing(st, 165)
    C, B, A = (30, 135), (210, 135), (95, 30)
    d.poly([C, B, A])
    # The angle C, between sides a (C to A) and b (C to B).
    ang = (A[1] - C[1]) * -1, A[0] - C[0]
    from math import atan2, degrees
    up = degrees(atan2(C[1] - A[1], A[0] - C[0]))
    d.angle(C, 0, up, r=26)
    d.text("C", 66, 120)
    cen = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    d.side(C, B, "b", toward=cen)
    d.side(C, A, "a", toward=cen)
    return d.svg()


def parallelogram(st):
    d = Drawing(st, 165)
    pts = [(25, 135), (165, 135), (215, 35), (75, 35)]
    d.poly(pts)
    foot = (75, 135)
    d.mark_line((75, 35), foot, dashed=True)
    d.right_angle(foot, (1, 0), (0, -1))
    d.text("h", 87, 88)
    d.text("b", 95, 151)
    d.side(pts[1], pts[2], "a", toward=(120, 85))
    return d.svg()


def trapezium(st):
    d = Drawing(st, 165)
    pts = [(20, 135), (220, 135), (165, 40), (70, 40)]
    d.poly(pts)
    foot = (70, 135)
    d.mark_line((70, 40), foot, dashed=True)
    d.right_angle(foot, (1, 0), (0, -1))
    d.text("h", 82, 90)
    d.text("b", 120, 151)
    d.text("a", 117, 25)
    return d.svg()


def rhombus(st):
    d = Drawing(st, 170)
    T, R, B, L = (120, 12), (195, 85), (120, 158), (45, 85)
    d.poly([T, R, B, L])
    d.mark_line(L, R, dashed=True)
    d.mark_line(T, B, dashed=True)
    d.right_angle((120, 85), (1, 0), (0, -1), size=8)
    d.text("d1", 80, 97)
    d.text("d2", 133, 122)
    d.side(T, R, "s", toward=(120, 85))
    return d.svg()


def kite(st):
    d = Drawing(st, 170)
    T, R, B, L = (120, 15), (198, 62), (120, 160), (42, 62)
    d.poly([T, R, B, L])
    d.mark_line(L, R, dashed=True)
    d.mark_line(T, B, dashed=True)
    d.right_angle((120, 62), (1, 0), (0, 1), size=8)
    d.text("d1", 78, 76)
    d.text("d2", 104, 120)
    d.side(T, R, "a", toward=(120, 80))
    d.side(R, B, "b", toward=(120, 80))
    return d.svg()


def circle(st):
    d = Drawing(st, 170)
    c, r = (120, 85), 70
    d.ellipse(c[0], c[1], r, r)
    d.mark_line((c[0] - r, c[1]), (c[0] + r, c[1]), dashed=True)
    p = (c[0] + r * cos(radians(50)), c[1] - r * sin(radians(50)))
    d.mark_line(c, p)
    d.dot(c)
    d.text("r", 131, 50)
    d.text("d", 85, 100)
    return d.svg()


def semicircle(st):
    d = Drawing(st, 140)
    c, r = (120, 120), 95
    d.path(f"M{c[0] - r},{c[1]} A{r},{r} 0 0 1 {c[0] + r},{c[1]} Z")
    p = (c[0] + r * cos(radians(45)), c[1] - r * sin(radians(45)))
    d.mark_line(c, p)
    d.dot(c)
    d.text("r", 140, 70)
    return d.svg()


def sector(st):
    d = Drawing(st, 165)
    c, r, a = (55, 145), 150, 62
    p0 = (c[0] + r, c[1])
    p1 = (c[0] + r * cos(radians(a)), c[1] - r * sin(radians(a)))
    d.path(f"M{c[0]},{c[1]} L{p0[0]:g},{p0[1]:g} A{r},{r} 0 0 0 {p1[0]:.2f},{p1[1]:.2f} Z")
    d.angle(c, 0, a, r=28)
    d.text("θ", c[0] + 42, c[1] - 22)
    d.text("r", 130, 159)
    d.side(c, p1, "r", toward=(130, 100))
    return d.svg()


def ellipse(st):
    d = Drawing(st, 150)
    c, a, b = (120, 75), 100, 60
    d.ellipse(c[0], c[1], a, b)
    d.mark_line(c, (c[0] + a, c[1]))
    d.mark_line(c, (c[0], c[1] - b))
    d.dot(c)
    d.text("a", 170, 87)
    d.text("b", 109, 45)
    return d.svg()


def annulus(st):
    d = Drawing(st, 170)
    c, R, r = (120, 85), 75, 38
    d.path(f"M{c[0] - R},{c[1]} A{R},{R} 0 1 0 {c[0] + R},{c[1]} A{R},{R} 0 1 0 {c[0] - R},{c[1]} Z "
           f"M{c[0] - r},{c[1]} A{r},{r} 0 1 0 {c[0] + r},{c[1]} A{r},{r} 0 1 0 {c[0] - r},{c[1]} Z",
           rule="evenodd")
    p = (c[0] + R * cos(radians(40)), c[1] - R * sin(radians(40)))
    d.mark_line(c, p)
    q = (c[0] + r * cos(radians(200)), c[1] - r * sin(radians(200)))
    d.mark_line(c, q)
    d.dot(c)
    d.text("R", 155, 40)
    d.text("r", 100, 78)
    return d.svg()


def polygon(st):
    d = Drawing(st, 170)
    c, R = (120, 82), 72
    pts = [(c[0] + R * cos(radians(a)), c[1] + R * sin(radians(a))) for a in range(0, 360, 60)]
    d.poly([(round(x, 2), round(y, 2)) for x, y in pts])
    foot = (c[0], c[1] + R * cos(radians(30)))
    d.mark_line(c, foot, dashed=True)
    d.right_angle(foot, (1, 0), (0, -1), size=8)
    d.dot(c)
    d.text("a", c[0] - 14, c[1] + 32)
    d.text("s", c[0], foot[1] + 15)
    return d.svg()


def pythagoras(st):
    d = Drawing(st, 165)
    R, B, T = (45, 135), (205, 135), (45, 25)
    d.poly([R, B, T])
    d.right_angle(R, (1, 0), (0, -1), size=12)
    d.text("a", 30, 80)
    d.text("b", 125, 151)
    d.side(T, B, "c", toward=(80, 110))
    return d.svg()


# Solids -------------------------------------------------------------------

DEPTH = (0.72, -0.5)  # where the third dimension goes on the page, per unit of depth


def _off(p, k):
    return (p[0] + DEPTH[0] * k, p[1] + DEPTH[1] * k)


def box(d, x, y, w, h, depth):
    """A cuboid: front face at (x, y) w by h, going back depth. Returns its corners."""
    f = [(x, y + h), (x + w, y + h), (x + w, y), (x, y)]  # bl, br, tr, tl
    b = [_off(p, depth) for p in f]
    # Visible faces: front, top and right side.
    d.poly([f[3], f[2], b[2], b[3]], stroke=False)
    d.poly([f[1], b[1], b[2], f[2]], stroke=False)
    d.poly(f, stroke=False)
    # Hidden edges, from the back bottom left corner.
    for a, c in ((b[0], b[1]), (b[0], b[3]), (b[0], f[0])):
        d.edge(a, c, hidden=True)
    for a, c in ((f[0], f[1]), (f[1], f[2]), (f[2], f[3]), (f[3], f[0]),
                 (f[1], b[1]), (f[2], b[2]), (f[3], b[3]), (b[1], b[2]), (b[2], b[3])):
        d.edge(a, c)
    return f, b


def cube(st):
    d = Drawing(st, 185)
    f, b = box(d, 40, 60, 105, 105, 70)
    d.text("s", 92, 179)
    d.text("s", 28, 112)
    d.side(f[1], b[1], "s", toward=(120, 100))
    return d.svg()


def cuboid(st):
    d = Drawing(st, 168)
    f, b = box(d, 25, 70, 140, 70, 60)
    d.text("l", 95, 155)
    d.text("h", 12, 105)
    d.side(f[1], b[1], "w", toward=(100, 90))
    return d.svg()


def prism(st):
    d = Drawing(st, 165)
    k = 115
    p = [(20, 150), (100, 150), (50, 80)]  # front triangle: bottom left, bottom right, apex
    q = [_off(x, k) for x in p]
    d.poly([p[2], q[2], q[1], p[1]], stroke=False)  # the sloping side that faces us
    d.poly(p, face=True, stroke=False)
    for a, c in ((p[0], q[0]), (q[0], q[1]), (q[0], q[2])):
        d.edge(a, c, hidden=True)
    for a, c in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]), (p[2], q[2]), (p[1], q[1]), (q[1], q[2])):
        d.edge(a, c)
    d.text("A", 57, 130)
    d.side(p[1], q[1], "l", toward=(120, 90))
    return d.svg()


def cylinder(st):
    d = Drawing(st, 175)
    cx, top, bot, rx, ry = 120, 35, 140, 70, 18
    d.path(f"M{cx - rx},{top} V{bot} A{rx},{ry} 0 0 0 {cx + rx},{bot} V{top} Z", stroke=False)
    d.edge((cx - rx, top), (cx - rx, bot))
    d.edge((cx + rx, top), (cx + rx, bot))
    d.half_ellipse(cx, bot, rx, ry, front=True)
    d.half_ellipse(cx, bot, rx, ry, front=False)
    d.ellipse(cx, top, rx, ry)
    d.mark_line((cx, top), (cx + rx, top))
    d.dot((cx, top))
    d.text("r", cx + 28, top - 12)
    d.text("h", cx + rx + 13, (top + bot) / 2)
    return d.svg()


def cone(st):
    d = Drawing(st, 175)
    cx, apex, base, rx, ry = 120, 18, 145, 75, 18
    d.path(f"M{cx},{apex} L{cx - rx},{base} A{rx},{ry} 0 0 0 {cx + rx},{base} Z", stroke=False)
    d.edge((cx, apex), (cx - rx, base))
    d.edge((cx, apex), (cx + rx, base))
    d.half_ellipse(cx, base, rx, ry, front=True)
    d.half_ellipse(cx, base, rx, ry, front=False)
    d.mark_line((cx, apex), (cx, base), dashed=True)
    d.right_angle((cx, base), (-1, 0), (0, -1), size=8)
    d.mark_line((cx, base), (cx + rx, base))
    d.dot((cx, base))
    d.text("h", cx - 13, 90)
    d.text("r", cx + 32, base - 9)
    d.side((cx, apex), (cx + rx, base), "l", toward=(cx, base))
    return d.svg()


def sphere(st):
    d = Drawing(st, 170)
    c, r = (120, 85), 72
    d.ellipse(c[0], c[1], r, r)
    d.half_ellipse(c[0], c[1], r, 18, front=True)
    d.half_ellipse(c[0], c[1], r, 18, front=False)
    p = (c[0] + r * cos(radians(40)), c[1] - r * sin(radians(40)))
    d.mark_line(c, p)
    d.dot(c)
    d.text("r", 138, 46)
    return d.svg()


def hemisphere(st):
    d = Drawing(st, 150)
    cx, cy, r, ry = 120, 118, 92, 22
    d.path(f"M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy} A{r},{ry} 0 0 1 {cx - r},{cy} Z", stroke=False)
    d.path(f"M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}", fill=False)
    d.half_ellipse(cx, cy, r, ry, front=True)
    d.half_ellipse(cx, cy, r, ry, front=False)
    d.mark_line((cx, cy), (cx + r, cy))
    d.dot((cx, cy))
    d.text("r", cx + 45, cy - 11)
    return d.svg()


def pyramid(st):
    d = Drawing(st, 185)
    fl, fr = (30, 155), (155, 155)
    br, bl = _off(fr, 85), _off(fl, 85)
    centre = ((fl[0] + br[0]) / 2, (fl[1] + br[1]) / 2)
    apex = (centre[0], 18)
    d.poly([fl, fr, apex], stroke=False)
    d.poly([fr, br, apex], stroke=False)
    for a, c in ((bl, fl), (bl, br), (bl, apex)):
        d.edge(a, c, hidden=True)
    for a, c in ((fl, fr), (fr, br), (apex, fl), (apex, fr), (apex, br)):
        d.edge(a, c)
    d.mark_line(apex, centre, dashed=True)
    d.dot(centre, 2.4)
    mid = ((fl[0] + fr[0]) / 2, fl[1])
    d.mark_line(apex, mid)
    d.text("h", centre[0] + 11, 85)
    d.text("l", mid[0] - 18, 100)
    d.text("b", mid[0] + 24, 170)
    return d.svg()


def frustum(st):
    d = Drawing(st, 175)
    cx, top, bot, R, r = 120, 40, 148, 88, 45
    ry_b, ry_t = 20, 10
    d.path(f"M{cx - r},{top} L{cx - R},{bot} A{R},{ry_b} 0 0 0 {cx + R},{bot} L{cx + r},{top} Z", stroke=False)
    d.edge((cx - r, top), (cx - R, bot))
    d.edge((cx + r, top), (cx + R, bot))
    d.half_ellipse(cx, bot, R, ry_b, front=True)
    d.half_ellipse(cx, bot, R, ry_b, front=False)
    d.ellipse(cx, top, r, ry_t)
    d.mark_line((cx, top), (cx, bot), dashed=True)
    d.right_angle((cx, bot), (-1, 0), (0, -1), size=8)
    d.mark_line((cx, top), (cx + r, top))
    d.mark_line((cx, bot), (cx + R, bot))
    d.dot((cx, top), 2.4)
    d.dot((cx, bot), 2.4)
    d.text("r", cx + 22, top - 18)
    d.text("R", cx + 50, bot - 9)
    d.text("h", cx - 11, 95)
    d.side((cx + r, top), (cx + R, bot), "l", toward=(cx, bot))
    return d.svg()


DRAWINGS = {
    "square": square, "rectangle": rectangle, "triangle": triangle, "heron": heron,
    "sine-area": sine_area, "parallelogram": parallelogram, "trapezium": trapezium,
    "rhombus": rhombus, "kite": kite, "circle": circle, "semicircle": semicircle,
    "sector": sector, "ellipse": ellipse, "annulus": annulus, "polygon": polygon,
    "cube": cube, "cuboid": cuboid, "prism": prism, "cylinder": cylinder, "cone": cone,
    "sphere": sphere, "hemisphere": hemisphere, "pyramid": pyramid, "frustum": frustum,
    "pythagoras": pythagoras,
}


def draw(name, style="mid-tone"):
    return DRAWINGS[name](style)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    style = sys.argv[2] if len(sys.argv) > 2 else "mid-tone"
    out.mkdir(parents=True, exist_ok=True)
    for name in DRAWINGS:
        (out / f"{name}.svg").write_text(draw(name, style))
