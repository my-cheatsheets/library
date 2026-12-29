"""Builds the Planets of the Solar System sheet: sheet.json and about.json.

    python3 tools/planets-of-the-solar-system/build.py

Edit the text here, then run it. The pictures come from traced/ and traced-small/
(see trace.py) and drawings.py.
"""
import json, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "planets-of-the-solar-system")

# Equatorial diameters, km (NASA planetary fact sheet)
DIAM = {"mercury": 4879, "venus": 12104, "earth": 12756, "mars": 6792,
        "jupiter": 142984, "saturn": 120536, "uranus": 51118, "neptune": 49528,
        # Dwarf planets. Haumea is an egg about 2,322 x 1,704 x 1,026 km: its longest axis sets its width.
        "pluto": 2377, "ceres": 939, "eris": 2326, "haumea": 2322, "makemake": 1430}

# Images. Each entry shows its body at the same size; two scale entries show the true sizes.
# Traced: NASA photos vectorised by trace.py. Eris, Haumea and Makemake have never been
# photographed closely, so they use the simple drawings in drawings.py.
sys.path.insert(0, HERE)
import drawings

ENTRY_PX = 343  # Jupiter's width on a small phone; every entry's image is this wide
TRACED_DIR = os.path.join(HERE, "traced")
ROW_DIR = os.path.join(HERE, "traced-small")  # lighter traces: the scale rows show each body small

TRACED_FROM = {
    "mercury": ("MESSENGER", "NASA/Johns Hopkins University Applied Physics Laboratory/Carnegie Institution of Washington", "https://commons.wikimedia.org/wiki/File:Mercury_in_color_-_Prockter07-edit1.jpg"),
    "venus": ("Mariner 10", "NASA/JPL-Caltech", "https://photojournal.jpl.nasa.gov/catalog/PIA23791"),
    "earth": ("the crew of Apollo 17", "NASA", "https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg"),
    "mars": ("the Viking orbiters", "NASA/USGS", "https://photojournal.jpl.nasa.gov/catalog/PIA04304"),
    "jupiter": ("Cassini", "NASA/JPL/University of Arizona", "https://photojournal.jpl.nasa.gov/catalog/PIA02873"),
    "saturn": ("Cassini", "NASA/JPL/Space Science Institute", "https://photojournal.jpl.nasa.gov/catalog/PIA11141"),
    "uranus": ("Voyager 2", "NASA/JPL-Caltech", "https://commons.wikimedia.org/wiki/File:Uranus2.jpg"),
    "neptune": ("Voyager 2", "NASA/JPL", "https://photojournal.jpl.nasa.gov/catalog/PIA01492"),
    "pluto": ("New Horizons", "NASA/Johns Hopkins University Applied Physics Laboratory/Southwest Research Institute", "https://commons.wikimedia.org/wiki/File:Pluto_in_True_Color_-_High-Res.jpg"),
    "ceres": ("Dawn", "NASA/JPL-Caltech/UCLA/MPS/DLR/IDA", "https://photojournal.jpl.nasa.gov/catalog/PIA19562"),
}


def traced(folder, pid):
    return open(os.path.join(folder, f"{pid}.svg")).read() if pid in TRACED_FROM else drawings.ART[pid]


def view_box(s):
    m = re.search(r"viewBox='0 0 ([\d.]+) ([\d.]+)'", s)
    return float(m.group(1)), float(m.group(2))


def retag(s, suffix):
    """Give every id in an SVG a suffix, so a copy can sit in a composite."""
    for i in re.findall(r"id='([^']+)'", s):
        s = s.replace(f"id='{i}'", f"id='{i}{suffix}'").replace(f"url(#{i})", f"url(#{i}{suffix})")
    return s


