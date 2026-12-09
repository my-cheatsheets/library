"""Traces the presidents' portraits into SVG the sheet format allows.

    python3 tools/us-presidents/trace.py [--style colour|grey|ink] [--out folder] [person ...]

Needs ffmpeg and vtracer (0.6.4 made the committed pictures). Downloads each portrait from
Wikimedia Commons into photos/ (not committed), crops it to the head and shoulders, and
traces it into traced/. Then run build.py to put them in the sheet.

The portraits, their files on Commons and their licences are in portraits.json. Each one
was checked as public domain, CC0 or CC BY on its Commons page.
"""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, "photos")
PORTRAITS = json.load(open(os.path.join(HERE, "portraits.json")))

# Where the face is in each photo, as fractions of its width and height (the middle of the
# head), and how much of the photo's width to keep. The crop is 3 wide by 4 high.
CROPS = {
    "george-washington": (0.52, 0.28, 0.62), "john-adams": (0.55, 0.27, 0.62),
    "thomas-jefferson": (0.5, 0.27, 0.66), "james-madison": (0.5, 0.25, 0.62),
    "james-monroe": (0.5, 0.25, 0.75), "john-quincy-adams": (0.47, 0.2, 0.75),
    "andrew-jackson": (0.45, 0.2, 0.8), "martin-van-buren": (0.5, 0.2, 0.8),
    "william-henry-harrison": (0.47, 0.22, 0.72), "john-tyler": (0.5, 0.25, 0.7),
    "james-k-polk": (0.33, 0.15, 0.5), "zachary-taylor": (0.5, 0.2, 0.8),
    "millard-fillmore": (0.55, 0.2, 0.78), "franklin-pierce": (0.5, 0.2, 0.85),
    "james-buchanan": (0.5, 0.2, 0.85), "abraham-lincoln": (0.45, 0.25, 0.9),
    "andrew-johnson": (0.5, 0.22, 0.9), "ulysses-s-grant": (0.5, 0.17, 0.55),
    "rutherford-b-hayes": (0.4, 0.18, 0.55), "james-a-garfield": (0.5, 0.2, 0.62),
    "chester-a-arthur": (0.5, 0.25, 0.85), "grover-cleveland": (0.6, 0.25, 0.85),
    "benjamin-harrison": (0.42, 0.2, 0.8), "william-mckinley": (0.5, 0.2, 0.8),
    "theodore-roosevelt": (0.47, 0.22, 0.8), "william-howard-taft": (0.47, 0.2, 0.8),
    "woodrow-wilson": (0.5, 0.2, 0.8), "warren-g-harding": (0.4, 0.18, 0.55),
    "calvin-coolidge": (0.5, 0.25, 0.95), "herbert-hoover": (0.45, 0.2, 0.7),
    "franklin-d-roosevelt": (0.5, 0.22, 0.9), "harry-s-truman": (0.45, 0.23, 0.85),
    "dwight-d-eisenhower": (0.5, 0.22, 0.85), "john-f-kennedy": (0.42, 0.22, 0.8),
    "lyndon-b-johnson": (0.45, 0.2, 0.8), "richard-nixon": (0.5, 0.2, 0.85),
    "gerald-ford": (0.47, 0.2, 0.7), "jimmy-carter": (0.45, 0.22, 0.85),
    "ronald-reagan": (0.48, 0.22, 0.75), "george-h-w-bush": (0.4, 0.2, 0.8),
    "bill-clinton": (0.47, 0.22, 0.85), "george-w-bush": (0.5, 0.2, 0.85),
    "barack-obama": (0.48, 0.15, 0.55), "donald-trump": (0.5, 0.2, 0.8),
    "joe-biden": (0.5, 0.2, 0.8),
}
HEAD_AT = 0.36  # the head's middle sits this far down the crop

# Each style: the size the photo is shrunk to before tracing, and vtracer's settings.
STYLES = {
    # Full colour. Old photos stay sepia or grey, paintings keep their colours.
    "colour": {"width": 112, "filter": "", "args": ["--colormode", "color", "--color_precision", "6", "--gradient_step", "10", "--filter_speckle", "4"]},
    # Shades of grey, so paintings and photos match.
    "grey": {"width": 112, "filter": ",format=gray,format=rgb24", "args": ["--colormode", "color", "--color_precision", "6", "--gradient_step", "10", "--filter_speckle", "4"]},
    # Dark ink only, like a stencil, on a pale card. Each photo's brightness is evened out first.
    "ink": {"width": 128, "filter": ",format=gray,eq=brightness={lift}:contrast=1.4", "args": ["--colormode", "bw", "--filter_speckle", "6"]},
}


