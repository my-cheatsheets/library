"""Builds the Geological Time Scale sheet: sheet.json and about.json.

    python3 tools/geological-time-scale/build.py

Edit the text here, then run it. The dates and colours come from units.py, which check_ics.py
checks against the ICS chart data, and the drawings from drawings.py.
"""
import json, os, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "geological-time-scale")
sys.path.insert(0, HERE)
import drawings, units
from units import CHART_VERSION, EONS, ERAS, PERIODS, EPOCHS

V = CHART_VERSION
EARTH = 4567  # Ma: the start of the Hadean, and so of the scale


# ---------- Formatting ----------

def ma(text):
    """An age as the chart writes it, with a thousands comma: '4031' -> '4,031'."""
    whole, _, frac = text.partition(".")
    whole = f"{int(whole):,}"
    return f"{whole}.{frac}" if frac else whole


def when(start, end):
    """The answer's dates: '358.86 to 298.9 million years ago'."""
    def years(text):  # under a million years: in years
        return f"{round(float(text) * 1e6):,}"
    if end == "0":
        if float(start) < 1:
            return f"{years(start)} years ago to today"
        return f"{ma(start)} million years ago to today"
    if float(end) < 1 <= float(start):
        return f"{ma(start)} million to {years(end)} years ago"
    return f"{ma(start)} to {ma(end)} million years ago"


def lasted(start, end):
    """How long a unit lasted, exact if the chart's figures give it to one decimal place or fewer."""
    span = Decimal(start) - Decimal(end)
    so_far = " so far" if end == "0" else ""
    if span < 1:
        return f"Lasted {int(span * 1000000):,} years{so_far}"
    places = Decimal("1") if span >= 100 else Decimal("0.1") if span >= 10 else Decimal("0.01")
    if span == span.quantize(Decimal("0.1")):
        places = Decimal("0.1")
    shown = span.quantize(places, ROUND_HALF_UP)
    about = "" if shown == span else "about "
    text = f"{shown:,f}".rstrip("0").rstrip(".") if "." in f"{shown}" else f"{shown:,}"
    return f"Lasted {about}{text} million years{so_far}"


def margin_note(unit):
    name, start, margin, *_ = unit
    if margin is None:
        return None
    return f"The chart dates its start to within ±{margin} million years."


def texts(lines):
    return [t if isinstance(t, dict) else {"text": t} for t in lines if t]


def unit_entry(eid, unit, detail, alt=None, extra_answer=()):
    name, start, _, end, *_ = unit
    e = {"id": eid, "label": name}
    if alt:
        e["alt"] = alt
    e["answer"] = texts([when(start, end), lasted(start, end), *extra_answer])
    e["detail"] = texts([*detail, margin_note(unit)])
    return e


def entry(eid, label, answer, detail, alt=None, image=None):
    e = {"id": eid, "label": label}
    if alt:
        e["alt"] = alt
    e["answer"] = ([{"image": image}] if image else []) + texts(answer)
    e["detail"] = texts(detail)
    return e


# ---------- Earth's history squeezed into a year and a day ----------

MONTHS = [("January", 31), ("February", 28), ("March", 31), ("April", 30), ("May", 31), ("June", 30),
          ("July", 31), ("August", 31), ("September", 30), ("October", 31), ("November", 30), ("December", 31)]

# Events for the year and the day: (age in Ma, what happened). Ages are rounded, as the sources give them.
SCALE_EVENTS = [
    (4400, "the oldest known crystals form"),
    (3500, "the oldest widely accepted fossils, mats of microbes"),
    (2400, "oxygen starts to build up in the air"),
    (538.8, "the Cambrian, and the Phanerozoic, begin"),
    (470, "the first plants on land"),
    (231, "the first dinosaurs"),
    (66, "the dinosaurs, except birds, die out"),
    (0.3, "the first modern humans"),
    (0.0117, "the end of the last ice age"),
    (0.001983, "the Romans invade Britain, in AD 43"),
]


def in_year(age):
    """Where an age falls if Earth's history is one 365-day year: date and time."""
    seconds = (EARTH - age) / EARTH * 365 * 86400
    day, rest = divmod(seconds, 86400)
    day = int(day)
    for month, length in MONTHS:
        if day < length:
            break
        day -= length
    return month, day + 1, rest


