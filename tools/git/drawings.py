"""Draws the Git sheet's pictures as SVG: commit graphs and the four places work lives.

The sheet format's SVG can't hold <text>, so nothing is labelled: each entry's note says
what the colours and shapes mean. The backgrounds are transparent, so the colours are
mid-tones that read on both the light and the dark theme.

STYLE picks how a commit graph is drawn:
  "before-after"  the history before, an arrow, then the history after (used now)
  "after"         only the history after
"""

STYLE = "before-after"

MAIN = "#3d8bd9"      # blue: commits on main
FEATURE = "#e8833a"   # orange: commits on your branch
MERGE = "#8e6bd1"     # purple: a merge commit
ARROW = "#8a8a8a"     # grey: the "becomes" arrow and the arrows between places
GAP = 34              # distance between commits
R = 8                 # radius of a commit
ROW = 30              # distance between the two rows of a graph
TOP = 26             # room above the top row for the branch flags


def _svg(width, height, body):
    return (f"<svg viewBox='0 0 {width:g} {height:g}' xmlns='http://www.w3.org/2000/svg' "
            f"width='{width:g}' height='{height:g}'>{body}</svg>")


def _line(x1, y1, x2, y2, colour, faded=False):
    extra = " stroke-dasharray='4 3' opacity='0.45'" if faded else ""
    return (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{colour}' "
            f"stroke-width='3' stroke-linecap='round'{extra}/>")


def _commit(x, y, colour, faded=False, copy=False):
    """A commit. A copy (made by a rebase) is a ring; a faded one is left behind."""
    if faded:
        return (f"<circle cx='{x:g}' cy='{y:g}' r='{R}' fill='none' stroke='{colour}' "
                f"stroke-width='2' stroke-dasharray='3 2' opacity='0.55'/>")
    if copy:
        return (f"<circle cx='{x:g}' cy='{y:g}' r='{R}' fill='{colour}' fill-opacity='0.35' "
                f"stroke='{colour}' stroke-width='3'/>")
    return f"<circle cx='{x:g}' cy='{y:g}' r='{R}' fill='{colour}' stroke='{colour}' stroke-width='2'/>"


def _tip(x, y, colour):
    """A small flag above a commit: the branch of that colour points here."""
    return (f"<path d='M{x:g},{y - R - 4:g} L{x - 5:g},{y - R - 12:g} L{x + 5:g},{y - R - 12:g} Z' "
            f"fill='{colour}'/>")


def _becomes(x, y):
    """The grey arrow between "before" and "after"."""
    return (f"<line x1='{x:g}' y1='{y:g}' x2='{x + 26:g}' y2='{y:g}' stroke='{ARROW}' stroke-width='3' "
            f"stroke-linecap='round'/><path d='M{x + 34:g},{y:g} L{x + 24:g},{y - 7:g} L{x + 24:g},{y + 7:g} Z' "
            f"fill='{ARROW}'/>")


def _graph(commits, links, tips, dx=0.0, dy=0.0):
    """Draws links first, so the commits sit on top of them. Positions are in (column, row)."""
    def at(c, r):
        return dx + 14 + c * GAP, dy + TOP + r * ROW
    out = []
    for a, b, colour, faded in links:
        out.append(_line(*at(*a), *at(*b), colour, faded))
    for (c, r), colour, kind in commits:
        out.append(_commit(*at(c, r), colour, faded=kind == "faded", copy=kind == "copy"))
    for (c, r), colour in tips:
        out.append(_tip(*at(c, r), colour))
    return "".join(out)


def _width(columns):
    return 28 + (columns - 1) * GAP


# Each history: (commits, links, tips, columns). A commit is ((column, row), colour, kind).
def _before_diverged():
    commits = [((0, 0), MAIN, ""), ((1, 0), MAIN, ""), ((2, 0), MAIN, ""),
               ((2, 1), FEATURE, ""), ((3, 1), FEATURE, "")]
    links = [((0, 0), (1, 0), MAIN, False), ((1, 0), (2, 0), MAIN, False),
             ((1, 0), (2, 1), FEATURE, False), ((2, 1), (3, 1), FEATURE, False)]
    return commits, links, [((2, 0), MAIN), ((3, 1), FEATURE)], 4


def _before_ahead():
    commits = [((0, 0), MAIN, ""), ((1, 0), MAIN, ""),
               ((2, 1), FEATURE, ""), ((3, 1), FEATURE, "")]
    links = [((0, 0), (1, 0), MAIN, False),
             ((1, 0), (2, 1), FEATURE, False), ((2, 1), (3, 1), FEATURE, False)]
    return commits, links, [((1, 0), MAIN), ((3, 1), FEATURE)], 4


def _after_merge():
    commits = [((0, 0), MAIN, ""), ((1, 0), MAIN, ""), ((2, 0), MAIN, ""),
               ((2, 1), FEATURE, ""), ((3, 1), FEATURE, ""), ((4, 0), MERGE, "")]
    links = [((0, 0), (1, 0), MAIN, False), ((1, 0), (2, 0), MAIN, False),
             ((1, 0), (2, 1), FEATURE, False), ((2, 1), (3, 1), FEATURE, False),
             ((2, 0), (4, 0), MAIN, False), ((3, 1), (4, 0), FEATURE, False)]
    return commits, links, [((4, 0), MAIN), ((3, 1), FEATURE)], 5