def scale_row(bodies, km_per_unit, gap_km, suffix):
    """Bodies side by side on one scale, centred on a common line."""
    art = {b: traced(ROW_DIR, b) for b in bodies}
    widths = [DIAM[b] / km_per_unit for b in bodies]
    heights = [w * view_box(art[b])[1] / view_box(art[b])[0] for b, w in zip(bodies, widths)]
    gap = gap_km / km_per_unit
    total_w = sum(widths) + gap * (len(bodies) + 1)
    total_h = max(heights) + 2 * gap
    x, parts = gap, []
    for b, w, h in zip(bodies, widths, heights):
        inner = retag(art[b], suffix).replace(" xmlns='http://www.w3.org/2000/svg'", "")
        inner = re.sub(r"width='[\d.]+' height='[\d.]+'",
                       f"x='{x:.2f}' y='{(total_h - h) / 2:.2f}' width='{w:.2f}' height='{h:.2f}'", inner, count=1)
        parts.append(inner)
        x += w + gap
    return (f"<svg viewBox='0 0 {total_w:.1f} {total_h:.1f}' xmlns='http://www.w3.org/2000/svg' "
            f"width='{total_w:.1f}' height='{total_h:.1f}'>{''.join(parts)}</svg>")


def alt(pid, name):
    if pid in TRACED_FROM:
        return f"{name}, traced from a NASA photo taken by {TRACED_FROM[pid][0]}"
    return f"{name}, a simple drawing: no spacecraft has photographed it closely"


MOONS_AS_OF = "June 2026"