def year_line(age, what):
    month, day, rest = in_year(age)
    if month == "December" and day == 31:
        to_go = 86400 - rest
        if to_go < 120:
            return f"31 December, {to_go:.0f} seconds before midnight: {what}"
        if to_go < 3600:
            return f"31 December, {to_go / 60:.0f} minutes before midnight: {what}"
        h, m = divmod(round(rest / 60), 60)
        return f"31 December, {h:02d}:{m:02d}: {what}"
    return f"{day} {month}: {what}"


def day_line(age, what):
    seconds = (EARTH - age) / EARTH * 86400
    to_go = 86400 - seconds
    if to_go < 60:
        return f"{to_go:.2f} seconds before midnight: {what}".replace(".00 ", " ")
    h, rest = divmod(round(seconds), 3600)
    m, s = divmod(rest, 60)
    return f"{h:02d}:{m:02d}:{s:02d}: {what}" if to_go < 600 else f"{h:02d}:{m:02d}: {what}"


# ---------- The sheet ----------

def overview():
    precambrian = (EARTH - 538.8) / EARTH * 100
    return entry(
        "earth-history-to-scale", "Earth's history to scale",
        ["Top: the four eons. Middle: the Phanerozoic's eras and periods. Bottom: the Cenozoic's periods and epochs"],
        [f"Each row is to scale, oldest on the left, and zooms into the end of the row above. The Holocene, the last 11,700 years, is too thin to see even on the bottom row.",
         f"The colours are the standard ones used on geological maps and on the ICS chart.",
         f"Letters: H Hadean, A Archean, P Proterozoic, Ph Phanerozoic. Pz Paleozoic, Mz Mesozoic, Cz Cenozoic. Є Cambrian, O Ordovician, S Silurian, D Devonian, C Carboniferous, P Permian, T Triassic, J Jurassic, K Cretaceous, Pg Paleogene, N Neogene, Q Quaternary. Pa Paleocene, Eo Eocene, Ol Oligocene, Mi Miocene, Pli Pliocene.",
         f"The first three eons, together called the Precambrian, take up {precambrian:.0f}% of Earth's history."],
        alt=["Timeline of Earth's history", "Geological timeline"], image="zoom-ladder")


SECTIONS = []

SECTIONS.append({"id": "eons", "title": "Eons: the big picture", "entries": [
    overview(),
    unit_entry("hadean", EONS["Hadean"], [
        "Earth forms from dust and rock circling the young Sun. Its start, 4,567 million years ago, is the age of the oldest solid grains in meteorites.",
        "A collision with a Mars-sized body probably made the Moon early in this eon.",
        "Almost no rock survives from it. The oldest known pieces of Earth are tiny zircon crystals from Western Australia, about 4,400 million years old.",
        "Named after Hades, the Greek underworld, for the hellish surface it was once pictured with."]),
    unit_entry("archean", EONS["Archean"], [
        "The oldest rocks that survive come from its start: the Acasta Gneiss in northern Canada, about 4,000 million years old.",
        "The first life appears. The oldest widely accepted fossils are stromatolites, mounds built by mats of microbes, about 3,500 million years old.",
        "Life is single cells only, and the air has almost no oxygen.",
        "Named from the Greek for \"beginning\"."],
        alt=["Archaean"]),
    unit_entry("proterozoic", EONS["Proterozoic"], [
        "Oxygen made by microbes called cyanobacteria starts to build up in the air, from about 2,400 million years ago: the Great Oxidation Event.",
        "Cells with a nucleus, the kind animals and plants are made of, appear, and later the first many-celled life.",
        "Earth freezes over, perhaps almost entirely, at least twice in the Cryogenian, the \"Snowball Earth\".",
        "It ends with the Ediacaran, when the first large, soft-bodied creatures appear in the sea.",
        "Named from the Greek for \"earlier life\"."]),
    unit_entry("phanerozoic", EONS["Phanerozoic"], [
        "The eon we live in, of plentiful life that left fossils, starting with the Cambrian explosion of animals with shells and skeletons.",
        "Plants and animals move on to land, then come dinosaurs, flowering plants, mammals and people.",
        "It's split into three eras: Paleozoic, Mesozoic and Cenozoic.",
        f"Named from the Greek for \"visible life\". It's only the last {538.8 / EARTH * 100:.0f}% of Earth's history."]),
    entry("precambrian", "Precambrian",
          [when("4567", "538.8"), "An informal name, not an eon", "The Hadean, Archean and Proterozoic together"],
          ["It's everything before the Cambrian. It's still widely used, but the ICS chart prints it in italics, as an informal unit.",
           f"It takes up {(EARTH - 538.8) / EARTH * 100:.0f}% of Earth's history, yet its rocks hold few fossils, as life was mostly microscopic and soft."],
          alt=["Pre-Cambrian", "Cryptozoic"]),
]})

