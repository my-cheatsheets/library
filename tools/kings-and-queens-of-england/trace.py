"""Traces a portrait of each monarch into SVG the sheet format allows.

    python3 tools/kings-and-queens-of-england/trace.py            # all
    python3 tools/kings-and-queens-of-england/trace.py henry-viii  # just one
    python3 tools/kings-and-queens-of-england/trace.py --licences  # check each file's licence on Commons

Needs ffmpeg and vtracer (0.6.4 made the committed pictures). Downloads each picture
from Wikimedia Commons into pictures/ (not committed), crops it to the head and
shoulders, traces it, and clips it to a rounded frame. Writes traced/<id>.svg.

Each crop is (left, top, width): fractions of the picture's width and height. The
crop's height follows from the frame's shape, 4 wide by 5 high.

Then run build.py to put them in the sheet.
"""
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURES = os.path.join(HERE, "pictures")
TRACED = os.path.join(HERE, "traced")
AGENT = {"User-Agent": "CheatSheetsLibrary/1.0 (tracing portraits of monarchs)"}
THUMB_WIDTHS = (120, 250, 330, 500, 960)  # the standard thumbnail sizes Commons serves

WIDTH, HEIGHT = 96, 120  # the frame, 4:5, as shown
TRACE_WIDTH, TRACE_HEIGHT = 120, 150  # traced a little larger than shown, so faces keep their eyes
# Tracing settings: speckle (smallest patch kept, in pixels), colour precision (bits per channel) and gradient
# step. Manuscripts are flat colour, so fewer colours do. Paintings need more, or faces turn into blobs.
STYLES = {
    "manuscript": (6, 5, 8),
    "painting": (6, 7, 4),
}
SMOOTH = "median=radius=1"  # evens out gold leaf and canvas texture, so the trace is lighter and faces keep their lines