PLANETS = [
    ("mercury", "Mercury", ["First planet", "Planet 1"], [
        "4,879 km across, 0.38 × Earth",
        "57.9 million km from the Sun, 0.39 AU",
        "Year: 88 Earth days",
        "Day: 59 Earth days to spin once",
        "Moons: none",
        "Gravity: 0.38 × Earth",
    ], [
        "The smallest planet, only a little bigger than our Moon.",
        "It has almost no air to hold heat, so it swings from about 430 °C in sunlight to about −180 °C at night.",
        "Its spin and its orbit fit together oddly: from one sunrise to the next takes 176 Earth days, two of its years.",
        "Sunlight takes about 3 minutes to reach it.",
    ]),
    ("venus", "Venus", ["Second planet", "Planet 2", "Morning star", "Evening star"], [
        "12,104 km across, 0.95 × Earth",
        "108.2 million km from the Sun, 0.72 AU",
        "Year: 225 Earth days",
        "Day: 243 Earth days to spin once, backwards",
        "Moons: none",
        "Gravity: 0.91 × Earth",
    ], [
        "Its day is longer than its year: it spins once in 243 Earth days, but goes round the Sun in 225.",
        "It spins the opposite way to most planets, so the Sun rises in the west. Sunrise to sunrise takes 117 Earth days.",
        "The hottest planet, at about 465 °C, though Mercury is closer to the Sun. Thick clouds of carbon dioxide trap the heat.",
        "After the Moon, the brightest thing in the night sky, seen low in the west after sunset or the east before dawn.",
        "Sunlight takes about 6 minutes to reach it.",
    ]),
    ("earth", "Earth", ["Third planet", "Planet 3"], [
        "12,756 km across",
        "149.6 million km from the Sun, 1 AU",
        "Year: 365.25 days",
        "Day: 24 hours",
        "Moons: 1, the Moon",
        "Gravity: 9.8 m/s²",
    ], [
        "The only place known to have life, and the only planet with liquid water on its surface, covering about 71% of it.",
        "The Moon is about a quarter of Earth's width, large for a moon compared with its planet.",
        "Sunlight takes about 8 minutes 20 seconds to reach us.",
    ]),
    ("mars", "Mars", ["Fourth planet", "Planet 4", "Red planet"], [
        "6,792 km across, 0.53 × Earth",
        "228.0 million km from the Sun, 1.52 AU",
        "Year: 687 Earth days",
        "Day: 24 hours 37 minutes",
        "Moons: 2, Phobos and Deimos",
        "Gravity: 0.38 × Earth",
    ], [
        "Red because its dust is rich in iron oxide, the same stuff as rust.",
        "Olympus Mons, the tallest volcano in the solar system, is about 22 km high, two and a half times the height of Everest.",
        "Its day is only a little longer than ours, and it has seasons, because its axis is tilted much like Earth's.",
        "Sunlight takes about 13 minutes to reach it.",
    ]),
    ("jupiter", "Jupiter", ["Fifth planet", "Planet 5", "Gas giant"], [
        "142,984 km across, 11.2 × Earth",
        "778.5 million km from the Sun, 5.20 AU",
        "Year: 11.9 Earth years",
        "Day: 9.9 hours",
        f"Moons: 115 known, as of {MOONS_AS_OF}",
        "Gravity: 2.36 × Earth",
    ], [
        "The biggest planet. It has more than twice the mass of all the other planets put together, and the volume of about 1,300 Earths.",
        "The Great Red Spot is a storm wider than Earth, and has been watched for more than 150 years.",
        "Its four largest moons were found by Galileo in 1610. One of them, Ganymede, is the largest moon in the solar system and is bigger than Mercury.",
        "It spins faster than any other planet, giving it the shortest day.",
        "Sunlight takes about 43 minutes to reach it.",
    ]),
    ("saturn", "Saturn", ["Sixth planet", "Planet 6", "Ringed planet", "Gas giant"], [
        "120,536 km across, 9.45 × Earth",
        "1,432 million km from the Sun, 9.57 AU",
        "Year: 29.4 Earth years",
        "Day: 10.7 hours",
        f"Moons: 293 known, as of {MOONS_AS_OF}",
        "Gravity: 0.92 × Earth",
    ], [
        "Its rings are made of countless pieces of ice and rock. They stretch over 270,000 km across, but are mostly only about 10 metres thick. In the picture they're seen almost edge-on, as a thin line across the planet.",
        "The least dense planet: on average lighter than water.",
        "It has more known moons than all the other planets together. Titan, the largest, has a thick atmosphere and lakes of liquid methane.",
        "Sunlight takes about 1 hour 20 minutes to reach it.",
    ]),
    ("uranus", "Uranus", ["Seventh planet", "Planet 7", "Ice giant"], [
        "51,118 km across, 4.0 × Earth",
        "2,867 million km from the Sun, 19.2 AU",
        "Year: 84 Earth years",
        "Day: 17.2 hours, spinning backwards",
        f"Moons: 29 known, as of {MOONS_AS_OF}",
        "Gravity: 0.89 × Earth",
    ], [
        "Tipped right over on its side, so it rolls round the Sun. Each pole has about 42 years of daylight, then 42 years of night.",
        "The first planet found with a telescope, by William Herschel in 1781.",
        "Its blue-green colour comes from methane in its atmosphere. It also has faint, dark rings.",
        "Sunlight takes about 2 hours 40 minutes to reach it.",
    ]),
    ("neptune", "Neptune", ["Eighth planet", "Planet 8", "Ice giant"], [
        "49,528 km across, 3.9 × Earth",
        "4,515 million km from the Sun, 30.2 AU",
        "Year: 165 Earth years",
        "Day: 16.1 hours",
        f"Moons: 16 known, as of {MOONS_AS_OF}",
        "Gravity: 1.12 × Earth",
    ], [
        "The windiest planet, with winds of up to about 2,000 km/h, faster than any on Earth.",
        "Found in 1846 by working out where it must be from the way it tugged on Uranus, then looking there.",
        "Triton, its largest moon, orbits backwards, against Neptune's spin, and may be a captured dwarf planet.",
        "It finished its first full orbit since its discovery in 2011.",
        "Sunlight takes about 4 hours 10 minutes to reach it.",
    ]),
]