SECTIONS.append({"id": "eras", "title": "Eras", "entries": [
    unit_entry("paleozoic", ERAS["Paleozoic"], [
        "The seas fill with animals: trilobites, shellfish, corals and fish.",
        "Plants, then insects and other small animals, then four-legged animals move on to land. By its end there are forests, reptiles and the ancestors of mammals.",
        "The continents slowly gather into one supercontinent, Pangaea.",
        "It ends with the end-Permian extinction, the worst in Earth's history.",
        "Its periods: Cambrian, Ordovician, Silurian, Devonian, Carboniferous and Permian.",
        "Named from the Greek for \"old life\"."],
        alt=["Palaeozoic"]),
    unit_entry("mesozoic", ERAS["Mesozoic"], [
        "The age of reptiles: dinosaurs on land, pterosaurs in the air, and ichthyosaurs and plesiosaurs in the sea.",
        "The first mammals, birds and flowering plants appear.",
        "Pangaea breaks apart, and the Atlantic Ocean opens.",
        "It ends with the end-Cretaceous extinction, when an asteroid struck.",
        "Its periods: Triassic, Jurassic and Cretaceous.",
        "Named from the Greek for \"middle life\"."],
        alt=["Age of reptiles", "Age of dinosaurs"]),
    unit_entry("cenozoic", ERAS["Cenozoic"], [
        "The age of mammals: with the big dinosaurs gone, mammals and birds spread into every way of life.",
        "Grasslands spread, the climate slowly cools, and ice sheets grow, first on Antarctica, then in the north.",
        "The continents move to roughly where they are now. India hits Asia and pushes up the Himalayas.",
        "Humans appear at the very end.",
        "Its periods: Paleogene, Neogene and Quaternary.",
        "Named from the Greek for \"new life\"."],
        alt=["Cainozoic", "Age of mammals"]),
    entry("precambrian-eras", "Eras before the Phanerozoic",
          ["Archean: Eoarchean, Paleoarchean, Mesoarchean, Neoarchean",
           "Proterozoic: Paleoproterozoic, Mesoproterozoic, Neoproterozoic"],
          [{"steps": [f"{n}: {when(s, e)}" for n, s, _, e, *_ in units.PRECAMBRIAN_ERAS.values()]},
           "The Hadean has no eras. The prefixes are Greek for dawn (Eo-), old (Paleo-), middle (Meso-) and new (Neo-)."],
          alt=["Precambrian eras"]),
]})