# id: (file on Wikimedia Commons, (left, top, width) of the crop, style)
SOURCES = {
    # Anglo-Saxon and Danish kings: roundels in a genealogical roll of about 1300, British Library Royal MS 14 B V
    "aethelstan": ("Æthelstan - MS Royal 14 B V.jpg", (0.31, 0.05, 0.32), "manuscript"),
    "edmund-i": ("Edmund I - MS Royal 14 B V.jpg", (0.38, 0.0, 0.32), "manuscript"),
    "eadred": ("Eadred - MS Royal 14 B V.jpg", (0.25, 0.02, 0.44), "manuscript"),
    "eadwig": ("Eadwig - MS Royal 14 B V.jpg", (0.27, 0.03, 0.44), "manuscript"),
    "edgar": ("Edgar - MS Royal 14 B V.jpg", (0.34, 0.03, 0.32), "manuscript"),
    "edward-the-martyr": ("Edward the Martyr - MS Royal 14 B V.jpg", (0.35, 0.0, 0.32), "manuscript"),
    "aethelred-ii": ("Æthelred the Unready - MS Royal 14 B V.jpg", (0.35, 0.03, 0.32), "manuscript"),
    "sweyn": ("Sweyn Forkbeard in the Cambridge University Library.jpg", (0.30, 0.05, 0.42), "manuscript"),
    "edmund-ii": ("Edmund Ironside - MS Royal 14 B V.jpg", (0.34, 0.05, 0.32), "manuscript"),
    "cnut": ("Cnut the Great - MS Royal 14 B V.jpg", (0.32, 0.06, 0.32), "manuscript"),
    "harold-i": ("Harold Harefoot - MS Royal 14 B V.jpg", (0.34, 0.08, 0.32), "manuscript"),
    "harthacnut": ("Harthacnut - MS Royal 14 B V.jpg", (0.29, 0.11, 0.32), "manuscript"),
    "edward-the-confessor": ("Edward the Confessor - MS Royal 14 B V.jpg", (0.33, 0.07, 0.32), "manuscript"),
    "harold-ii": ("Harold Godwinson - MS Royal 14 B V.jpg", (0.34, 0.11, 0.32), "manuscript"),
    # Normans to Plantagenets: manuscripts and church art
    "william-i": ("Bayeux Tapestry William.jpg", (0.18, 0.03, 0.45), "manuscript"),
    "william-ii": ("William II of England Historia Anglorum.png", (0.19, 0.09, 0.5), "manuscript"),
    "henry-i": ("Henry I of England.jpg", (0.35, 0.05, 0.32), "manuscript"),
    "stephen": ("Stepan Paris.jpg", (0.3, 0.1, 0.4), "manuscript"),
    "matilda": ("Empress Matilda.png", (0.15, 0.0, 0.7), "manuscript"),
    "henry-ii": ("BL MS Royal 14 C VII f.9 (Henry II).jpg", (0.27, 0.13, 0.4), "manuscript"),
    "richard-i": ("BL MS Royal 14 C VII f.9 (Richard I) (cropped).jpg", (0.27, 0.02, 0.4), "manuscript"),
    "john": ("BL MS Royal 14 C VII f.9 (John) (cropped).jpg", (0.29, 0.01, 0.4), "manuscript"),
    "henry-iii": ("HenryIII.jpg", (0.375, 0.17, 0.25), "manuscript"),
    "edward-i": ("Edward I - Westminster Abbey Sedilia.jpg", (0.18, 0.0, 0.55), "manuscript"),
    "edward-ii": ("Edward II - British Library Royal 20 A ii f10 (detail).jpg", (0.40, 0.03, 0.3), "manuscript"),
    "edward-iii": ("Edward III of England (Order of the Garter).jpg", (0.33, 0.07, 0.36), "manuscript"),
    "richard-ii": ("The Westminster Portrait of Richard II of England (1390s).jpg", (0.33, 0.08, 0.32), "painting"),
    "henry-iv": ("Illumination of Henry IV (cropped).jpg", (0.22, 0.06, 0.5), "manuscript"),
    "henry-v": ("Henry V Miniature.jpg", (0.2, 0.1, 0.55), "manuscript"),
    "henry-vi": ("Henry VI of England, Shrewsbury book.jpg", (0.28, 0.05, 0.45), "manuscript"),
    "edward-iv": ("Edward IV Plantagenet.jpg", (0.37, 0.08, 0.56), "painting"),
    "edward-v": ("King Edward V from NPG.jpg", (0.17, 0.05, 0.6), "painting"),
    "richard-iii": ("Richard III portrait.jpg", (0.17, 0.14, 0.55), "painting"),
    # Tudors onwards: paintings, then photographs
    "henry-vii": ("Enrique VII de Inglaterra, por un artista anónimo.jpg", (0.2, 0.07, 0.65), "painting"),
    "henry-viii": ("After Hans Holbein the Younger - Portrait of Henry VIII - Google Art Project.jpg", (0.34, 0.08, 0.3), "painting"),
    "edward-vi": ("Circle of William Scrots Edward VI of England.jpg", (0.26, 0.02, 0.42), "painting"),
    "lady-jane-grey": ("Streathamladyjayne.jpg", (0.26, 0.02, 0.4), "painting"),
    "mary-i": ("Anthonis Mor 001.jpg", (0.3, 0.02, 0.42), "painting"),
    "elizabeth-i": ("Elizabeth I in coronation robes.jpg", (0.26, 0.0, 0.45), "painting"),
    "james-i": ("JamesIEngland.jpg", (0.35, 0.02, 0.34), "painting"),
    "charles-i": ("King Charles I after original by van Dyck.jpg", (0.33, 0.06, 0.34), "painting"),
    "oliver-cromwell": ("Oliver Cromwell by Samuel Cooper.jpg", (0.22, 0.02, 0.55), "painting"),
    "richard-cromwell": ("Richard Cromwell (1626-1712), by Gerard Soest.jpg", (0.24, 0.15, 0.42), "painting"),
    "charles-ii": ("King Charles II by John Michael Wright or studio.jpg", (0.26, 0.11, 0.36), "painting"),
    "james-ii": ("James II by Peter Lely.jpg", (0.28, 0.05, 0.45), "painting"),
    "mary-ii": ("Mary II - Kneller 1690.jpg", (0.33, 0.06, 0.28), "painting"),
    "william-iii": ("King William III of England.jpg", (0.35, 0.05, 0.3), "painting"),
    "anne": ("Closterman, John - Queen Anne - NPG 215.jpg", (0.31, 0.02, 0.36), "painting"),
    "george-i": ("George I, 1660 - 1727. Reigned 1714 - 1727.jpg", (0.35, 0.12, 0.3), "painting"),
    "george-ii": ("Studio of John Shackleton (d. 1767) - George II (1683-1760) - RCIN 405310 - Royal Collection.jpg", (0.37, 0.15, 0.32), "painting"),
    "george-iii": ("Nathaniel Dance-Holland (1735-1811) - George III (1738–1820) - 138273 - National Trust.jpg", (0.335, 0.12, 0.3), "painting"),
    "george-iv": ("Thomas Lawrence (1769-1830) - George IV (1762-1830) - RCIN 405918 - Royal Collection.jpg", (0.37, 0.15, 0.3), "painting"),
    "william-iv": ("WilliamIVbyBeechey 2.jpg", (0.33, 0.08, 0.32), "painting"),
    "victoria": ("Queen Victoria - Winterhalter 1859.jpg", (0.32, 0.17, 0.3), "painting"),
    "edward-vii": ("King Edward VII by Sir (Samuel) Luke Fildes.jpg", (0.42, 0.18, 0.24), "painting"),
    "george-v": ("Frederick Howard Michael (1865–1936) - George V (1865–1936) (copy after Samuel Luke Fildes) - 0-775 - Government Art Collection.jpg", (0.345, 0.2, 0.22), "painting"),
    "edward-viii": ("Prince-Edward-Duke-of-Windsor-King-Edward-VIII (cropped).jpg", (0.06, 0.03, 0.84), "painting"),
    "george-vi": ("HM King George VI in MRAF uniform.jpg", (0.18, 0.02, 0.72), "painting"),
    "elizabeth-ii": ("Elizabeth II greets NASA GSFC employees, May 8, 2007 edit-cropped.jpg", (0.3, 0.12, 0.55), "painting"),
    "charles-iii": ("Charles III 2025-09-17-11-16-47 (full height) 01.jpg", (0.255, 0.045, 0.5), "painting"),
}


