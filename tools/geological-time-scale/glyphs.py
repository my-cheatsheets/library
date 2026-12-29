"""Letters for the timeline bars' labels, drawn as strokes.

The sheet format's SVG has no <text> element, so each label is a path. These letters are drawn
for this sheet, only the ones the labels use. Units: the baseline is y = 0, capitals are 10 high
and lowercase letters 6, with y growing downwards as in SVG.
"""

# Each glyph: (advance width, path).
GLYPHS = {
    "A": (7.0, "M0,0 L3.5,-10 L7,0 M1.3,-3.6 H5.7"),
    "C": (6.6, "M6.6,-8.6 C5.9,-9.5 4.9,-10 3.8,-10 C1.5,-10 0,-7.8 0,-5 C0,-2.2 1.5,0 3.8,0 C4.9,0 5.9,-0.5 6.6,-1.4"),
    # The Cambrian's symbol, a C with a bar.
    "Є": (6.6, "M6.6,-8.6 C5.9,-9.5 4.9,-10 3.8,-10 C1.5,-10 0,-7.8 0,-5 C0,-2.2 1.5,0 3.8,0 C4.9,0 5.9,-0.5 6.6,-1.4 M0,-5 H5"),
    "D": (6.6, "M0,0 V-10 H2.6 C5.2,-10 6.6,-8 6.6,-5 C6.6,-2 5.2,0 2.6,0 Z"),
    "E": (5.6, "M5.6,-10 H0 V0 H5.6 M0,-5 H4.6"),
    "H": (6.4, "M0,-10 V0 M6.4,-10 V0 M0,-5 H6.4"),
    "J": (5.0, "M5,-10 V-2.8 C5,-1 4,0 2.5,0 C1,0 0,-1 0,-2.4"),
    "K": (6.0, "M0,-10 V0 M6,-10 L0,-3.6 M2,-5.8 L6,0"),
    "M": (8.0, "M0,0 V-10 L4,-3 L8,-10 V0"),
    "N": (6.6, "M0,0 V-10 L6.6,0 V-10"),
    "O": (7.6, "M3.8,-10 C1.5,-10 0,-7.8 0,-5 C0,-2.2 1.5,0 3.8,0 C6.1,0 7.6,-2.2 7.6,-5 C7.6,-7.8 6.1,-10 3.8,-10 Z"),
    "P": (6.0, "M0,0 V-10 H3.2 C5,-10 6,-9 6,-7.4 C6,-5.8 5,-4.8 3.2,-4.8 H0"),
    "Q": (7.6, "M3.8,-10 C1.5,-10 0,-7.8 0,-5 C0,-2.2 1.5,0 3.8,0 C6.1,0 7.6,-2.2 7.6,-5 C7.6,-7.8 6.1,-10 3.8,-10 Z M4.6,-2.6 L7.6,0.8"),
    "S": (6.0, "M5.6,-8.8 C5,-9.6 4.1,-10 3,-10 C1.4,-10 0.4,-9.1 0.4,-7.6 C0.4,-4.6 6,-5.6 6,-2.6 C6,-1 4.8,0 3,0 C1.8,0 0.7,-0.5 0,-1.4"),
    "T": (6.4, "M0,-10 H6.4 M3.2,-10 V0"),
    "a": (5.4, "M4.6,-6 V0 M4.6,-3 C4.6,-4.8 3.6,-6 2.3,-6 C1,-6 0,-4.6 0,-3 C0,-1.4 1,0 2.3,0 C3.6,0 4.6,-1.2 4.6,-3"),
    "e": (5.2, "M0.1,-3.2 H5 C5,-4.8 4,-6 2.6,-6 C1.1,-6 0,-4.6 0,-3 C0,-1.3 1.1,0 2.7,0 C3.6,0 4.4,-0.4 5,-1"),
    "g": (5.4, "M4.6,-6 V0.6 C4.6,2.2 3.6,3 2.2,3 C1.3,3 0.6,2.7 0.1,2.1 M4.6,-3 C4.6,-4.8 3.6,-6 2.3,-6 C1,-6 0,-4.6 0,-3 C0,-1.4 1,0 2.3,0 C3.6,0 4.6,-1.2 4.6,-3"),
    "h": (5.0, "M0,-10 V0 M0,-3.6 C0.4,-5.2 1.4,-6 2.6,-6 C4,-6 5,-5.1 5,-3.6 V0"),
    "i": (1.0, "M0.5,-6 V0 M0.5,-8.6 V-8.4"),
    "l": (1.0, "M0.5,-10 V0"),
    "o": (5.4, "M2.7,-6 C1.1,-6 0,-4.6 0,-3 C0,-1.4 1.1,0 2.7,0 C4.3,0 5.4,-1.4 5.4,-3 C5.4,-4.6 4.3,-6 2.7,-6 Z"),
    "z": (4.8, "M0.2,-6 H4.6 L0.2,0 H4.8"),
}

GAP = 1.4  # space between letters, in glyph units


def width(text):
    return sum(GLYPHS[ch][0] for ch in text) + GAP * (len(text) - 1)


def label(text, x, y, colour, size=1.2, stroke=1.6):
    """A label centred on (x, y). size is pixels per glyph unit; stroke is in pixels."""
    left = x - width(text) * size / 2
    # Centre on the capitals' height, so labels sit level whatever their letters.
    base = y + 5 * size
    parts, cx = [], 0.0
    for ch in text:
        adv, d = GLYPHS[ch]
        parts.append(f"<path transform='matrix({size:.3f} 0 0 {size:.3f} {left + cx * size:.2f} {base:.2f})' d='{d}'/>")
        cx += adv + GAP
    return (f"<g fill='none' stroke='{colour}' stroke-width='{stroke / size:.3f}' "
            f"stroke-linecap='round' stroke-linejoin='round'>{''.join(parts)}</g>")


def label_width(text, size=1.2, stroke=1.6):
    """How wide a label is drawn, in pixels, with its stroke."""
    return width(text) * size + stroke