PERIOD_TEXT = {
    "Cambrian": ([
        "The Cambrian explosion: most of the main groups of animals alive today appear in the fossil record within a few tens of millions of years, many with shells and skeletons.",
        "Trilobites are everywhere. The Burgess Shale in Canada preserves soft-bodied animals from about 508 million years ago.",
        "The first fish, small and jawless, appear.",
        "Life is still almost all in the sea, and the land is bare rock.",
        "Named after Cambria, the Latin name for Wales, where it was first studied."], None),
    "Ordovician": ([
        "Sea life multiplies in variety: corals, sea lilies, nautiloids, graptolites and armoured fish with no jaws.",
        "The first land plants, tiny and probably related to liverworts, spread on to land.",
        "It ends in an ice age and the end-Ordovician extinction.",
        "Named after the Ordovices, an ancient tribe of north Wales."], None),
    "Silurian": ([
        "Coral reefs grow, and the first fish with jaws appear.",
        "The first plants with stems that carry water, such as Cooksonia, a few centimetres tall, grow on land, along with the first land animals, such as millipedes.",
        "Sea scorpions, some as long as a person, hunt in the shallows.",
        "Named after the Silures, an ancient tribe of south Wales."], None),
    "Devonian": ([
        "The age of fishes: armoured fish, sharks, and lobe-finned fish whose fins have bones like limbs.",
        "Some of these lobe-finned fish give rise to the first four-legged animals.",
        "Plants grow into trees, and the first forests appear.",
        "Named after Devon, England, where its rocks were studied."], None),
    "Carboniferous": ([
        "Swampy forests of giant clubmosses, horsetails and tree ferns. Their buried remains became much of the coal of Britain, Europe and North America.",
        "With plenty of oxygen in the air, insects grow huge: dragonfly-like Meganeura had wings about 70 cm across.",
        "The first reptiles appear, laying eggs that can survive on land.",
        "Named for its coal: carboniferous means \"coal-bearing\". In North America it's split into the Mississippian and Pennsylvanian."], None),
    "Permian": ([
        "The continents join as Pangaea, with vast deserts inland.",
        "Reptiles and the ancestors of mammals spread across the land, such as sail-backed Dimetrodon, which isn't a dinosaur but closer to mammals.",
        "It ends with the end-Permian extinction, the largest of all.",
        "Named after Perm, a region of Russia."], None),
    "Triassic": ([
        "Life slowly recovers from the end-Permian extinction.",
        "The first dinosaurs appear, small and on two legs, along with the first pterosaurs and the first mammals, which are small, like shrews.",
        "The first ichthyosaurs appear: sea reptiles, later shaped like dolphins.",
        "Named for the three layers of rock it was first described from, in Germany."], None),
    "Jurassic": ([
        "Dinosaurs rule the land: giant long-necked sauropods such as Brachiosaurus and Diplodocus, Stegosaurus, and hunters such as Allosaurus.",
        "Archaeopteryx, long thought the first bird, lives in what is now Germany. It still has teeth and a bony tail.",
        "Pangaea splits apart, and ammonites fill the seas. Their fossils are common on Dorset's Jurassic Coast.",
        "Named after the Jura Mountains, on the border of France and Switzerland."], None),
    "Cretaceous": ([
        "The first flowering plants appear, and spread to most of the land by its end.",
        "Seas are high and warm. Tiny plankton shells pile up on the sea floor as chalk, like the White Cliffs of Dover.",
        "Late in it come Tyrannosaurus rex, Triceratops and Velociraptor.",
        "It ends when an asteroid hits Mexico, wiping out the dinosaurs except birds.",
        "Named from the Latin for chalk, creta. Its symbol, K, is from the German Kreide."], None),
    "Paleogene": ([
        "With the dinosaurs gone, mammals multiply into many new forms: early horses, primates, bats and whales, whose ancestors lived on land.",
        "It starts hot, with forests near the poles, then cools, and an ice sheet starts to grow on Antarctica.",
        "Named from the Greek for \"old-born\". With the Neogene, it was once called the Tertiary."], ["Palaeogene"]),
    "Neogene": ([
        "Grasslands spread, and grazing animals such as horses and antelope spread with them.",
        "Apes live in Africa, Europe and Asia. In Africa, the human line splits from that of chimpanzees, about 7 to 5 million years ago.",
        "The Mediterranean Sea almost dries up, about 6 million years ago.",
        "Named from the Greek for \"new-born\"."], None),
    "Quaternary": ([
        "Ice ages come and go, with ice sheets spreading over much of Europe and North America, then melting.",
        "Woolly mammoths, woolly rhinos and sabre-toothed cats roam, and most of the largest die out near its end.",
        "Our own genus, Homo, appears just before it starts, and modern humans about 300,000 years ago.",
        "Named \"fourth\", left over from an old scheme that split rocks into Primary, Secondary, Tertiary and Quaternary."], None),
}

SECTIONS.append({"id": "periods", "title": "Periods", "entries": [
    entry("phanerozoic-to-scale", "The Phanerozoic to scale",
          ["Its three eras over its twelve periods, oldest on the left"],
          ["Pz Paleozoic, Mz Mesozoic, Cz Cenozoic. Є Cambrian, O Ordovician, S Silurian, D Devonian, C Carboniferous, P Permian, T Triassic, J Jurassic, K Cretaceous, Pg Paleogene, N Neogene, Q Quaternary.",
           "The Quaternary is the thin sliver at the right-hand end."],
          alt=["Periods timeline"], image="phanerozoic"),
    *[unit_entry(name.lower(), unit, PERIOD_TEXT[name][0], alt=PERIOD_TEXT[name][1],
                 extra_answer=[f"{era} era"])
      for name, unit in PERIODS.items()
      for era in [next(e for e, (_, s, _, en, *_) in ERAS.items()
                       if float(s) >= float(unit[1]) and float(en) <= float(unit[3]))]],
    entry("proterozoic-periods", "Periods before the Cambrian",
          ["Paleoproterozoic: Siderian, Rhyacian, Orosirian, Statherian",
           "Mesoproterozoic: Calymmian, Ectasian, Stenian",
           "Neoproterozoic: Tonian, Cryogenian, Ediacaran"],
          [{"steps": [f"{n}: {when(s, e)}" for n, s, _, e, *_ in units.PROTEROZOIC_PERIODS.values()]},
           "The Cryogenian is the time of Snowball Earth. The Ediacaran, named after the Ediacara Hills in South Australia, has the first large many-celled life.",
             "Only the Proterozoic has periods before the Cambrian: the Archean and Hadean have none."],
          alt=["Proterozoic periods", "Precambrian periods"]),
]})

