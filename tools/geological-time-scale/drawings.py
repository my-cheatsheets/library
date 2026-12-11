"""Draws the timeline bars, in the ICS chart's colours, as SVG.

Drawn for this sheet: the colours are the CGMW's, as published in the ICS chart data, but the
bars, their layout and their letters are our own. Every bar is 600 wide, with time running left
to right, oldest first.

    python3 tools/geological-time-scale/drawings.py   # writes each drawing into proofs/, to look at
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs, units

WIDTH = 600
DARK_TEXT = "#1a1a1a"
LIGHT_TEXT = "#ffffff"
EDGE = "stroke='#000000' stroke-opacity='0.35' stroke-width='0.75'"
ZOOM = "#8c8c8c"  # the funnel joining a row to the zoomed-in row below; mid-grey reads on light and dark
MARK = "#d7263d"  # the extinctions' markers


def ink(colour):
    """Dark letters on light colours, white on dark ones."""
    r, g, b = (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lum = 0.2126 * r ** 2.2 + 0.7152 * g ** 2.2 + 0.0722 * b ** 2.2
    return DARK_TEXT if lum > 0.18 else LIGHT_TEXT


def linear(old, young, x0=0.0, x1=WIDTH):
    """Maps an age in Ma to x, for a row from `old` to `young`."""
    return lambda age: x0 + (old - age) / (old - young) * (x1 - x0)


def row(unit_list, to_x, y, h, size=1.2, min_w=1.0):
    """One row of units as coloured boxes, each labelled with its symbol if it fits."""
    out = []
    for name, start, _, end, colour, symbol in unit_list:
        a, b = to_x(float(start)), to_x(float(end))
        w = max(b - a, min_w)
        out.append(f"<rect x='{a:.2f}' y='{y:.2f}' width='{w:.2f}' height='{h:.2f}' fill='{colour}' {EDGE}/>")
        if symbol and glyphs.label_width(symbol, size) + 4 <= w:
            out.append(glyphs.label(symbol, a + w / 2, y + h / 2, ink(colour), size))
    return out


def funnel(xa, xb, y0, y1, x0=0.0, x1=WIDTH):
    """The shaded funnel from part of one row (xa to xb) to the whole of the row below."""
    return (f"<polygon points='{xa:.2f},{y0:.2f} {xb:.2f},{y0:.2f} {x1:.2f},{y1:.2f} {x0:.2f},{y1:.2f}' "
            f"fill='{ZOOM}' fill-opacity='0.35'/>")


def svg(parts, height):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {WIDTH} {height:.0f}' "
            f"width='{WIDTH}' height='{height:.0f}'>{''.join(parts)}</svg>")


def values(d):
    return list(d.values())


CENOZOIC_PERIODS = [units.PERIODS[p] for p in ("Paleogene", "Neogene", "Quaternary")]


def zoom_ladder():
    """Eons, then the Phanerozoic's eras and periods, then the Cenozoic's periods and epochs,
    each row zooming into the end of the one above. Linear within each row."""
    parts = []
    whole = linear(4567, 0)
    parts += row(values(units.EONS), whole, 0, 30)
    parts.append(funnel(whole(538.8), WIDTH, 30, 58))
    phan = linear(538.8, 0)
    parts += row(values(units.ERAS), phan, 58, 24)
    parts += row(values(units.PERIODS), phan, 82, 30)
    parts.append(funnel(phan(66), WIDTH, 112, 140))
    ceno = linear(66, 0)
    parts += row(CENOZOIC_PERIODS, ceno, 140, 24)
    parts += row(values(units.EPOCHS), ceno, 164, 30)
    return svg(parts, 194)


def phanerozoic():
    """The Phanerozoic: its eras over its periods."""
    phan = linear(538.8, 0)
    return svg(row(values(units.ERAS), phan, 0, 24) + row(values(units.PERIODS), phan, 24, 30), 54)


def cenozoic():
    """The Cenozoic: its periods over its epochs."""
    ceno = linear(66, 0)
    return svg(row(CENOZOIC_PERIODS, ceno, 0, 24) + row(values(units.EPOCHS), ceno, 24, 30), 54)


# The big five, by the age the sheet gives for each, in Ma.
EXTINCTIONS = [("end-Ordovician", 443.1), ("Late Devonian", 372.15), ("end-Permian", 251.902),
               ("end-Triassic", 201.4), ("end-Cretaceous", 66.0)]


def extinctions():
    """The Phanerozoic's periods, with a marker at each of the big five mass extinctions."""
    phan = linear(538.8, 0)
    parts = row(values(units.ERAS), phan, 16, 24) + row(values(units.PERIODS), phan, 40, 30)
    for _, age in EXTINCTIONS:
        x = phan(age)
        parts.append(f"<polygon points='{x - 6:.2f},1 {x + 6:.2f},1 {x:.2f},13' fill='{MARK}'/>")
        parts.append(f"<line x1='{x:.2f}' y1='13' x2='{x:.2f}' y2='70' stroke='{MARK}' stroke-width='2'/>")
    return svg(parts, 70)


# For the proof sheet: other ways to show the same thing.

def single_linear():
    """Eons, eras and periods on one linear scale: the Phanerozoic is squeezed into the last eighth."""
    whole = linear(4567, 0)
    eras = values(units.PRECAMBRIAN_ERAS) + values(units.ERAS)
    parts = row(values(units.EONS), whole, 0, 30) + row(eras, whole, 30, 24)
    parts += row(values(units.PERIODS), whole, 54, 30)
    return svg(parts, 84)


def log_scale():
    """Eons, eras, periods and epochs on one logarithmic scale, from 4,567 million to 1,000 years ago."""
    old, young = math.log10(4567), math.log10(0.001)
    to_x = lambda age: (old - math.log10(max(age, 0.001))) / (old - young) * WIDTH
    eras = values(units.PRECAMBRIAN_ERAS) + values(units.ERAS)
    parts = row(values(units.EONS), to_x, 0, 30) + row(eras, to_x, 30, 24)
    parts += row(values(units.PERIODS), to_x, 54, 30) + row(values(units.EPOCHS), to_x, 84, 30)
    return svg(parts, 114)


def unlabelled(drawing):
    """A drawing with its letters taken out."""
    import re
    return re.sub(r"<g fill='none'.*?</g>", "", drawing)


SHEET = {"zoom-ladder": zoom_ladder, "phanerozoic": phanerozoic, "cenozoic": cenozoic,
         "extinctions": extinctions}
OPTIONS = {"single-linear": single_linear, "log-scale": log_scale}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proofs")
    os.makedirs(out, exist_ok=True)
    for name, draw in {**SHEET, **OPTIONS}.items():
        with open(os.path.join(out, f"{name}.svg"), "w") as f:
            f.write(draw())
    print(f"Wrote {len(SHEET) + len(OPTIONS)} drawings to {out}")