DWARFS = [
    ("pluto", "Pluto", [], [
        "2,377 km across, 0.19 × Earth",
        "5.9 billion km from the Sun on average, 39.5 AU",
        "Year: 248 Earth years",
        "Day: 6.4 Earth days",
        "Moons: 5 known, the largest is Charon",
        "Gravity: 0.06 × Earth",
    ], [
        "Found in 1930 by Clyde Tombaugh, and counted as the ninth planet until 2006.",
        "NASA's New Horizons flew past in 2015 and found a huge, pale, heart-shaped plain of nitrogen ice.",
        "Charon is half Pluto's width and an eighth of its mass, so big that the two circle a point in the space between them, rather than Charon simply circling Pluto. That point, their shared centre of mass, is called the barycentre.",
    ]),
    ("ceres", "Ceres", [], [
        "939 km across, 0.07 × Earth",
        "414 million km from the Sun, 2.77 AU",
        "Year: 4.6 Earth years",
        "Day: 9.1 hours",
        "Moons: none",
        "Gravity: 0.03 × Earth",
    ], [
        "The largest object in the asteroid belt, between Mars and Jupiter, and the only dwarf planet in the inner solar system.",
        "Found in 1801, and called a planet for about 50 years, then an asteroid, then a dwarf planet from 2006.",
        "NASA's Dawn orbited it from 2015 to 2018. The bright spots in its craters are salt left by salty water from below.",
    ]),
    ("eris", "Eris", [], [
        "About 2,326 km across, 0.18 × Earth",
        "10.1 billion km from the Sun on average, 68 AU",
        "Year: 557 Earth years",
        "Day: about 16 Earth days",
        "Moons: 1, Dysnomia",
        "Gravity: 0.08 × Earth",
    ], [
        "Found in 2005. It's almost the same width as Pluto but about a quarter heavier, and its discovery led to the 2006 definition of a planet.",
        "Its moon Dysnomia keeps one face of Eris turned towards it, which makes Eris's day as long as the moon's orbit.",
        "Its long, tilted orbit takes it from about 38 AU to 98 AU from the Sun.",
    ]),
    ("haumea", "Haumea", [], [
        "About 2,300 × 1,700 × 1,000 km, stretched into an egg shape by its fast spin",
        "6.5 billion km from the Sun on average, 43 AU",
        "Year: 284 Earth years",
        "Day: 3.9 hours",
        "Moons: 2, Hiʻiaka and Namaka",
        "Gravity: about 0.04 × Earth",
    ], [
        "It spins once every four hours, faster than any other known body of its size in the solar system.",
        "In 2017 it was found to have a ring, the first found round a dwarf planet.",
        "Named after a Hawaiian goddess of birth, and its moons after two of her daughters.",
    ]),
    ("makemake", "Makemake", [], [
        "About 1,430 km across, 0.11 × Earth",
        "6.8 billion km from the Sun on average, 45.8 AU",
        "Year: 305 Earth years",
        "Day: 22.8 hours",
        "Moons: 1 known",
        "Gravity: about 0.05 × Earth",
    ], [
        "Found in 2005, shortly after Easter, and named after the creator god of the people of Easter Island, Rapa Nui.",
        "Its surface is reddish-brown, covered in frozen methane.",
        "Its small, dark moon was spotted by the Hubble Space Telescope, and announced in 2016.",
    ]),
]


LIGHT = ["Mercury: 3 minutes", "Venus: 6 minutes", "Earth: 8 minutes 20 seconds", "Mars: 13 minutes",
         "Jupiter: 43 minutes", "Saturn: 1 hour 20 minutes", "Uranus: 2 hours 40 minutes", "Neptune: 4 hours 10 minutes"]


# Dwarf planets in order of average distance from the Sun.
DWARF_ORDER = ["ceres", "pluto", "haumea", "makemake", "eris"]
DWARFS.sort(key=lambda d: DWARF_ORDER.index(d[0]))

def texts(lines):
    return [{"steps": LIGHT} if t == "STEPS" else {"text": t} for t in lines]


def figures(a):
    return [a[0], a[1], f"{a[2]}. {a[3]}", f"{a[4]}. {a[5]}"]