EPOCH_TEXT = {
    "Paleocene": ([
        "Life recovers after the asteroid. Mammals are mostly small, but grow larger and more varied.",
        "Titanoboa, a snake about 13 m long, lives in the tropical forests of South America.",
        "It ends with a burst of global warming, 56 million years ago."], ["Palaeocene"]),
    "Eocene": ([
        "The warmest time since the dinosaurs: forests grow near the poles, and London has a tropical climate.",
        "Early horses are the size of a fox. The ancestors of whales start to live in the water.",
        "Bats and many of today's groups of mammals appear."], None),
    "Oligocene": ([
        "The world cools, and a lasting ice sheet covers Antarctica.",
        "Paraceratherium, a hornless rhino about 5 m tall at the shoulder, is one of the largest land mammals ever.",
        "Forests shrink and more open country spreads."], None),
    "Miocene": ([
        "Grasslands spread widely, and horses and other grazers thrive.",
        "Apes are widespread. The giant shark megalodon hunts in the seas.",
        "The Alps and Himalayas rise. At its end the Mediterranean almost dries up."], None),
    "Pliocene": ([
        "Cooler and drier. North and South America join at Panama, and animals cross between them.",
        "Early human relatives walk upright in Africa, such as \"Lucy\", an Australopithecus, about 3.2 million years ago.",
        "Ice sheets start to grow in the northern hemisphere near its end."], None),
    "Pleistocene": ([
        "The ice ages: dozens of cold spells, with ice sheets over much of northern Europe and North America, broken by warmer spells like today's.",
        "Mammoths, woolly rhinos, cave bears and sabre-toothed cats. Most of these large animals die out near its end.",
        "Homo erectus spreads from Africa to Asia. Neanderthals live in Europe, and modern humans appear in Africa, then spread round the world."], None),
    "Holocene": ([
        "The warm spell since the last ice age, the time of all of written history.",
        "Farming starts in the Middle East near its start. Rising seas cut Britain off from Europe, about 8,000 years ago.",
        "It's split into three ages: Greenlandian (from 11,700 years ago), Northgrippian (from 8,200) and Meghalayan (from 4,200 years ago to today).",
        "Its start is counted back from the year 2000."], None),
}

SECTIONS.append({"id": "epochs", "title": "Epochs of the Cenozoic", "entries": [
    entry("cenozoic-to-scale", "The Cenozoic to scale",
          ["Its three periods over its seven epochs, oldest on the left"],
          ["Pg Paleogene, N Neogene, Q Quaternary. Pa Paleocene, Eo Eocene, Ol Oligocene, Mi Miocene, Pli Pliocene.",
           "The Pleistocene is the pale strip at the right-hand end. The Holocene is too thin to see."],
          alt=["Epochs timeline"], image="cenozoic"),
    *[unit_entry(name.lower(), unit, EPOCH_TEXT[name][0], alt=EPOCH_TEXT[name][1],
                 extra_answer=[f"{period} period"])
      for name, unit in EPOCHS.items()
      for period in [next(p for p, (_, s, _, en, *_) in PERIODS.items()
                          if float(s) >= float(unit[1]) and float(en) <= float(unit[3]))]],
]})

