"""Checks the sheet's formulas and worked examples, numerically.

    python3 tools/area-and-volume-formulas/verify.py

Each formula is checked against a different way of working out the same thing:
flat shapes against the area of a polygon from its corners (the shoelace
formula), or of a curve split into thousands of thin slices; solids against
their cross-sections added up slice by slice; surfaces against thousands of
small pieces. Then each worked example on the sheet is recalculated, and
compared with the figure the sheet gives. Exits with 1 if anything is out.
"""

import random
import sys
from math import pi, sqrt, sin, cos, tan, radians, degrees, hypot, isclose, cbrt, atan2, acos

failures = []


def check(name, got, want, rel=1e-6):
    if not isclose(got, want, rel_tol=rel, abs_tol=1e-9):
        failures.append(f"{name}: {got} != {want}")


def shoelace(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def perimeter(pts, closed=True):
    seq = pts + pts[:1] if closed else pts
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(seq, seq[1:]))


def integrate(f, a, b, n=2000):
    """Simpson's rule."""
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return s * h / 3


def curve(fx, fy, t0, t1, n=20000):
    return [(fx(t0 + (t1 - t0) * i / n), fy(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


def tri3(a, b, c):
    """Area of a triangle in 3D."""
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    x = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    return hypot(*x) / 2


random.seed(1)
R = lambda lo=0.5, hi=10: random.uniform(lo, hi)

for trial in range(20):
    # Square and rectangle
    s, l, w = R(), R(), R()
    check("square area", s ** 2, shoelace([(0, 0), (s, 0), (s, s), (0, s)]))
    check("square perimeter", 4 * s, perimeter([(0, 0), (s, 0), (s, s), (0, s)]))
    check("square diagonal", s * sqrt(2), hypot(s, s))
    check("rectangle area", l * w, shoelace([(0, 0), (l, 0), (l, w), (0, w)]))
    check("rectangle perimeter", 2 * (l + w), perimeter([(0, 0), (l, 0), (l, w), (0, w)]))

    # Triangle: base on the x-axis, apex anywhere above, even beyond the base's ends.
    b, h, x = R(), R(), R(-5, 15)
    T = [(0, 0), (b, 0), (x, h)]
    check("triangle ½bh", 0.5 * b * h, shoelace(T))
    A, B, C = hypot(x - b, h), b, hypot(x, h)
    sp = (A + B + C) / 2
    check("Heron", sqrt(sp * (sp - A) * (sp - B) * (sp - C)), shoelace(T))
    # ½ab sin C, with C the angle at the origin between sides along the x-axis and to the apex.
    angle = abs(atan2(h, x))
    check("½ab sin C", 0.5 * B * C * sin(angle), shoelace(T))

    # Parallelogram, trapezium
    b, h, off = R(), R(), R(-5, 5)
    P = [(0, 0), (b, 0), (b + off, h), (off, h)]
    check("parallelogram", b * h, shoelace(P))
    check("parallelogram perimeter", 2 * (b + hypot(off, h)), perimeter(P))
    a, b, h, off = R(), R(), R(), R(-5, 5)
    check("trapezium", 0.5 * (a + b) * h, shoelace([(0, 0), (b, 0), (off + a, h), (off, h)]))

    # Rhombus and kite, from their diagonals
    d1, d2 = R(), R()
    Rh = [(-d1 / 2, 0), (0, -d2 / 2), (d1 / 2, 0), (0, d2 / 2)]
    check("rhombus diagonals", 0.5 * d1 * d2, shoelace(Rh))
    side = hypot(d1 / 2, d2 / 2)
    check("rhombus perimeter", 4 * side, perimeter(Rh))
    top = R(0.1, 0.9) * d2
    K = [(-d1 / 2, 0), (0, -top), (d1 / 2, 0), (0, d2 - top)]
    check("kite", 0.5 * d1 * d2, shoelace(K))
    check("kite perimeter", 2 * (hypot(d1 / 2, top) + hypot(d1 / 2, d2 - top)), perimeter(K))

    # Circle, semicircle, quarter, sector, segment, ellipse, ring
    r = R()
    circ = curve(lambda t: r * cos(t), lambda t: r * sin(t), 0, 2 * pi)
    check("circle area", pi * r ** 2, shoelace(circ[:-1]), 1e-6)
    check("circumference", 2 * pi * r, perimeter(circ, closed=False), 1e-6)
    semi = curve(lambda t: r * cos(t), lambda t: r * sin(t), 0, pi)
    check("semicircle area", 0.5 * pi * r ** 2, shoelace(semi), 1e-6)
    check("semicircle perimeter", pi * r + 2 * r, perimeter(semi), 1e-6)
    q = [(0, 0)] + curve(lambda t: r * cos(t), lambda t: r * sin(t), 0, pi / 2)
    check("quarter circle area", 0.25 * pi * r ** 2, shoelace(q), 1e-6)
    check("quarter circle perimeter", 0.5 * pi * r + 2 * r, perimeter(q), 1e-6)
    th = R(1, 359)
    arc = curve(lambda t: r * cos(t), lambda t: r * sin(t), 0, radians(th))
    check("sector area", th / 360 * pi * r ** 2, shoelace([(0, 0)] + arc), 1e-6)
    check("arc length", th / 360 * 2 * pi * r, perimeter(arc, closed=False), 1e-6)
    check("sector perimeter", th / 360 * 2 * pi * r + 2 * r, perimeter([(0, 0)] + arc), 1e-6)
    check("sector radians", 0.5 * r ** 2 * radians(th), th / 360 * pi * r ** 2)
    check("segment", th / 360 * pi * r ** 2 - 0.5 * r ** 2 * sin(radians(th)), shoelace(arc), 1e-6)
    a, b = R(), R()
    ell = curve(lambda t: a * cos(t), lambda t: b * sin(t), 0, 2 * pi)
    check("ellipse area", pi * a * b, shoelace(ell[:-1]), 1e-6)
    ram = pi * (3 * (a + b) - sqrt((3 * a + b) * (a + 3 * b)))
    # An approximation: within 0.5% for any ellipse, the worst being the flattest.
    check("Ramanujan's ellipse perimeter (an approximation)", ram, perimeter(ell, closed=False), 5e-3)
    Ro, ri = R(5, 10), R(0.5, 4.9)
    check("ring", pi * (Ro ** 2 - ri ** 2), shoelace(curve(lambda t: Ro * cos(t), lambda t: Ro * sin(t), 0, 2 * pi)[:-1])
          - shoelace(curve(lambda t: ri * cos(t), lambda t: ri * sin(t), 0, 2 * pi)[:-1]), 1e-6)

    # Regular polygons
    n, s = random.randint(3, 12), R()
    circum = s / (2 * sin(pi / n))
    poly = [(circum * cos(2 * pi * k / n), circum * sin(2 * pi * k / n)) for k in range(n)]
    apothem = circum * cos(pi / n)
    check("polygon ½nsa", 0.5 * n * s * apothem, shoelace(poly))
    check("polygon tan formula", n * s * s / (4 * tan(pi / n)), shoelace(poly))
    check("polygon perimeter", n * s, perimeter(poly))
    # The angle at corner 0, between the sides to its two neighbours.
    u = (poly[1][0] - poly[0][0], poly[1][1] - poly[0][1])
    v = (poly[-1][0] - poly[0][0], poly[-1][1] - poly[0][1])
    inner = degrees(acos((u[0] * v[0] + u[1] * v[1]) / (hypot(*u) * hypot(*v))))
    check("interior angle", (n - 2) * 180 / n, inner)

    # Solids, by adding up slices: volume = ∫ cross-section area dz
    s, l, w, h = R(), R(), R(), R()
    check("cube", s ** 3, integrate(lambda z: s * s, 0, s))
    check("cube surface", 6 * s * s, 6 * shoelace([(0, 0), (s, 0), (s, s), (0, s)]))
    check("cube diagonal", s * sqrt(3), sqrt(3 * s * s))
    check("cuboid", l * w * h, integrate(lambda z: l * w, 0, h))
    check("cuboid surface", 2 * (l * w + l * h + w * h), 2 * l * w + 2 * l * h + 2 * w * h)
    # Triangular prism: surface = 2 ends + perimeter × length
    b, th_, L = R(), R(), R()
    end = [(0, 0), (b, 0), (b / 3, th_)]
    check("prism volume", shoelace(end) * L, integrate(lambda z: shoelace(end), 0, L))
    sides = sum(hypot(q[0] - p[0], q[1] - p[1]) * L for p, q in zip(end, end[1:] + end[:1]))
    check("prism surface", 2 * shoelace(end) + perimeter(end) * L, 2 * shoelace(end) + sides)

    r, h = R(), R()
    check("cylinder", pi * r * r * h, integrate(lambda z: pi * r * r, 0, h))
    # Curved surface: thin bands round the side, each circumference × height.
    check("cylinder curved", 2 * pi * r * h, integrate(lambda z: 2 * pi * r, 0, h))
    check("cone volume", pi * r * r * h / 3, integrate(lambda z: pi * (r * (1 - z / h)) ** 2, 0, h))
    sl = sqrt(r * r + h * h)
    # Cone's curved surface: bands of radius ρ(z) and slant width ds = sl/h dz.
    check("cone curved", pi * r * sl, integrate(lambda z: 2 * pi * r * (1 - z / h) * sl / h, 0, h))
    check("cone total", pi * r * sl + pi * r * r, integrate(lambda z: 2 * pi * r * (1 - z / h) * sl / h, 0, h) + pi * r * r)
    check("sphere volume", 4 / 3 * pi * r ** 3, integrate(lambda z: pi * (r * r - z * z), -r, r))
    # Sphere surface: bands at angle φ, radius r sin φ, width r dφ.
    check("sphere surface", 4 * pi * r * r, integrate(lambda p: 2 * pi * r * sin(p) * r, 0, pi))
    check("hemisphere volume", 2 / 3 * pi * r ** 3, integrate(lambda z: pi * (r * r - z * z), 0, r))
    check("hemisphere curved", 2 * pi * r * r, integrate(lambda p: 2 * pi * r * sin(p) * r, 0, pi / 2))
    check("hemisphere total", 3 * pi * r * r, integrate(lambda p: 2 * pi * r * sin(p) * r, 0, pi / 2) + pi * r * r)

    b, h = R(), R()
    check("pyramid volume", b * b * h / 3, integrate(lambda z: (b * (1 - z / h)) ** 2, 0, h))
    apex = (b / 2, b / 2, h)
    base = [(0, 0, 0), (b, 0, 0), (b, b, 0), (0, b, 0)]
    faces = sum(tri3(base[i], base[(i + 1) % 4], apex) for i in range(4))
    ls = sqrt(h * h + (b / 2) ** 2)
    check("pyramid slant", ls, hypot(apex[0] - b / 2, apex[1] - 0, apex[2]))
    check("pyramid surface", b * b + 2 * b * ls, b * b + faces)
    # Pyramid on any base: a triangle, offset apex
    tb = [(0, 0), (R(), 0), (R(-3, 3), R())]
    check("pyramid any base", shoelace(tb) * h / 3, integrate(lambda z: shoelace(tb) * (1 - z / h) ** 2, 0, h))

    Rb, rt, h = R(5, 10), R(0.5, 4.9), R()
    rad = lambda z: Rb + (rt - Rb) * z / h
    check("frustum volume", pi * h * (Rb ** 2 + Rb * rt + rt ** 2) / 3, integrate(lambda z: pi * rad(z) ** 2, 0, h))
    # Big cone minus the small cone cut off its top: the GCSE way.
    H = h * Rb / (Rb - rt)
    check("frustum as two cones", pi * h * (Rb ** 2 + Rb * rt + rt ** 2) / 3, pi * Rb * Rb * H / 3 - pi * rt * rt * (H - h) / 3)
    fl = sqrt(h * h + (Rb - rt) ** 2)
    check("frustum curved", pi * (Rb + rt) * fl, integrate(lambda z: 2 * pi * rad(z) * fl / h, 0, h))
    A1, A2 = R(5, 50), R(0.5, 4)
    k1, k2 = sqrt(A1), sqrt(A2)  # square ends, sides k1 and k2
    check("pyramid frustum", h * (A1 + A2 + sqrt(A1 * A2)) / 3,
          integrate(lambda z: (k1 + (k2 - k1) * z / h) ** 2, 0, h))

    # Pythagoras
    a, b = R(), R()
    check("Pythagoras", hypot(a, b) ** 2, a * a + b * b)
    check("Pythagoras short side", sqrt(hypot(a, b) ** 2 - b * b), a)

    # Similar shapes: scale a triangle and a cone by k
    k = R(0.2, 5)
    check("similar areas", shoelace([(x * k, y * k) for x, y in T]), k * k * shoelace(T))
    check("similar volumes", pi * (k * r) ** 2 * (k * h) / 3, k ** 3 * pi * r * r * h / 3)

# Worked examples: (what, the sheet's figure, worked out, how close the sheet's rounding must be)
EXAMPLES = [
    ("slab area cm²", 3600, 60 * 60, 0), ("slab m²", 0.36, 3600 / 10000, 0), ("slab perimeter", 240, 4 * 60, 0),
    ("diagonal factor", 1.414, sqrt(2), 0.0005),
    ("wall m²", 10.08, 4.2 * 2.4, 1e-9), ("lawn m²", 40, 8 * 5, 0),
    ("triangle 12", 12, 0.5 * 6 * 4, 0),
    ("Heron s", 9, (5 + 6 + 7) / 2, 0), ("Heron √216", 216, 9 * 4 * 3 * 2, 0), ("Heron area", 14.7, sqrt(216), 0.05),
    ("½ab sin C", 10, 0.5 * 8 * 5 * sin(radians(30)), 1e-9),
    ("parallelogram", 36, 9 * 4, 0), ("trapezium", 8, 0.5 * (3 + 5) * 2, 0),
    ("rhombus area", 24, 0.5 * 6 * 8, 0), ("rhombus side", 5, hypot(3, 4), 0), ("rhombus perimeter", 20, 4 * 5, 0),
    ("kite cm²", 2000, 0.5 * 50 * 80, 0), ("kite m²", 0.2, 2000 / 10000, 1e-12),
    ("pond area", 7.07, pi * 1.5 ** 2, 0.005), ("pond edging", 9.42, pi * 3, 0.005),
    ("semicircle area", 6.28, 0.5 * pi * 4, 0.005), ("semicircle perimeter", 10.28, 2 * pi + 4, 0.005),
    ("sector fifth", 0.2, 72 / 360, 0), ("sector area", 62.8, 72 / 360 * pi * 100, 0.05),
    ("arc", 12.6, 72 / 360 * 2 * pi * 10, 0.05), ("sector perimeter", 32.6, 72 / 360 * 2 * pi * 10 + 20, 0.05),
    ("table area", 1.41, pi * 0.9 * 0.5, 0.005),
    ("table perimeter", 4.49, pi * (3 * 1.4 - sqrt((3 * 0.9 + 0.5) * (0.9 + 3 * 0.5))), 0.005),
    ("path 4π", 4 * pi, pi * (2.5 ** 2 - 1.5 ** 2), 1e-9), ("path m²", 12.6, 4 * pi, 0.05),
    ("hexagon", 10.4, 6 * 4 / (4 * tan(radians(30))), 0.05),
    ("triangle factor", 0.433, 3 / (4 * tan(pi / 3)), 0.0005), ("pentagon factor", 1.720, 5 / (4 * tan(pi / 5)), 0.0005),
    ("hexagon factor", 2.598, 6 / (4 * tan(pi / 6)), 0.0005), ("octagon factor", 4.828, 8 / (4 * tan(pi / 8)), 0.0005),
    ("storage cube cm³", 64000, 40 ** 3, 0), ("storage cube surface", 9600, 6 * 40 ** 2, 0),
    ("raised bed m³", 0.6, 2 * 1 * 0.3, 1e-12),
    ("tent end", 3, 0.5 * 3 * 2, 0), ("tent volume", 12, 3 * 4, 0),
    ("post hole m³", 0.042, pi * 0.15 ** 2 * 0.6, 0.0005), ("post hole litres", 42, pi * 0.15 ** 2 * 0.6 * 1000, 0.5),
    ("round pond m³", 3.53, pi * 1.5 ** 2 * 0.5, 0.005), ("round pond litres", 3530, pi * 1.5 ** 2 * 0.5 * 1000, 5),
    ("cone l", 5, hypot(3, 4), 0), ("cone volume", 37.7, pi * 9 * 4 / 3, 0.05), ("cone 12π", 12 * pi, pi * 9 * 4 / 3, 1e-9),
    ("cone curved", 47.1, pi * 3 * 5, 0.05), ("cone total", 75.4, pi * 3 * 5 + pi * 9, 0.05),
    ("football volume", 5575, 4 / 3 * pi * 11 ** 3, 0.5), ("football litres", 5.6, 4 / 3 * pi * 11 ** 3 / 1000, 0.05),
    ("football surface", 1521, 4 * pi * 121, 0.5),
    ("bowl", 2094, 2 / 3 * pi * 1000, 0.5), ("bowl litres", 2.1, 2 / 3 * pi * 1000 / 1000, 0.05),
    ("pyramid volume", 48, 36 * 4 / 3, 1e-9), ("pyramid slant", 5, sqrt(16 + 9), 0), ("pyramid surface", 96, 36 + 2 * 6 * 5, 0),
    ("bucket cm³", 9948, pi * 20 * (225 + 150 + 100) / 3, 0.5), ("bucket litres", 9.9, pi * 20 * 475 / 3 / 1000, 0.05),
    ("Pythagoras 3-4-5", 5, sqrt(9 + 16), 0),
    ("cm² in m²", 10000, 100 ** 2, 0), ("mm² in cm²", 100, 10 ** 2, 0), ("m² in km²", 1_000_000, 1000 ** 2, 0),
    ("m² in hectare", 10000, 100 * 100, 0), ("hectares in km²", 100, 1_000_000 / 10000, 0),
    ("square foot", 0.0929, 0.3048 ** 2, 0.00005), ("sq ft in m²", 10.76, 1 / 0.3048 ** 2, 0.005),
    ("acre m²", 4047, 4046.8564224, 0.5), ("acre ha", 0.405, 4046.8564224 / 10000, 0.0005),
    ("mm³ in cm³", 1000, 10 ** 3, 0), ("cm³ in m³", 1_000_000, 100 ** 3, 0), ("litres in m³", 1000, 1_000_000 / 1000, 0),
    ("litre = 10 cm cube", 1000, 10 ** 3, 0),
    ("UK gallon", 4.546, 4.54609, 0.0005), ("UK pint", 0.568, 4.54609 / 8, 0.0005), ("US gallon", 3.785, 3.785411784, 0.0005),
    ("radian", 57.3, 180 / pi, 0.05), ("π", 3.1415926536, pi, 5e-11), ("22/7 close to π", 3.14, 22 / 7, 0.01),
    ("9π circle", 28.3, 9 * pi, 0.05),
    ("doubling area", 4, 2 ** 2, 0), ("doubling volume", 8, 2 ** 3, 0), ("model area", 1 / 100, (1 / 10) ** 2, 1e-12),
    ("model volume", 1 / 1000, (1 / 10) ** 3, 1e-12), ("√9", 3, sqrt(9), 0), ("∛8", 2, cbrt(8), 1e-12),
    ("L-shaped room", 26, 5 * 4 + 3 * 2, 0),
    ("sector 90° quarter", 0.25, 90 / 360, 0), ("sector 120° third", 1 / 3, 120 / 360, 1e-12),
]
for name, stated, actual, tol in EXAMPLES:
    if abs(stated - actual) > tol + 1e-12:
        failures.append(f"example {name}: sheet says {stated}, works out as {actual}")

if failures:
    print(f"{len(failures)} failed:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"All formulas agree, over 20 random shapes each, and all {len(EXAMPLES)} worked figures match.")
