"""Traces NASA photos of the planets, Pluto and Ceres into SVG the sheet format allows.

    python3 tools/planets-of-the-solar-system/trace.py [body ...]

Needs ffmpeg and vtracer (0.6.4 made the committed pictures). Downloads each photo
from Wikimedia Commons into photos/ (not committed), crops it to the body's disc,
traces it, and clips the shapes to the disc. Writes two sets:

- traced/: for each entry's own picture, shown 343px wide.
- traced-small/: lighter, for the scale rows, where each body is shown small.

Then run build.py to put them in the sheet.
"""
import os, re, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, "photos")
THUMB = "https://upload.wikimedia.org/wikipedia/commons/thumb"

# Each photo, its file on Commons, and the disc in it: centre and radii, in pixels.
# The credits are in build.py.
SOURCES = {
    "mercury": (f"{THUMB}/d/d9/Mercury_in_color_-_Prockter07-edit1.jpg/960px-Mercury_in_color_-_Prockter07-edit1.jpg", 476, 483, 428, 428),
    "venus": (f"{THUMB}/a/a9/PIA23791-Venus-NewlyProcessedView-20200608.jpg/960px-PIA23791-Venus-NewlyProcessedView-20200608.jpg", 492, 480, 410, 410),
    "earth": (f"{THUMB}/9/97/The_Earth_seen_from_Apollo_17.jpg/960px-The_Earth_seen_from_Apollo_17.jpg", 476, 472, 424, 424),
    "mars": (f"{THUMB}/5/56/Mars_Valles_Marineris.jpeg/960px-Mars_Valles_Marineris.jpeg", 480, 478, 478, 478),
    "jupiter": (f"{THUMB}/5/5a/Jupiter_by_Cassini-Huygens.jpg/960px-Jupiter_by_Cassini-Huygens.jpg", 495, 455, 458, 445),
    # Saturn's disc is small in this wide picture, so it uses a larger copy. The rings cross it edge-on.
    "saturn": (f"{THUMB}/c/c7/Saturn_during_Equinox.jpg/3840px-Saturn_during_Equinox.jpg", 1943, 943, 687, 647),
    "uranus": (f"{THUMB}/3/3d/Uranus2.jpg/960px-Uranus2.jpg", 474, 478, 390, 390),
    "neptune": (f"{THUMB}/5/56/Neptune_Full.jpg/960px-Neptune_Full.jpg", 479, 481, 412, 412),
    "pluto": (f"{THUMB}/e/ef/Pluto_in_True_Color_-_High-Res.jpg/960px-Pluto_in_True_Color_-_High-Res.jpg", 484, 472, 418, 418),
    "ceres": ("https://upload.wikimedia.org/wikipedia/commons/d/d3/PIA19562-Ceres-DwarfPlanet-Dawn-RC3-image19-20150506.jpg", 463, 428, 432, 402),
}

# Detail against size. traced/ is about 1 MB in all, traced-small/ about 430 KB.
SETS = {
    "traced": {"width": 180, "speckle": 8},
    "traced-small": {"width": 110, "speckle": 6},
}
INSET = 0.985  # clip just inside the edge, clear of the black sky


def photo(name):
    path = os.path.join(PHOTOS, f"{name}.jpg")
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        request = urllib.request.Request(SOURCES[name][0], headers={"User-Agent": "CheatSheetsLibrary/1.0 (tracing planet photos)"})
        with urllib.request.urlopen(request) as response, open(path, "wb") as f:
            f.write(response.read())
        time.sleep(3)  # Wikimedia limits quick repeated downloads
    return path


def trace(name, folder, width, speckle):
    _, cx, cy, rx, ry = SOURCES[name]
    height = round(width * ry / rx)
    out = os.path.join(HERE, folder)
    os.makedirs(out, exist_ok=True)
    png = os.path.join(out, f"{name}.png")
    raw = os.path.join(out, f"{name}.raw.svg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", photo(name),
                    "-vf", f"crop={2 * rx}:{2 * ry}:{cx - rx}:{cy - ry},scale={width}:{height}:flags=area", png], check=True)
    subprocess.run(["vtracer", "--input", png, "--output", raw,
                    "--colormode", "color", "--hierarchical", "stacked", "--mode", "spline",
                    "--filter_speckle", str(speckle), "--color_precision", "8", "--gradient_step", "4",
                    "--corner_threshold", "60", "--segment_length", "4", "--splice_threshold", "45",
                    "--path_precision", "0"], check=True, stdout=subprocess.DEVNULL)
    paths = []
    for p in re.findall(r"<path\b[^>]*/>", open(raw).read()):
        d = re.search(r'd="([^"]*)"', p).group(1).strip()
        fill = re.search(r'fill="([^"]*)"', p).group(1)
        t = re.search(r'transform="translate\(([-\d.]+),\s*([-\d.]+)\)"', p)
        attrs = f"d='{d}' fill='{fill}'"
        if t and (float(t.group(1)) or float(t.group(2))):
            attrs += f" transform='translate({t.group(1)} {t.group(2)})'"
        paths.append(f"<path {attrs}/>")
    os.remove(png)
    os.remove(raw)
    hx, hy = width / 2, height / 2
    svg = (f"<svg viewBox='0 0 {width} {height}' xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}'>"
           f"<defs><clipPath id='{name}-disc'><ellipse cx='{hx:g}' cy='{hy:g}' rx='{hx * INSET:.1f}' ry='{hy * INSET:.1f}'/></clipPath></defs>"
           f"<g clip-path='url(#{name}-disc)'>{''.join(paths)}</g></svg>")
    with open(os.path.join(out, f"{name}.svg"), "w") as f:
        f.write(svg)
    return len(svg)


if __name__ == "__main__":
    for name in sys.argv[1:] or SOURCES:
        sizes = [f"{folder} {trace(name, folder, **s) / 1024:.0f} KB" for folder, s in SETS.items()]
        print(f"{name:8}", ", ".join(sizes))