SECTIONS.append({"id": "mass-extinctions", "title": "The big five mass extinctions", "entries": [
    entry("extinctions-to-scale", "The big five on the timeline",
          ["Red marks on the Phanerozoic's periods: end-Ordovician, Late Devonian, end-Permian, end-Triassic and end-Cretaceous"],
          ["Each of the five wiped out a large share of the species alive at the time, most of them within a geologically short time.",
           "Each was followed by a burst of new kinds of life, filling the gaps left behind."],
          alt=["Mass extinctions timeline"], image="extinctions"),
    entry("end-ordovician", "End-Ordovician extinction",
          ["About 445 to 443 million years ago", "Around 85% of species lost", "Cause: an ice age"],
          ["It struck in two pulses, at the start and end of the Hirnantian, the Ordovician's last age.",
           "Ice sheets grew over the south pole, cooling the seas and lowering sea levels, which drained the shallow seas most life lived in.",
           "Almost all life was in the sea, so sea creatures such as trilobites, brachiopods and graptolites suffered."],
          alt=["Ordovician–Silurian extinction", "Late Ordovician extinction"]),
    entry("late-devonian", "Late Devonian extinction",
          ["About 372 million years ago, and again at 359", "Around 75% of species lost", "Cause: oxygen-starved seas, not fully understood"],
          ["Not one event but a series over millions of years. The worst came at the end of the Frasnian age, 372.15 million years ago.",
           "The seas ran short of oxygen. Possible causes include volcanoes, cooling, and the new forests on land washing nutrients into the sea.",
           "Reefs were devastated, along with many armoured fish."],
          alt=["Devonian extinction", "Kellwasser event"]),
    entry("end-permian", "End-Permian extinction",
          [f"{ma('251.902')} million years ago", "The largest: over 80% of sea species lost", "Cause: huge volcanic eruptions in Siberia"],
          ["Also called the Great Dying. Estimates of how much died vary, and some are as high as 96% of sea species.",
           "The eruptions of the Siberian Traps released enormous amounts of carbon dioxide, heating the planet and making the seas warm, acidic and short of oxygen.",
           "Trilobites died out for good, and even insects suffered heavily. Life took millions of years to recover.",
           "It marks the end of the Paleozoic and the start of the Mesozoic."],
          alt=["Permian–Triassic extinction", "Great Dying", "P–T extinction"]),
    entry("end-triassic", "End-Triassic extinction",
          [f"{ma('201.4')} million years ago", "Around 75 to 80% of species lost", "Cause: volcanic eruptions as Pangaea split"],
          ["Lava poured out over a vast area as the Atlantic began to open, warming the climate and making the oceans acidic.",
           "Many large reptiles and amphibians died out, leaving the way clear for the dinosaurs to dominate the Jurassic."],
          alt=["Triassic–Jurassic extinction", "Tr–J extinction"]),
    entry("end-cretaceous", "End-Cretaceous extinction",
          [f"{ma('66.00')} million years ago", "Around 75% of species lost", "Cause: an asteroid struck Mexico"],
          ["An asteroid about 10 km across hit what is now the Yucatán Peninsula, leaving the Chicxulub crater. Dust and soot darkened the sky, and the climate crashed.",
           "Huge volcanic eruptions in India, the Deccan Traps, were happening around the same time, and may have added to it.",
           "All dinosaurs except birds died out, along with pterosaurs, the big sea reptiles and ammonites.",
           "It marks the end of the Mesozoic. It's also called the K–Pg extinction, once the K–T."],
          alt=["K–Pg extinction", "K–T extinction", "Cretaceous–Paleogene extinction", "When the dinosaurs died out"]),
]})

DINOSAURS = [
    # (id, name, when it lived, detail)
    ("eoraptor", "Eoraptor", "Late Triassic, about 231 to 228 million years ago",
     "One of the earliest known dinosaurs, from Argentina, only about 1 to 1.5 m long."),
    ("megalosaurus", "Megalosaurus", "Middle Jurassic, about 166 million years ago",
     "Found in Oxfordshire. In 1824 it was the first dinosaur to be named."),
    ("stegosaurus", "Stegosaurus", "Late Jurassic, about 155 to 145 million years ago",
     "A plant-eater with plates on its back and spikes on its tail."),
    ("allosaurus", "Allosaurus", "Late Jurassic, about 155 to 145 million years ago",
     "The top hunter of its time in North America."),
    ("diplodocus", "Diplodocus", "Late Jurassic, about 155 to 145 million years ago",
     "A long-necked sauropod about 26 m long, with a whip-like tail."),
    ("brachiosaurus", "Brachiosaurus", "Late Jurassic, about 155 to 145 million years ago",
     "A sauropod with front legs longer than its back legs, so it stood tall, like a giraffe."),
    ("iguanodon", "Iguanodon", "Early Cretaceous, about 126 to 122 million years ago",
     "A plant-eater with spiked thumbs. Many have been found in England and Belgium."),
    ("spinosaurus", "Spinosaurus", "Late Cretaceous, about 99 to 94 million years ago",
     "A sail-backed hunter from North Africa that probably caught fish."),
    ("velociraptor", "Velociraptor", "Late Cretaceous, about 75 to 70 million years ago",
     "Turkey-sized and feathered, from Mongolia: much smaller than the films show."),
    ("triceratops", "Triceratops", "Late Cretaceous, about 68 to 66 million years ago",
     "A three-horned plant-eater, one of the last dinosaurs."),
    ("tyrannosaurus", "Tyrannosaurus rex", "Late Cretaceous, about 68 to 66 million years ago",
     "One of the largest meat-eating dinosaurs, living in western North America until the asteroid struck."),
]

