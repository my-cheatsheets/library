"""Draws the join diagrams for the SQL sheet, as SVG with no text.

Two styles, chosen by STYLE in build.py:

- "venn": two overlapping circles, the left and right tables, with the part a join
  returns filled in.
- "rows": two small tables of four rows each, with lines between the rows that match.
  The rows a join returns are filled in.

The backgrounds are transparent and the colours are mid-tones, so they read on the
website's light and dark themes.
"""

FILL = "#4a90d9"      # what the join returns (blue)
FILL_RIGHT = "#e08a3c"  # the right-hand table's rows, in the rows style (orange)
LINE = "#8a8a8a"      # outlines and links (mid grey)

JOINS = ["inner", "left", "right", "full", "cross", "self", "anti"]


def svg(w, h, body):
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}'>{body}</svg>"


# ---- Venn style ----------------------------------------------------------

# Two circles of radius 28, centres 30 apart. They cross at x = 60, y = 36 ± 23.64.
R, CY, LX, RX = 28, 36, 45, 75
TOP, BOT = f"60,{CY - 23.64:.2f}", f"60,{CY + 23.64:.2f}"
LENS = f"M{TOP} A{R},{R} 0 0,1 {BOT} A{R},{R} 0 0,1 {TOP} Z"
LEFT_ONLY = f"M{TOP} A{R},{R} 0 1,0 {BOT} A{R},{R} 0 0,1 {TOP} Z"
RIGHT_ONLY = f"M{TOP} A{R},{R} 0 1,1 {BOT} A{R},{R} 0 0,0 {TOP} Z"


def circle(cx, fill="none"):
    return f"<circle cx='{cx}' cy='{CY}' r='{R}' fill='{fill}'/>"


def outlines():
    return (f"<g fill='none' stroke='{LINE}' stroke-width='1.5'>"
            f"<circle cx='{LX}' cy='{CY}' r='{R}'/><circle cx='{RX}' cy='{CY}' r='{R}'/></g>")


def venn(join):
    if join == "cross":
        return rows("cross")  # every row with every row: circles can't show it
    if join == "self":
        return rows("self")
    parts = {
        "inner": [LENS],
        "left": [LEFT_ONLY, LENS],
        "right": [RIGHT_ONLY, LENS],
        "full": [LEFT_ONLY, LENS, RIGHT_ONLY],
        "anti": [LEFT_ONLY],
    }[join]
    fill = "".join(f"<path d='{d}'/>" for d in parts)
    return svg(120, 72, f"<g fill='{FILL}' fill-opacity='0.8'>{fill}</g>{outlines()}")


# ---- Rows style ----------------------------------------------------------

ROW_Y = [8, 22, 36, 50]
ROW_W, ROW_H = 30, 10
LEFT_X, RIGHT_X = 12, 78
# Left rows 0 and 1 match; left row 1 matches two right rows; left row 2 and
# right row 3 match nothing; left row 3 matches right row 0.
MATCHES = [(0, 0), (1, 1), (1, 2), (3, 0)]


def row(x, y, colour, on):
    fill = colour if on else "none"
    return (f"<rect x='{x}' y='{y}' width='{ROW_W}' height='{ROW_H}' rx='2' fill='{fill}' "
            f"fill-opacity='0.85' stroke='{colour if on else LINE}' stroke-width='1.2'/>")


def link(a, b, dashed=False):
    y1, y2 = ROW_Y[a] + ROW_H / 2, ROW_Y[b] + ROW_H / 2
    x1, x2 = LEFT_X + ROW_W, RIGHT_X
    dash = " stroke-dasharray='2 2'" if dashed else ""
    return f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{LINE}' stroke-width='1.2'{dash}/>"


def rows(join):
    if join == "self":
        # One table: each row points to the row it refers to, in the same table.
        x = 45
        body = "".join(row(x, y, FILL, True) for y in ROW_Y)
        cx = x + ROW_W
        for a, b in [(1, 0), (2, 0), (3, 2)]:
            ya, yb = ROW_Y[a] + ROW_H / 2, ROW_Y[b] + ROW_H / 2
            bulge = cx + 8 + 6 * (a - b)
            body += (f"<path d='M{cx},{ya} C{bulge},{ya} {bulge},{yb} {cx},{yb}' fill='none' "
                     f"stroke='{LINE}' stroke-width='1.2'/>")
            # arrowhead pointing left, into the row referred to
            body += f"<path d='M{cx},{yb} l4,-2.5 v5 Z' fill='{LINE}'/>"
        return svg(120, 68, body)
    left_on = {"inner": {0, 1, 3}, "left": {0, 1, 2, 3}, "right": {0, 1, 3},
               "full": {0, 1, 2, 3}, "cross": {0, 1, 2, 3}, "anti": {2}}[join]
    right_on = {"inner": {0, 1, 2}, "left": {0, 1, 2}, "right": {0, 1, 2, 3},
                "full": {0, 1, 2, 3}, "cross": {0, 1, 2, 3}, "anti": set()}[join]
    if join == "cross":
        links = "".join(link(a, b) for a in range(4) for b in range(4))
    elif join == "anti":
        links = "".join(link(a, b, dashed=True) for a, b in MATCHES)
    else:
        links = "".join(link(a, b) for a, b in MATCHES)
    body = links
    body += "".join(row(LEFT_X, y, FILL, i in left_on) for i, y in enumerate(ROW_Y))
    body += "".join(row(RIGHT_X, y, FILL_RIGHT, i in right_on) for i, y in enumerate(ROW_Y))
    return svg(120, 68, body)


def draw(style, join):
    return (venn if style == "venn" else rows)(join)
