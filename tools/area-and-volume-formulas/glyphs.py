"""Letters for the drawings' labels, drawn as strokes.

The sheet format's SVG has no <text> element, so each label is a path. These
are drawn for this sheet, upright, then slanted like the italic letters of a
formula. Units: the baseline is y = 0, lowercase letters are 6 high and tall
ones 10, with y growing downwards as in SVG.
"""

from math import tan, radians

# Each glyph: (advance width, path).
GLYPHS = {
    "a": (6.2, "M5,-6 V-1.2 Q5,0 6.2,0 M5,-3 C5,-4.8 4,-6 2.6,-6 C1,-6 0,-4.4 0,-2.7 C0,-1 1,0 2.3,0 C3.8,0 5,-1.4 5,-3"),
    "b": (5.4, "M0.2,-10 V-1.6 M0.2,-3 C0.2,-4.8 1.3,-6 2.8,-6 C4.3,-6 5.2,-4.6 5.2,-3 C5.2,-1.3 4.2,0 2.6,0 C1.2,0 0.2,-1.2 0.2,-3"),
    "c": (5.0, "M5,-5.1 C4.4,-5.7 3.6,-6 2.7,-6 C1.1,-6 0,-4.6 0,-3 C0,-1.3 1.1,0 2.7,0 C3.6,0 4.4,-0.3 5,-0.9"),
    "d": (6.2, "M5,-10 V-1.2 Q5,0 6.2,0 M5,-3 C5,-4.8 4,-6 2.6,-6 C1,-6 0,-4.4 0,-2.7 C0,-1 1,0 2.3,0 C3.8,0 5,-1.4 5,-3"),
    "h": (6.2, "M0,-10 V0 M0,-3.6 C0.5,-5.2 1.6,-6 2.9,-6 C4.3,-6 5,-5.1 5,-3.8 V-1.2 Q5,0 6.2,0"),
    "l": (3.0, "M1,-10 V-1.3 Q1,0 2.4,0"),
    "n": (6.2, "M0,-6 V0 M0,-3.6 C0.5,-5.2 1.6,-6 2.9,-6 C4.3,-6 5,-5.1 5,-3.8 V-1.2 Q5,0 6.2,0"),
    "r": (4.4, "M0,-6 V0 M0,-3.2 C0.6,-5 1.9,-6 3.9,-6"),
    "s": (4.8, "M4.4,-5.3 C3.9,-5.8 3.2,-6 2.4,-6 C1.2,-6 0.4,-5.3 0.4,-4.4 C0.4,-2.5 4.6,-3.4 4.6,-1.5 C4.6,-0.5 3.7,0 2.4,0 C1.4,0 0.6,-0.3 0,-0.9"),
    "w": (7.4, "M0,-6 L1.7,0 L3.7,-4.6 L5.7,0 L7.4,-6"),
    "A": (7.0, "M0,0 L3.5,-10 L7,0 M1.3,-3.6 H5.7"),
    "C": (7.0, "M7,-8.6 C6.2,-9.5 5.1,-10 3.9,-10 C1.6,-10 0,-7.8 0,-5 C0,-2.2 1.6,0 3.9,0 C5.1,0 6.2,-0.5 7,-1.4"),
    "R": (6.6, "M0,0 V-10 H3.4 C5.2,-10 6.2,-9 6.2,-7.5 C6.2,-6 5.2,-5 3.4,-5 H0 M3.4,-5 L6.4,0"),
    "θ": (5.8, "M2.9,-10 C1.1,-10 0,-7.8 0,-5 C0,-2.2 1.1,0 2.9,0 C4.7,0 5.8,-2.2 5.8,-5 C5.8,-7.8 4.7,-10 2.9,-10 Z M0,-5 H5.8"),
    "1": (4.0, "M0.6,-8.2 L2.6,-10 V0"),
    "2": (6.0, "M0.4,-8 C0.7,-9.3 1.7,-10 3,-10 C4.5,-10 5.5,-9 5.5,-7.6 C5.5,-5.5 2.6,-3.4 0,0 H5.8"),
}

SLANT = tan(radians(12))  # italic slant
GAP = 1.0  # space between letters, in glyph units
SUB = 0.6  # a digit after a letter is a subscript this size


def _runs(label):
    """Each glyph with its size and baseline drop: a digit after a letter is a subscript."""
    out = []
    for i, ch in enumerate(label):
        sub = ch.isdigit() and i > 0
        out.append((ch, SUB if sub else 1.0, 2.2 if sub else 0.0))
    return out


def width(label):
    return sum(GLYPHS[ch][0] * k + GAP * k for ch, k, _ in _runs(label)) - GAP


def label(text, x, y, colour, size=1.75, stroke=1.9):
    """A label centred on (x, y). size is pixels per glyph unit; stroke is in pixels."""
    w = width(text) * size
    top = -10 if any(c in "bdhlACRθ" for c in text) else -6
    # Centre on the letters' box: from top to the baseline (subscripts hang below, and are ignored).
    ox = x - w / 2 + (-top * size * SLANT) / 2
    oy = y - (top * size) / 2
    parts = []
    cx = 0.0
    for ch, k, drop in _runs(text):
        adv, d = GLYPHS[ch]
        s = size * k
        e = ox + cx * size
        f = oy + drop * size
        parts.append(f"<path transform='matrix({s:.3f} 0 {-s * SLANT:.3f} {s:.3f} {e:.2f} {f:.2f})' d='{d}'/>")
        cx += (adv + GAP) * k
    sw = stroke / size
    # Subscripts are scaled down, so their stroke is thinner unless it is set on its own.
    out = []
    for p, (ch, k, _) in zip(parts, _runs(text)):
        out.append(p.replace("/>", f" stroke-width='{sw / k:.3f}'/>"))
    return (f"<g fill='none' stroke='{colour}' stroke-linecap='round' stroke-linejoin='round'>"
            + "".join(out) + "</g>")