def entry(pid, label, alt, answer, detail, image=False):
    e = {"id": pid, "label": label}
    if alt:
        e["alt"] = alt
    e["answer"] = ([{"image": f"planet-{pid}"}] if image else []) + texts(answer)
    e["detail"] = texts(detail)
    return e


PLANET_IDS = [p[0] for p in PLANETS]

WHAT_IS_A_PLANET = entry("what-is-a-planet", "What makes a planet a planet", ["Definition of a planet", "IAU definition"], [
    "It orbits the Sun",
    "It's massive enough for its own gravity to pull it round",
    "It has cleared other objects out of the region of its orbit",
], [
    "This is the International Astronomical Union's definition, from 2006.",
    "A dwarf planet passes the first two tests but not the third, and isn't a moon.",
    "Planets round other stars are called exoplanets. Thousands have been found.",
])

SCALE_PLANETS = {
    "id": "planets-to-scale", "label": "The planets to scale", "alt": ["Sizes compared", "Planet sizes"],
    "answer": [{"image": "scale-planets"}, {"text": "Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune"}],
    "detail": texts([
        "Jupiter is 11 times as wide as Earth, and Earth is less than 3 times as wide as Mercury.",
        "Saturn's rings are left out, so its width is the planet's own. With them, it would be wider than Jupiter.",
        "Only the sizes are to scale. The distances between them are far greater: Earth is about 11,700 times its own width from the Sun.",
        "Distances in the solar system are measured in astronomical units (AU). One AU is Earth's average distance from the Sun, about 149.6 million km.",
        "Mercury is 0.39 AU from the Sun, Jupiter 5.2 AU and Neptune 30 AU, so Neptune is 30 times as far out as Earth. Sunlight takes about 8 minutes 20 seconds to travel 1 AU.",
        "The pictures are traced from NASA photos.",
    ]),
}

SCALE_DWARFS = {
    "id": "dwarf-planets-to-scale", "label": "The dwarf planets to scale", "alt": ["Dwarf planet sizes"],
    "answer": [{"image": "scale-dwarf-planets"}, {"text": "Earth, then Ceres, Pluto, Haumea, Makemake and Eris"}],
    "detail": texts([
        "Drawn ten times larger than the planets' scale, so Earth here is ten times its size there.",
        "Pluto and Eris are almost the same width, about a fifth of Earth's. Ceres is under a tenth.",
        "Ceres and Pluto are traced from NASA photos. Haumea, Makemake and Eris have never been photographed closely, so they're simple drawings.",
    ]),
}

# The sheet's ID is made once, then kept, so a build never changes it (spec 75).
SHEET_PATH = os.path.join(SHEET_DIR, "sheet.json")
SHEET_ID = str(uuid.uuid4())
if os.path.exists(SHEET_PATH):
    with open(SHEET_PATH, encoding="utf-8") as f:
        SHEET_ID = json.load(f).get("id", SHEET_ID)

