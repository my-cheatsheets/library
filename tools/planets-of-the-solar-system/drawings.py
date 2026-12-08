"""Simple drawings of the dwarf planets no spacecraft has photographed closely.

Each is shaded as if lit from the upper left. Every id starts with the body's
name, so several pictures can share a page.
"""

W = 200  # viewBox width; the height follows each body's shape


def svg(body, h=W):
    return (f"<svg viewBox='0 0 {W} {h}' xmlns='http://www.w3.org/2000/svg' width='{W}' height='{h}'>"
            f"{body}</svg>")


def disc(pid, light, mid, dark, features="", h=W, shade=0.55):
    """A body lit from the upper left: base gradient, clipped features, then limb shading."""
    ry = h / 2
    shape = f"<ellipse cx='100' cy='{ry:g}' rx='100' ry='{ry:g}'"
    defs = (f"<defs>"
            f"<radialGradient id='{pid}-base' cx='0.4' cy='0.38' r='0.75'>"
            f"<stop offset='0' stop-color='{light}'/><stop offset='0.6' stop-color='{mid}'/>"
            f"<stop offset='1' stop-color='{dark}'/></radialGradient>"
            f"<radialGradient id='{pid}-shade' cx='0.42' cy='0.4' r='0.66'>"
            f"<stop offset='0.55' stop-color='#000' stop-opacity='0'/>"
            f"<stop offset='1' stop-color='#000' stop-opacity='{shade}'/></radialGradient>"
            f"<clipPath id='{pid}-clip'>{shape}/></clipPath></defs>")
    return svg(defs + f"{shape} fill='url(#{pid}-base)'/>"
               f"<g clip-path='url(#{pid}-clip)'>{features}</g>"
               f"{shape} fill='url(#{pid}-shade)'/>", h)


def blobs(spec, colour, opacity=1.0):
    """Soft patches: (x, y, rx, ry, rotation) each."""
    op = f" fill-opacity='{opacity}'" if opacity < 1 else ""
    return "".join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' fill='{colour}'{op}"
                   + (f" transform='rotate({a} {x} {y})'" if a else "") + "/>"
                   for x, y, rx, ry, a in spec)


ART = {}

ART["eris"] = disc("eris", "#ffffff", "#e3e1dc", "#8f8c86",
    blobs([(70, 70, 24, 14, 10), (130, 130, 20, 12, -20)], "#d2cfc8", 0.6), shade=0.5)

# Haumea is an egg about 2,322 x 1,704 x 1,026 km, drawn side on: longest by shortest.
HAU_H = round(W * 1026 / 2322)
ART["haumea"] = disc("haumea", "#ffffff", "#e9ebed", "#8e9296",
    f"<ellipse cx='136' cy='{HAU_H / 2 + 4:.1f}' rx='16' ry='9' fill='#a2564a' fill-opacity='0.7'/>", h=HAU_H, shade=0.5)

ART["makemake"] = disc("makemake", "#e7a888", "#b5694a", "#5e2e1c",
    blobs([(70, 80, 30, 16, 15), (140, 120, 24, 14, -10), (100, 40, 20, 10, 0)], "#d08a66", 0.6), shade=0.5)