SECTIONS.append({"id": "dinosaurs", "title": "When famous dinosaurs lived", "entries": [
    *[entry(i, n, [w], [d], alt=["T. rex"] if i == "tyrannosaurus" else None) for i, n, w, d in DINOSAURS],
    entry("t-rex-and-stegosaurus", "T. rex lived closer to us than to Stegosaurus",
          ["About 66 million years separate T. rex from us, and more than 75 million from Stegosaurus"],
          ["Dinosaurs, not counting birds, lived for about 165 million years, so many never met. The last Stegosaurus died long before the first T. rex."]),
    entry("not-dinosaurs", "Not dinosaurs",
          ["Pterosaurs, ichthyosaurs, plesiosaurs, mosasaurs and Dimetrodon"],
          ["Pterosaurs, such as Pteranodon, were flying reptiles, cousins of dinosaurs. Ichthyosaurs, plesiosaurs and mosasaurs were sea reptiles.",
           "Dimetrodon lived in the Permian, before the first dinosaurs, and was closer to mammals than to dinosaurs.",
           "Woolly mammoths are mammals, from the Pleistocene. Birds, though, are dinosaurs: the only ones that survived."]),
]})

YEAR = [year_line(a, w) for a, w in SCALE_EVENTS]
DAY = [day_line(a, w) for a, w in SCALE_EVENTS]

SECTIONS.append({"id": "extras", "title": "Scale, names and more", "entries": [
    entry("history-in-a-year", "Earth's history in one year",
          ["Earth forms at the start of 1 January, and now is midnight on 31 December"],
          [{"steps": YEAR}],
          alt=["Geological calendar", "Cosmic calendar"]),
    entry("history-in-a-day", "Earth's history in 24 hours",
          ["Earth forms at midnight, and now is the next midnight"],
          [{"steps": DAY}],
          alt=["Geological clock"]),
    entry("periods-mnemonic", "Remembering the periods",
          ["Cheeky Otters Swim Down Clear Ponds, Then Jump Crazily, Playing Near Quays"],
          ["Cambrian, Ordovician, Silurian, Devonian, Carboniferous, Permian, Triassic, Jurassic, Cretaceous, Paleogene, Neogene, Quaternary."],
          alt=["Mnemonic for the periods", "Order of the periods"]),
    entry("epochs-mnemonic", "Remembering the epochs",
          ["Penguins Eat Oily Mackerel, Plaice, Prawns and Herring"],
          ["Paleocene, Eocene, Oligocene, Miocene, Pliocene, Pleistocene, Holocene."],
          alt=["Mnemonic for the epochs", "Order of the epochs"]),
    entry("names-from-britain", "Why so many names are British",
          ["Cambrian, Ordovician and Silurian come from Wales, Devonian from Devon"],
          ["British geologists such as Adam Sedgwick, Roderick Murchison and Charles Lapworth named them in the 1800s, from rocks in Wales and the West Country.",
           "Cambria is the Latin for Wales. The Ordovices and Silures were tribes there in Roman times.",
           "The others: Carboniferous for coal, Permian for Perm in Russia, Triassic for three layers of rock in Germany, Jurassic for the Jura Mountains, Cretaceous for chalk, and Paleogene, Neogene and Quaternary from Greek and Latin words for old, new and fourth."],
          alt=["Where the names come from", "Origin of the period names"]),
    entry("eon-era-period-epoch", "Eon, era, period, epoch, age",
          ["Eons split into eras, eras into periods, periods into epochs, epochs into ages"],
          ["For example: Phanerozoic eon, Mesozoic era, Jurassic period, Late Jurassic epoch, Tithonian age.",
           "Geologists use a matching set of names for the rocks laid down in each time: eonothem, erathem, system, series and stage. So the Jurassic period is the time, and the Jurassic system the rocks.",
           "In the rock names, Early and Late become Lower and Upper, as older rocks lie lower down."],
          alt=["Units of geological time", "Geological time hierarchy"]),
    entry("ma-and-mya", "Ma, Mya and Ga",
          ["Ma: millions of years ago", "Ga: thousands of millions of years ago", "ka: thousands of years ago"],
          ["Ma is short for mega-annum, a million years. Mya means the same, and is common in popular writing.",
           "Ga uses \"billion\" for a thousand million: 4.567 Ga is 4,567 Ma.",
           "\"BP\", before present, counts back from 1950 for radiocarbon dates. The Holocene's start is counted from 2000."],
          alt=["Mya", "Million years ago"]),
    entry("tertiary", "Tertiary",
          [when("66.00", "2.58"), "An old name for the Paleogene and Neogene together"],
          ["It's no longer an official unit, but is still seen in older books and on museum labels.",
           "The end-Cretaceous extinction used to be called the K–T extinction, for Cretaceous–Tertiary. It's now the K–Pg."],
          alt=["Tertiary period"]),
    entry("anthropocene", "Anthropocene",
          ["Proposed as a new epoch, but voted down in 2024", "Not on the chart"],
          ["It would have started in the early 1950s, marked by fallout from nuclear tests, and been named for humans' effect on the planet.",
           "In March 2024, the ICS Subcommission on Quaternary Stratigraphy voted against making it an official epoch, and the International Union of Geological Sciences upheld the vote.",
           "The word is still widely used, informally, for the time of human impact. We officially live in the Meghalayan age of the Holocene."],
          alt=["Age of humans"]),
    entry("where-the-dates-come-from", "Where the dates come from",
          [f"The International Commission on Stratigraphy's chart, {V}"],
          ["The International Commission on Stratigraphy (ICS) agrees the names and boundaries, and publishes them on its International Chronostratigraphic Chart.",
           "The dates are refined now and then, as new measurements come in, so other books and websites may differ slightly. The chart says which version it is.",
           "From the Ediacaran on, most boundaries are fixed, or will be, by a \"golden spike\": a marker at one place in the rocks, dated from layers nearby. Older boundaries are mostly set at round-number dates.",
           "A ± after a date is how far either way the true date could be."],
          alt=["ICS chart", "International Chronostratigraphic Chart", "Golden spike", "GSSP"]),
]})