sheet = {
    "schemaVersion": 1,
    "id": SHEET_ID,
    "title": "Planets of the Solar System",
    "description": "The eight planets from Mercury to Neptune and the five dwarf planets, each with a picture and its size, distance from the Sun, year, day, moons and gravity and a few facts, their sizes compared, why Pluto was reclassified, a way to remember the order, and how far away it all is.",
    "tags": ["space", "astronomy", "solar system", "kids", "moons"],
    "images": [
        {"id": "scale-planets", "svg": scale_row(PLANET_IDS, 1000, 4000, "-row"),
         "description": "The eight planets side by side, to scale, traced from NASA photos", "size": "fill"},
        {"id": "scale-dwarf-planets", "svg": scale_row(["earth", "ceres", "pluto", "haumea", "makemake", "eris"], 100, 400, "-drow"),
         "description": "Earth and the five dwarf planets side by side, to scale", "size": "fill"},
    ] + [
        {"id": f"planet-{pid}", "svg": traced(TRACED_DIR, pid), "description": alt(pid, name),
         "size": f"{ENTRY_PX}px", "position": "centre"}
        for pid, name, *_ in PLANETS + DWARFS
    ],
    "sections": [
        {"id": "planets", "title": "The planets, from the Sun outwards",
         "entries": [WHAT_IS_A_PLANET, SCALE_PLANETS] + [entry(p[0], p[1], p[2], figures(p[3]), p[4], image=True) for p in PLANETS]},
        {"id": "dwarf-planets", "title": "Dwarf planets",
         "entries": [SCALE_DWARFS] + [entry(d[0], d[1], d[2], figures(d[3]), d[4], image=True) for d in DWARFS] + [
             entry("pluto-reclassified", "Why Pluto isn't a planet", ["Pluto demoted", "Pluto reclassified"], [
                 "In 2006 the International Astronomical Union defined a planet for the first time, and Pluto didn't fit",
             ], [
                 "Astronomers had found more and more icy bodies beyond Neptune, in the Kuiper belt. Then, in 2005, Eris turned out to be heavier than Pluto.",
                 "Either Eris and others like it would be planets too, or a planet needed a definition that left them out. On 24 August 2006 the IAU chose the definition.",
                 "Pluto is round and orbits the Sun, but it shares its part of space with many other Kuiper belt objects, so it became a dwarf planet.",
             ]),
         ]},
        {"id": "extras", "title": "Order and scale",
         "entries": [
             entry("mnemonic", "Remembering the order", ["Mnemonic", "Order of the planets"], [
                 "My Velvet Elephant Makes Jam Sandwiches Using Nuts",
             ], [
                 "Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune.",
                 "The first four are small and rocky. The last four are giants, Jupiter and Saturn mostly gas, Uranus and Neptune mostly ices.",
             ]),
             entry("light-time", "How long sunlight takes to arrive", ["Light time", "Speed of light"], [
                 "8 minutes 20 seconds to reach Earth, and over 4 hours to reach Neptune",
             ], [
                 "STEPS",
                 "Light travels about 300,000 km every second. These are at each planet's average distance from the Sun.",
                 "Pluto is about 5 and a half light-hours away. The nearest star after the Sun, Proxima Centauri, is about 4.2 light-years away.",
             ]),
             entry("scale-model", "If the Sun were a football", ["Scale model", "How big is the solar system"], [
                 "With a Sun 22 cm across, Earth would be a peppercorn 2 mm wide, 24 metres away",
             ], [
                 "On the same scale, Jupiter would be a marble 2 cm wide, 120 metres away, and Neptune a bead 8 mm wide, 700 metres away.",
                 "The Sun is about 109 times Earth's width, and has the volume of about 1.3 million Earths.",
             ]),
         ]},
    ],
}

ABOUT = {
    "group": "Science",
    "licence": "CC-BY-4.0",
    "credits": [
        {"text": "Planetary figures: NASA Goddard Space Flight Center, Planetary Fact Sheet",
         "url": "https://nssdc.gsfc.nasa.gov/planetary/factsheet/"},
        {"text": "Figures for the Sun: NASA Goddard Space Flight Center, Sun Fact Sheet",
         "url": "https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html"},
    ] + [
        {"text": f"Picture of {pid.title()}, traced from a photo taken by {craft}: {who}", "url": url}
        for pid, (craft, who, url) in TRACED_FROM.items()
    ],
}

# The preview is picked by hand, in about.json, so a build keeps it.
ABOUT_PATH = os.path.join(SHEET_DIR, "about.json")
if os.path.exists(ABOUT_PATH):
    with open(ABOUT_PATH) as f:
        previous = json.load(f)
    if "preview" in previous:
        ABOUT["preview"] = previous["preview"]

for name, data in [("sheet.json", sheet), ("about.json", ABOUT)]:
    with open(os.path.join(SHEET_DIR, name), "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("wrote", os.path.normpath(os.path.join(SHEET_DIR, name)))