def fetch(url, tries=6):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT)) as response:
                return response.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            time.sleep(15 * (attempt + 1))  # Wikimedia limits quick repeated requests


def picture(name):
    """The picture, downloaded once: a standard-size thumbnail, or the original if it's smaller."""
    path = os.path.join(PICTURES, f"{name}.img")
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        os.makedirs(PICTURES, exist_ok=True)
        api = "https://commons.wikimedia.org/w/api.php?"
        title = "File:" + SOURCES[name][0]
        q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "size", "titles": title})
        width = next(iter(json.loads(fetch(api + q))["query"]["pages"].values()))["imageinfo"][0]["width"]
        # Commons throttles originals, so ask for the largest standard thumbnail narrower than the original.
        thumb = max(w for w in THUMB_WIDTHS if w < width)
        time.sleep(2)
        q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url",
                                    "iiurlwidth": thumb, "titles": title})
        url = next(iter(json.loads(fetch(api + q))["query"]["pages"].values()))["imageinfo"][0]["thumburl"]
        time.sleep(2)
        data = fetch(url)
        with open(path, "wb") as f:
            f.write(data)
        time.sleep(4)
    return path


def size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], check=True, capture_output=True, text=True).stdout
    w, h = out.strip().split("\n")[0].split(",")[:2]
    return int(w), int(h)


def trace(name):
    src = picture(name)
    _, (left, top, width), style = SOURCES[name]
    speckle, precision, gradient = STYLES[style]
    w, h = size(src)
    cw = round(w * width)
    ch = min(round(cw * HEIGHT / WIDTH), h - round(h * top))
    cw = round(ch * WIDTH / HEIGHT)
    if round(w * left) + cw > w:
        sys.exit(f"{name}: the crop runs off the picture")
    cx, cy = round(w * left), round(h * top)
    os.makedirs(TRACED, exist_ok=True)
    png = os.path.join(TRACED, f"{name}.png")
    raw = os.path.join(TRACED, f"{name}.raw.svg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src,
                    "-vf", f"crop={cw}:{ch}:{cx}:{cy},scale={TRACE_WIDTH}:{TRACE_HEIGHT}:flags=area" + (f",{SMOOTH}" if SMOOTH else ""), "-frames:v", "1", png], check=True)
    subprocess.run(["vtracer", "--input", png, "--output", raw,
                    "--colormode", "color", "--hierarchical", "stacked", "--mode", "spline",
                    "--filter_speckle", str(speckle), "--color_precision", str(precision), "--gradient_step", str(gradient),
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
    svg = (f"<svg viewBox='0 0 {TRACE_WIDTH} {TRACE_HEIGHT}' xmlns='http://www.w3.org/2000/svg' width='{WIDTH}' height='{HEIGHT}'>"
           f"<defs><clipPath id='{name}-frame'><rect width='{TRACE_WIDTH}' height='{TRACE_HEIGHT}' rx='10'/></clipPath></defs>"
           f"<g clip-path='url(#{name}-frame)'>{''.join(paths)}</g></svg>")
    with open(os.path.join(TRACED, f"{name}.svg"), "w") as f:
        f.write(svg)
    return len(svg)


def licences():
    """Each file's licence and author, from Commons, as JSON."""
    out = {}
    files = {source[0]: name for name, source in SOURCES.items()}
    titles = list(files)
    for i in range(0, len(titles), 40):
        q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata",
                                    "titles": "|".join("File:" + t for t in titles[i:i + 40])})
        d = json.loads(fetch("https://commons.wikimedia.org/w/api.php?" + q))
        back = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"].values():
            m = p.get("imageinfo", [{}])[0].get("extmetadata", {})
            title = back.get(p["title"], p["title"])[5:]
            clean = lambda k: re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m.get(k, {}).get("value", ""))).strip()
            out[files[title]] = {"file": title, "licence": clean("LicenseShortName"), "artist": clean("Artist")[:120],
                                 "date": clean("DateTimeOriginal")[:80], "description": clean("ImageDescription")[:200]}
        time.sleep(4)
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["--licences"]:
        print(json.dumps(licences(), indent=1, ensure_ascii=False))
        sys.exit()
    total = biggest = 0
    for name in sys.argv[1:] or SOURCES:
        n = trace(name)
        total += n
        biggest = max(biggest, n)
        print(f"{name:22} {n / 1024:.0f} KB")
    print(f"total {total / 1024:.0f} KB, largest {biggest / 1024:.0f} KB")