def images():
    out = []
    described = {
        "zoom-ladder": "Earth's history as three bars, each zooming into the end of the one above, in the standard chart colours",
        "phanerozoic": "The Phanerozoic's eras and periods as a bar, to scale, in the standard chart colours",
        "cenozoic": "The Cenozoic's periods and epochs as a bar, to scale, in the standard chart colours",
        "extinctions": "The Phanerozoic's periods as a bar, with a red mark at each of the big five mass extinctions",
    }
    for iid, draw in drawings.SHEET.items():
        out.append({"id": iid, "svg": draw(), "description": described[iid], "size": "fill"})
    return out


SHEET = {
    "schemaVersion": 1,
    "title": "Geological Time Scale",
    "description": (f"Earth's history from the ICS chart, {V}: the eons, eras, periods and Cenozoic epochs, "
                    "with their dates in millions of years and what lived then, timeline bars in the standard colours, "
                    "the big five mass extinctions, famous dinosaurs, and Earth's history squeezed into a year."),
    "tags": ["geology", "earth science", "dinosaurs", "fossils", "prehistory", "evolution"],
    "images": images(),
    "sections": SECTIONS,
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "earth-history-to-scale", "archean", "mesozoic", "cambrian", "carboniferous", "jurassic", "quaternary",
    "eocene", "pleistocene", "extinctions-to-scale", "end-cretaceous", "stegosaurus", "velociraptor",
    "tyrannosaurus", "history-in-a-day",
]

ABOUT = {
    "group": "Science",
    "licence": "CC-BY-4.0",
    "credits": [
        {"text": f"Dates and colours: International Commission on Stratigraphy, International Chronostratigraphic Chart {V}, from its chart data (CC BY 4.0). Cohen, K.M., Harper, D.A.T., Gibbard, P.L. & Car, N. (2025, updated), Episodes 48: 105–115",
         "url": units.DATA_URL},
    ],
    "preview": PREVIEW,
}


os.makedirs(SHEET_DIR, exist_ok=True)
for name, data in (("sheet.json", SHEET), ("about.json", ABOUT)):
    with open(os.path.join(SHEET_DIR, name), "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
entries = sum(len(s["entries"]) for s in SECTIONS)
print(f"Wrote {entries} entries in {len(SECTIONS)} sections, {len(SHEET['images'])} images")