def _after_fast_forward():
    commits = [((0, 0), MAIN, ""), ((1, 0), MAIN, ""),
               ((2, 0), FEATURE, ""), ((3, 0), FEATURE, "")]
    links = [((0, 0), (1, 0), MAIN, False), ((1, 0), (2, 0), FEATURE, False),
             ((2, 0), (3, 0), FEATURE, False)]
    # Both branches now point at the same commit: two flags, side by side.
    return commits, links, [((2.84, 0), MAIN), ((3.16, 0), FEATURE)], 4


def _after_rebase():
    commits = [((0, 0), MAIN, ""), ((1, 0), MAIN, ""), ((2, 0), MAIN, ""),
               ((2, 1), FEATURE, "faded"), ((3, 1), FEATURE, "faded"),
               ((3, 0), FEATURE, "copy"), ((4, 0), FEATURE, "copy")]
    links = [((0, 0), (1, 0), MAIN, False), ((1, 0), (2, 0), MAIN, False),
             ((1, 0), (2, 1), FEATURE, True), ((2, 1), (3, 1), FEATURE, True),
             ((2, 0), (3, 0), FEATURE, False), ((3, 0), (4, 0), FEATURE, False)]
    return commits, links, [((2, 0), MAIN), ((4, 0), FEATURE)], 5


def _picture(before, after, style):
    height = TOP + ROW + 14
    a_commits, a_links, a_tips, a_cols = after
    if style == "after":
        return _svg(_width(a_cols), height, _graph(a_commits, a_links, a_tips))
    b_commits, b_links, b_tips, b_cols = before
    left = _width(b_cols)
    arrow_x = left + 8
    right_x = arrow_x + 34 + 14
    body = (_graph(b_commits, b_links, b_tips)
            + _becomes(arrow_x, TOP + ROW / 2)
            + _graph(a_commits, a_links, a_tips, dx=right_x))
    return _svg(right_x + _width(a_cols), height, body)


def merge(style=STYLE):
    return _picture(_before_diverged(), _after_merge(), style)


def fast_forward(style=STYLE):
    return _picture(_before_ahead(), _after_fast_forward(), style)


def rebase(style=STYLE):
    return _picture(_before_diverged(), _after_rebase(), style)


# The four places: a folder (your files), a tray (staging area), a stack of commits
# (your repository) and a cloud (the remote). Arrows right along the top, back along the bottom.

def _folder(x, y):
    return (f"<path d='M{x},{y + 6} h14 l5,6 h25 v30 h-44 Z' fill='{FEATURE}' fill-opacity='0.3' "
            f"stroke='{FEATURE}' stroke-width='3' stroke-linejoin='round'/>")


def _tray(x, y):
    return (f"<path d='M{x},{y + 22} l8,-14 h28 l8,14 v20 h-44 Z' fill='{MERGE}' fill-opacity='0.3' "
            f"stroke='{MERGE}' stroke-width='3' stroke-linejoin='round'/>"
            f"<path d='M{x},{y + 22} h12 l4,7 h12 l4,-7 h12' fill='none' stroke='{MERGE}' "
            f"stroke-width='3' stroke-linejoin='round'/>")


def _stack(x, y):
    cx = x + 22
    out = [f"<line x1='{cx}' y1='{y + 10}' x2='{cx}' y2='{y + 40}' stroke='{MAIN}' stroke-width='3'/>"]
    for cy in (y + 10, y + 25, y + 40):
        out.append(f"<circle cx='{cx}' cy='{cy}' r='6' fill='{MAIN}'/>")
    return "".join(out)


def _cloud(x, y):
    return (f"<path d='M{x + 10},{y + 42} a10,10 0 0,1 0,-20 a12,12 0 0,1 20,-10 "
            f"a11,11 0 0,1 18,8 a9,9 0 0,1 0,22 Z' fill='{ARROW}' fill-opacity='0.3' "
            f"stroke='{ARROW}' stroke-width='3' stroke-linejoin='round'/>")


def _arrow(x1, x2, y):
    """A horizontal arrow from x1 to x2, pointing at x2."""
    head = 8 if x2 > x1 else -8
    return (f"<line x1='{x1}' y1='{y}' x2='{x2 - head}' y2='{y}' stroke='{ARROW}' stroke-width='2.5' "
            f"stroke-linecap='round'/><path d='M{x2},{y} L{x2 - head},{y - 5} L{x2 - head},{y + 5} Z' "
            f"fill='{ARROW}'/>")


def places():
    step = 92
    xs = [6 + i * step for i in range(4)]
    body = _folder(xs[0], 14) + _tray(xs[1], 14) + _stack(xs[2], 14) + _cloud(xs[3], 14)
    for i in range(3):
        body += _arrow(xs[i] + 52, xs[i + 1] - 8, 22)          # add, commit, push
    body += _arrow(xs[3] - 8, xs[0] + 52, 70)                   # pull: back to your files
    return _svg(xs[3] + 60, 80, body)