def mean_grey(src, crop):
    """The crop's average brightness, 0 to 1."""
    out = subprocess.run(["ffmpeg", "-i", src, "-vf", f"{crop},format=gray,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"YAVG=([\d.]+)", out)[-1]) / 255


def slug(name):
    return name.lower().replace(" ", "-").replace(".", "")


def photo(p):
    path = os.path.join(PHOTOS, f"{slug(p['name'])}.jpg")
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        url = p["download"]
        request = urllib.request.Request(url, headers={"User-Agent": "CheatSheetsLibrary/1.0 (tracing portraits)"})
        with urllib.request.urlopen(request) as response, open(path + ".part", "wb") as f:
            f.write(response.read())
        os.rename(path + ".part", path)
        time.sleep(10)  # Wikimedia limits quick repeated downloads
    return path


def size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], check=True, capture_output=True, text=True).stdout
    w, h = out.strip().split(",")
    return int(w), int(h)


def crop_filter(person, path):
    W, H = size(path)
    cx, cy, keep = CROPS[person]
    w = min(W, round(W * keep))
    h = min(H, round(w * 4 / 3))
    w = round(h * 3 / 4)
    x = min(max(0, round(cx * W - w / 2)), W - w)
    y = min(max(0, round(cy * H - HEAD_AT * h)), H - h)
    return f"crop={w}:{h}:{x}:{y}"


def crop_png(person, out_png, width):
    p = next(p for p in PORTRAITS if slug(p["name"]) == person)
    src = photo(p)
    height = round(width * 4 / 3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf",
                    f"{crop_filter(person, src)},scale={width}:{height}:flags=area", out_png], check=True)
    return src


def trace(person, style, out):
    s = STYLES[style]
    width, height = s["width"], round(s["width"] * 4 / 3)
    os.makedirs(out, exist_ok=True)
    png, raw = os.path.join(out, f"{person}.png"), os.path.join(out, f"{person}.raw.svg")
    p = next(p for p in PORTRAITS if slug(p["name"]) == person)
    src = photo(p)
    crop = crop_filter(person, src)
    filters = s["filter"]
    if "{lift}" in filters:
        filters = filters.replace("{lift}", f"{0.5 - mean_grey(src, crop):.3f}")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf",
                    f"{crop},scale={width}:{height}:flags=area{filters}", png], check=True)
    subprocess.run(["vtracer", "--input", png, "--output", raw, "--hierarchical", "stacked", "--mode", "spline",
                    "--corner_threshold", "60", "--segment_length", "4", "--splice_threshold", "45",
                    "--path_precision", "0", *s["args"]], check=True, stdout=subprocess.DEVNULL)
    paths = []
    for tag in re.findall(r"<path\b[^>]*/>", open(raw).read()):
        d = re.search(r'd="([^"]*)"', tag).group(1).strip()
        fill = re.search(r'fill="([^"]*)"', tag).group(1)
        if style == "ink" and fill.upper() in ("#FFFFFF", "#FFF"):
            continue  # the card behind shows through instead
        t = re.search(r'transform="translate\(([-\d.]+),\s*([-\d.]+)\)"', tag)
        attrs = f"d='{d}'"
        if style != "ink":
            attrs += f" fill='{fill}'"
        if t and (float(t.group(1)) or float(t.group(2))):
            attrs += f" transform='translate({t.group(1)} {t.group(2)})'"
        paths.append(f"<path {attrs}/>")
    os.remove(png)
    os.remove(raw)
    if style == "ink":
        body = f"<rect width='{width}' height='{height}' rx='6' fill='#f4efe4'/><g fill='#2b2520'>{''.join(paths)}</g>"
    else:
        body = f"<defs><clipPath id='{person}-frame'><rect width='{width}' height='{height}' rx='6'/></clipPath></defs><g clip-path='url(#{person}-frame)'>{''.join(paths)}</g>"
    svg = f"<svg viewBox='0 0 {width} {height}' xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}'>{body}</svg>"
    with open(os.path.join(out, f"{person}.svg"), "w") as f:
        f.write(svg)
    return len(svg)


if __name__ == "__main__":
    args = sys.argv[1:]
    style, out = "colour", None
    if "--style" in args:
        i = args.index("--style"); style = args[i + 1]; del args[i:i + 2]
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
    out = out or os.path.join(HERE, "traced")
    total = 0
    for person in args or CROPS:
        n = trace(person, style, out)
        total += n
        print(f"{person:24} {n / 1024:.0f} KB")
    print(f"total {total / 1024:.0f} KB")
