"""Builds the SI Units and Prefixes sheet: sheet.json and about.json.

    python3 tools/si-units-and-prefixes/build.py

Edit the text here, then run it. Needs Python 3 only.

Numbers follow the SI's own style: digits in groups of three, split by a narrow
no-break space (G below), never by a comma. Four-digit numbers aren't split.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "si-units-and-prefixes")

G = " "  # narrow no-break space, between groups of three digits


def n(s):
    """'299 792 458' -> digits grouped with narrow no-break spaces.
    A number of four digits, such as 1000, isn't split, as the SI allows."""
    if re.fullmatch(r"\d \d{3}", s):
        return s.replace(" ", "")
    return s.replace(" ", G)


def entry(eid, label, answer, detail=None, alt=None):
    e = {"id": eid, "label": label}
    if alt:
        e["alt"] = alt
    e["answer"] = [{"text": t} for t in answer]
    if detail:
        e["detail"] = [{"text": t} for t in detail]
    return e


# --- 1. Base units --------------------------------------------------------------

BASE = [
    entry("defining-constants", "How the SI is defined", [
        "Seven constants of nature, each fixed at an exact value",
    ], [
        "Since 20 May 2019, every SI unit comes from seven numbers that are fixed by agreement and can never change:",
        "Caesium frequency ΔνCs = " + n("9 192 631 770") + " Hz\n"
        "Speed of light c = " + n("299 792 458") + " m/s\n"
        "Planck constant h = " + n("6.626 070 15") + " × 10⁻³⁴ J·s\n"
        "Elementary charge e = " + n("1.602 176 634") + " × 10⁻¹⁹ C\n"
        "Boltzmann constant k = " + n("1.380 649") + " × 10⁻²³ J/K\n"
        "Avogadro constant NA = " + n("6.022 140 76") + " × 10²³ /mol\n"
        "Luminous efficacy Kcd = 683 lm/W",
        "Because the constants are exact, any well-equipped lab can make the units for itself, without comparing against a master object kept somewhere.",
    ]),
    entry("second", "second", ["s", "Time"], [
        "Fixed by the caesium-133 atom: one second is exactly " + n("9 192 631 770") + " cycles of the radiation it gives off when it flips between its two lowest energy states. Atomic clocks count these cycles.",
        "This atomic definition has been used since 1967. Before that, the second was a fraction of the length of a day, and later of a year.",
    ]),
    entry("metre", "metre", ["m", "Length"], [
        "Fixed by the speed of light: one metre is the distance light travels in a vacuum in 1/" + n("299 792 458") + " of a second.",
        "About the height of a kitchen worktop, or one long stride.",
    ], alt=["meter"]),
    entry("kilogram", "kilogram", ["kg", "Mass"], [
        "Fixed by the Planck constant, h, which links the energy of light to its frequency. Its value is set in J·s, and a joule contains the kilogram, so fixing h fixes the kilogram. A Kibble balance weighs a mass against an electrical force to make one.",
        "Until 2019 the kilogram was the mass of a metal cylinder, the International Prototype, kept near Paris since 1889. It was the last unit defined by an object.",
        "About the mass of a litre of water, or a bag of sugar. It's the only base unit with a prefix in its name, so prefixes go on the gram: milligram, not microkilogram.",
    ], alt=["kilogramme"]),
    entry("ampere", "ampere", ["A", "Electric current"], [
        "Fixed by the charge on one electron, e. A current of one ampere carries about " + n("6.24") + " × 10¹⁸ electrons' worth of charge past a point each second.",
        "A UK kettle draws about 13 A, and a phone charging over USB about 1–3 A.",
    ], alt=["amp"]),
    entry("kelvin", "kelvin", ["K", "Temperature"], [
        "Fixed by the Boltzmann constant, k, which links temperature to the energy of moving particles.",
        "0 K is absolute zero, the coldest anything can be. A change of 1 K is the same as a change of 1 °C, so water freezes at about 273 K and room temperature is about 293 K.",
        "Write 300 K, not 300 °K or 300 degrees kelvin.",
    ]),
    entry("mole", "mole", ["mol", "Amount of substance"], [
        "Fixed by the Avogadro constant: one mole is exactly " + n("6.022 140 76") + " × 10²³ of something, such as atoms or molecules.",
        "A mole of a substance has about its atomic or molecular weight in grams: a mole of water is about 18 g, a mouthful.",
    ]),
    entry("candela", "candela", ["cd", "Luminous intensity"], [
        "Fixed by how bright the eye sees green light of frequency 540 THz: one watt of it gives exactly 683 lumens. The candela is the brightness of a light in one direction.",
        "An ordinary candle flame is roughly 1 cd, which is where the name comes from.",
    ]),
]

# --- 2. Derived units with special names ------------------------------------------
# (id, name, symbol, quantity, in base units, also written as, detail, alt)

DERIVED_MECH = [
    entry("radian", "radian", ["rad", "Angle", "= m/m = 1"], [
        "The angle at the centre of a circle when the arc it cuts off is as long as the radius. A full turn is 2π rad, so 1 rad is about 57.3°.",
        "It's a ratio of two lengths, so it has no units at all, but the name makes clear that a number is an angle.",
    ]),
    entry("steradian", "steradian", ["sr", "Solid angle", "= m²/m² = 1"], [
        "The 3D version of the radian: the cone, from the centre of a sphere, that takes in an area of the surface equal to the radius squared. The whole sphere is 4π sr, about 12.6 sr.",
        "Used for light: a lumen is a candela spread over a steradian.",
    ]),
    entry("hertz", "hertz", ["Hz", "Frequency", "= s⁻¹ (once a second)"], [
        "One cycle, wave or beat per second.",
        "UK mains electricity alternates at 50 Hz, middle C on a piano is about 262 Hz, and Wi-Fi uses 2.4 GHz and 5 GHz radio waves.",
        "Use it only for things that repeat. For radioactive decays per second, use the becquerel.",
    ]),
    entry("newton", "newton", ["N", "Force", "= kg·m/s²"], [
        "The force that speeds up a 1 kg mass by 1 metre per second, every second.",
        "About the weight of a small apple (100 g) in your hand. An adult weighing 70 kg presses on the floor with about 690 N.",
    ]),
    entry("pascal", "pascal", ["Pa", "Pressure, stress", "= N/m² = kg/(m·s²)"], [
        "A force of one newton spread over one square metre. It's tiny: a sheet of paper lying flat presses on a table with about 1 Pa.",
        "Air pressure at sea level is about " + n("101 000") + " Pa, so weather maps use hectopascals: about 1013 hPa. A car tyre is pumped to about 220 kPa above that.",
    ]),
    entry("joule", "joule", ["J", "Energy, work, heat", "= N·m = kg·m²/s²"], [
        "The work done by a force of one newton over one metre: about the energy needed to lift a small apple one metre.",
        "Food energy: 1 kilocalorie (the \"Calorie\" on labels) is about 4.2 kJ. Electricity: 1 kWh, one unit on a bill, is " + n("3.6") + " MJ.",
    ]),
    entry("watt", "watt", ["W", "Power", "= J/s = kg·m²/s³"], [
        "One joule each second: how fast energy is used or delivered.",
        "An LED bulb uses about 5–10 W, a person at rest gives off about 100 W of heat, and a UK kettle uses up to 3 kW.",
    ]),
    entry("degree-celsius", "degree Celsius", ["°C", "Celsius temperature", "Same size as K"], [
        "A step of 1 °C is the same as 1 K, but the scale starts 273.15 lower: temperature in °C = temperature in K − 273.15.",
        "Water freezes at about 0 °C and boils at about 100 °C at sea level, though these no longer define the scale.",
        "Write 20 °C, with a space before the degree sign.",
    ], alt=["centigrade"]),
]

DERIVED_ELEC = [
    entry("coulomb", "coulomb", ["C", "Electric charge", "= A·s"], [
        "The charge carried by a current of one ampere in one second: about " + n("6.24") + " × 10¹⁸ electrons.",
        "A phone battery of 4000 mAh holds " + n("14 400") + " C of charge.",
    ]),
    entry("volt", "volt", ["V", "Voltage, potential difference", "= W/A = kg·m²/(s³·A)"], [
        "One joule of energy for each coulomb of charge that passes. It's the push behind a current.",
        "An AA battery gives 1.5 V, a car battery 12 V, USB 5 V and UK mains about 230 V.",
    ]),
    entry("ohm", "ohm", ["Ω", "Electric resistance", "= V/A = kg·m²/(s³·A²)"], [
        "A resistance of one ohm lets one ampere flow when one volt is applied.",
        "A 3 kW kettle's element is about 18 Ω. Resistors in electronics are often a few kΩ.",
    ]),
    entry("siemens", "siemens", ["S", "Electric conductance", "= A/V = s³·A²/(kg·m²)"], [
        "The opposite of the ohm: how easily current flows. Something of 2 Ω has a conductance of 0.5 S.",
        "Its name ends in s even when there's one of it: 1 siemens. It used to be called the mho, ohm backwards.",
    ], alt=["mho"]),
    entry("farad", "farad", ["F", "Capacitance", "= C/V = s⁴·A²/(kg·m²)"], [
        "A capacitor of one farad stores one coulomb of charge for each volt across it.",
        "It's a huge unit: most capacitors in electronics are measured in pF, nF or μF. Supercapacitors reach hundreds or thousands of farads.",
    ]),
    entry("henry", "henry", ["H", "Inductance", "= Wb/A = kg·m²/(s²·A²)"], [
        "A coil has an inductance of one henry when a current changing by one ampere each second makes one volt across it.",
        "The coils in electronics are usually μH or mH.",
    ]),
    entry("weber", "weber", ["Wb", "Magnetic flux", "= V·s = kg·m²/(s²·A)"], [
        "The total amount of magnetic field passing through an area: a field of 1 T through 1 m² is 1 Wb.",
        "A changing flux makes a voltage, which is how generators and transformers work: a change of 1 Wb in one second makes 1 V.",
    ]),
    entry("tesla", "tesla", ["T", "Magnetic field (flux density)", "= Wb/m² = kg/(s²·A)"], [
        "How strong a magnetic field is: one weber of flux through each square metre.",
        "The Earth's field is about 50 μT, a fridge magnet a few mT, and a hospital MRI scanner 1.5 T or 3 T.",
    ]),
]

DERIVED_OTHER = [
    entry("lumen", "lumen", ["lm", "Luminous flux", "= cd·sr"], [
        "The total amount of visible light from a source, in all directions, weighted for how sensitive the eye is to each colour.",
        "An old 60 W filament bulb gives about 800 lm, as does an LED bulb of about 8 W. Bulb boxes give lumens to compare brightness.",
    ]),
    entry("lux", "lux", ["lx", "Illuminance", "= lm/m² = cd·sr/m²"], [
        "How much light falls on a surface: one lumen on each square metre.",
        "A full moon gives well under 1 lx, an office about 500 lx, and direct summer sunlight around " + n("100 000") + " lx.",
    ]),
    entry("becquerel", "becquerel", ["Bq", "Radioactivity", "= s⁻¹ (one decay a second)"], [
        "One atomic nucleus decaying each second. It's tiny: a banana has about 15 Bq of natural radioactivity, and an adult's body several thousand, mostly from potassium-40.",
        "It replaced the curie: 1 Ci = 37 GBq.",
    ]),
    entry("gray", "gray", ["Gy", "Absorbed radiation dose", "= J/kg = m²/s²"], [
        "One joule of radiation energy absorbed by each kilogram of matter, such as body tissue.",
        "A single radiotherapy session often gives a tumour about 2 Gy. A dose of several gray to the whole body at once can kill.",
    ]),
    entry("sievert", "sievert", ["Sv", "Equivalent radiation dose", "= J/kg = m²/s²"], [
        "An absorbed dose weighted for the harm it does: some kinds of radiation, and some organs, count for more. It's used for health risks and safety limits.",
        "Natural background radiation gives people a few mSv a year: about 2.4 mSv on average worldwide. A chest X-ray gives about 0.02 mSv.",
    ]),
    entry("katal", "katal", ["kat", "Catalytic activity", "= mol/s"], [
        "A catalyst, such as an enzyme, that speeds up a reaction by one mole each second.",
        "Medical lab tests give enzyme levels in μkat/L or nkat/L. The older enzyme unit, U (one micromole a minute), is about 16.67 nkat.",
    ]),
]

# --- 3. Prefixes ----------------------------------------------------------------

PREFIXES = [
    ("quetta", "Q", "10³⁰", None, [
        "Added in 2022, with ronna, ronto and quecto. Jupiter's mass is about 1.9 Qg (quettagrams).",
    ]),
    ("ronna", "R", "10²⁷", None, [
        "Added in 2022, partly for the world's growing amount of data. The Earth's mass is about 6 Rg (ronnagrams).",
    ]),
    ("yotta", "Y", "10²⁴", None, ["The Moon's mass is about 73 Yg (yottagrams)."]),
    ("zetta", "Z", "10²¹", None, ["All the water in the oceans is about 1.3 ZL (zettalitres). The world's data is measured in zettabytes."]),
    ("exa", "E", "10¹⁸", "a quintillion", ["The fastest supercomputers do over 1 exaflop: 10¹⁸ calculations a second."]),
    ("peta", "P", "10¹⁵", "a quadrillion", ["Large data centres store petabytes (PB)."]),
    ("tera", "T", "10¹²", "a trillion (a million million)", ["A laptop's 1 TB drive. A country's yearly electricity use is given in terawatt-hours (TWh)."]),
    ("giga", "G", "10⁹", "a billion (a thousand million)", ["A 3 GHz processor, a 3 GW power station, a gigabyte (GB)."]),
    ("mega", "M", "10⁶", "a million", ["Megawatts (MW) for wind turbines, megapixels for cameras. Capital M: a milliwatt (mW) is a billion times smaller."]),
    ("kilo", "k", "10³", n("1 000") + " (a thousand)", ["Kilometre (km), kilogram (kg), kilowatt (kW). Always a small k: K is the kelvin."]),
    ("hecto", "h", "10²", "100 (a hundred)", ["Mostly in hectopascals (hPa) for air pressure, and the hectare (ha), a square 100 m each way."]),
    ("deca", "da", "10¹", "10 (ten)", ["Rarely used. Its symbol is the only one with two letters."]),
    ("deci", "d", "10⁻¹", "0.1 (a tenth)", ["The decibel (dB), and the decilitre (dL), used in recipes and some medical test results."]),
    ("centi", "c", "10⁻²", "0.01 (a hundredth)", ["The centimetre (cm), and centilitres (cL) on drinks: a 75 cL bottle of wine."]),
    ("milli", "m", "10⁻³", "0.001 (a thousandth)", ["Millimetre (mm), milligram (mg), millilitre (mL), millisecond (ms)."]),
    ("micro", "μ", "10⁻⁶", "a millionth", ["A human hair is roughly 50–100 μm (micrometres) thick. Where μ can't be typed, u is used (um, ug); medicine writes mcg for micrograms, to avoid misreading μg as mg."]),
    ("nano", "n", "10⁻⁹", "a billionth", ["Light we can see has wavelengths of about 380–700 nm (nanometres). Chip names such as \"3 nm\" are product names, not sizes of anything on the chip."]),
    ("pico", "p", "10⁻¹²", "a trillionth", ["Small capacitors are measured in picofarads (pF). Light travels about 0.3 mm in a picosecond (ps)."]),
    ("femto", "f", "10⁻¹⁵", None, ["A proton is about 1.7 fm (femtometres) across. Femtosecond lasers make very short pulses for eye surgery."]),
    ("atto", "a", "10⁻¹⁸", None, ["Attosecond pulses of light, which won the 2023 Nobel Prize in Physics, can follow electrons moving inside atoms."]),
    ("zepto", "z", "10⁻²¹", None, ["A zeptomole (zmol) is about 600 molecules."]),
    ("yocto", "y", "10⁻²⁴", None, ["A proton's mass is about 1.67 yg (yoctograms)."]),
    ("ronto", "r", "10⁻²⁷", None, ["Added in 2022. An electron's mass is about 0.91 rg (rontograms)."]),
    ("quecto", "q", "10⁻³⁰", None, ["Added in 2022, the smallest prefix, to match quetta at the other end."]),
]


def prefix_entry(name, sym, power, words, detail):
    answer = [sym, power]
    if words:
        answer.append(words)
    return entry(name, name, answer, detail, alt=["deka"] if name == "deca" else None)


PREFIX_INTRO = entry("prefixes-how", "How prefixes work", [
    "A prefix multiplies a unit by a power of ten",
], [
    "Put the prefix's symbol right in front of the unit's symbol, with no space: km, mg, GHz. Put the prefix's name in front of the unit's name: kilometre, milligram, gigahertz.",
    "Away from 1, the prefixes go up and down in steps of a thousand. Only hecto, deca, deci and centi step by ten.",
    "Capitals matter: the prefixes from mega (M) up have capital symbols, and kilo (k) and everything below have small ones.",
])

# --- 4. Units used alongside the SI ----------------------------------------------------

ALONGSIDE = [
    entry("minute", "minute", ["min", "Time", "= 60 s"], [
        "Write min, not mins or m (m is the metre).",
    ]),
    entry("hour", "hour", ["h", "Time", "= 60 min = " + n("3 600") + " s"], [
        "Write h, not hr or hrs: 50 km/h.",
    ]),
    entry("day", "day", ["d", "Time", "= 24 h = " + n("86 400") + " s"], [
        "Longer times, such as weeks, months and years, aren't on the SI's list, because their lengths vary. Scientists sometimes use a for a year (annum): 5 Ma is five million years.",
    ]),
    entry("astronomical-unit", "astronomical unit", ["au", "Length", "= " + n("149 597 870 700") + " m exactly"], [
        "Roughly the average distance from the Earth to the Sun: about 150 million km, which sunlight crosses in about 8 minutes 19 seconds. Fixed at an exact value in 2012.",
    ]),
    entry("degree", "degree", ["°", "Angle", "= π/180 rad"], [
        "A full turn is 360°, a right angle 90°.",
        "No space before it: 45°. This is unlike °C, which takes a space.",
    ]),
    entry("arcminute", "minute of arc", ["′", "Angle", "= 1/60 of a degree"], [
        "Write it with a prime (′), not an apostrophe. Used for latitude and longitude, and for how much of the sky something covers: the full Moon is about 30′ across.",
    ], alt=["arcminute"]),
    entry("arcsecond", "second of arc", ["″", "Angle", "= 1/60′ = 1/" + n("3 600") + " of a degree"], [
        "Write it with a double prime (″), not a quotation mark: 51° 30′ 26″. Astronomers use milliarcseconds (mas) for the tiny shifts of nearby stars.",
    ], alt=["arcsecond"]),
    entry("hectare", "hectare", ["ha", "Area", "= " + n("10 000") + " m²"], [
        "A square 100 m on each side: one square hectometre. Used for land and farms. A full-size football pitch is about 0.7 ha.",
    ]),
    entry("litre", "litre", ["L or l", "Volume", "= 1 dm³ = 0.001 m³"], [
        "A cube 10 cm on each side. A millilitre is a cubic centimetre (cm³, once written cc).",
        "Both symbols are allowed. A capital L is often used so it can't be mistaken for the number 1.",
    ], alt=["liter"]),
    entry("tonne", "tonne", ["t", "Mass", "= " + n("1 000") + " kg = 1 Mg"], [
        "Called the metric ton in the US. It's close to, but not the same as, the British long ton (" + n("1 016") + " kg) and the US short ton (907 kg).",
    ], alt=["metric ton"]),
    entry("dalton", "dalton", ["Da", "Mass of atoms and molecules", "≈ " + n("1.660 54") + " × 10⁻²⁷ kg"], [
        "One twelfth of the mass of a carbon-12 atom, so about the mass of a proton or a neutron. Proteins are measured in kilodaltons (kDa).",
        "Its value in kilograms is measured, not fixed, so it's given here to six figures.",
    ], alt=["unified atomic mass unit", "u"]),
    entry("electronvolt", "electronvolt", ["eV", "Energy", "= " + n("1.602 176 634") + " × 10⁻¹⁹ J exactly"], [
        "The energy an electron gains when it is pushed through one volt. Used in atomic and particle physics: the Large Hadron Collider smashes protons together at 13.6 TeV.",
    ], alt=["electron volt"]),
    entry("neper", "neper", ["Np", "Ratio, on a logarithmic scale", "Natural logarithm"], [
        "Like the bel, but using the natural logarithm (base e). Mostly used in physics and engineering for how waves fade. 1 Np is about 8.686 dB.",
    ]),
    entry("bel", "bel", ["B", "Ratio, on a logarithmic scale", "Base-10 logarithm"], [
        "Each bel is ten times the power. It's nearly always used as the decibel.",
    ]),
    entry("decibel", "decibel", ["dB", "Ratio, on a logarithmic scale", "= 0.1 B"], [
        "Every 10 dB is ten times the power, and every 3 dB about twice the power.",
        "A decibel figure compares with a reference, which should be given: dB SPL for sound, against the quietest sound people can hear; dBm for radio power, against 1 mW.",
        "Quiet conversation is about 60 dB SPL. Long exposure above about 85 dB can damage hearing.",
    ]),
]

# --- 5. Binary prefixes --------------------------------------------------------------

BINARY = [
    ("kibi", "Ki", 1, "kilo"),
    ("mebi", "Mi", 2, "mega"),
    ("gibi", "Gi", 3, "giga"),
    ("tebi", "Ti", 4, "tera"),
    ("pebi", "Pi", 5, "peta"),
    ("exbi", "Ei", 6, "exa"),
    ("zebi", "Zi", 7, "zetta"),
    ("yobi", "Yi", 8, "yotta"),
    ("robi", "Ri", 9, "ronna"),
    ("quebi", "Qi", 10, "quetta"),
]

SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def binary_entry(name, sym, k, si):
    power = 10 * k
    value = 2 ** power
    more = (value / 10 ** (3 * k) - 1) * 100
    answer = [sym, f"2{str(power).translate(SUP)}" + (f" = 1024{str(k).translate(SUP)}" if k > 1 else "")]
    if k <= 4:
        answer.append("= " + n(f"{value:,}".replace(",", " ")))
    detail = [f"About {more:.1f}% more than {si} (10{str(3 * k).translate(SUP)})."]
    if k == 1:
        detail.append("Short for kilo binary. A kibibyte (KiB) is 1024 bytes. Its symbol has a capital K, unlike kilo.")
    if k == 3:
        detail.append("A gibibyte (GiB) is " + n("1 073 741 824") + " bytes. Memory chips come in these sizes, so \"16 GB\" of memory is really 16 GiB.")
    if k == 4:
        detail.append("A \"1 TB\" drive holds 10¹² bytes. Windows counts in tebibytes and gibibytes but labels them TB and GB, so it shows the drive as 931 GB.")
    if k >= 9:
        detail.append("Added in 2025, to match the SI prefixes of 2022.")
    return entry(name, name, answer, detail)


BINARY_INTRO = entry("binary-prefixes", "Binary prefixes", [
    "Powers of 1024, for computer memory and storage",
], [
    "Computers count in powers of two, and 2¹⁰ = 1024 is close to a thousand, so a kilobyte was often used for 1024 bytes. The gap grows with each step, and drive makers, operating systems and memory makers came to use the same names for different amounts.",
    "The IEC, which writes standards for electronics, created separate binary prefixes in 1998. They aren't part of the SI, whose prefixes always mean powers of ten: a kilobit is " + n("1 000") + " bits, and a kibibit 1024.",
])

# --- 6. Writing units correctly ---------------------------------------------------

WRITING = [
    entry("symbol-case", "Capitals and small letters", [
        "Symbols are case-sensitive: mW is a milliwatt, MW a megawatt",
    ], [
        "Get the case wrong and the meaning changes: m is the metre or milli, M is mega. ms is a millisecond, Ms a megasecond. mm is a millimetre, Mm a megametre.",
        "So write kg, not Kg or KG, and km, not Km or KM.",
    ]),
    entry("names-from-people", "Units named after people", [
        "Symbol has a capital, name doesn't: W, but watt",
    ], [
        "A symbol starts with a capital when the unit is named after a person: N (Isaac Newton), Pa (Blaise Pascal), Hz (Heinrich Hertz), Wb (Wilhelm Weber).",
        "The name itself is written in small letters, like any other word: 60 watts, 5 newtons. A capital is used only where any word would have one, such as at the start of a sentence.",
        "The exceptions: °C keeps its capital in its name, degree Celsius, and the litre may use a capital L although no one called Litre existed.",
    ]),
    entry("space-before-unit", "A space before the unit", [
        "25 kg, 3 m, 20 °C, not 25kg",
    ], [
        "Leave a space between the number and the unit's symbol, and keep them on the same line, using a non-breaking space if you can.",
        "The exceptions are the angle symbols, which go right after the number: 45°, 30′, 15″.",
        "The SI also puts a space before %: 50 %. Many publishers' styles write 50% instead.",
    ]),
    entry("no-plural-no-full-stop", "No s and no full stop", [
        "5 kg, not 5 kgs, and no full stop after kg",
    ], [
        "A symbol is not an abbreviation, so it never takes a full stop, except at the end of a sentence, and never takes an s for a plural.",
        "Names do take a plural, as normal words: 5 kilograms. Lux, hertz and siemens stay the same.",
    ]),
    entry("no-mixing", "Don't mix names and symbols", [
        "km/h or kilometres per hour, not km per hour",
    ], [
        "Use either names or symbols for a whole unit, not some of each.",
        "Avoid made-up abbreviations such as sec, hr, cc or kph. Use s, h, cm³ (or mL) and km/h.",
    ]),
    entry("combining-units", "Units multiplied and divided", [
        "N·m or N m for times, m/s or m·s⁻¹ for divide",
    ], [
        "Multiply with a raised dot or a space: N·m. Without one, mN would be a millinewton, not a metre times a newton.",
        "Divide with a slash, or a negative power: m/s or m·s⁻¹.",
        "Use only one slash, with brackets if needed: m/s², not m/s/s; J/(kg·K), not J/kg/K.",
    ]),
    entry("one-prefix", "One prefix at a time", [
        "nm, not mμm. mg, not μkg",
    ], [
        "A unit can have only one prefix. The kilogram already has one, so prefixes for mass go on the gram: 1 mg is a millionth of a kilogram.",
        "A prefix and its unit make a single symbol, and a power applies to both: 1 km² is 1 km × 1 km, a million square metres, not a thousand.",
    ]),
    entry("upright-italic", "Upright units, italic quantities", [
        "m = 5 kg: mass in italic, kilogram upright",
    ], [
        "In print, symbols for quantities, such as m for mass or t for time, are italic. Symbols for units and prefixes, such as m for metre, are always upright, whatever the text around them.",
    ]),
    entry("writing-numbers", "Writing the numbers", [
        n("1 000 000") + ", with thin spaces, not 1,000,000",
    ], [
        "The decimal marker can be a point or a comma, so the SI groups long numbers in threes with a thin space, never with a comma or point, to avoid confusion: " + n("1 234 567.891") + ". A four-digit number may be written without a space: 1234.",
        "Put a zero before the decimal marker: 0.5, not .5.",
    ]),
    entry("ranges-and-areas", "Ranges and sizes", [
        "10 m to 20 m, or (10 to 20) m; 35 cm × 48 cm",
    ], [
        "Give the unit for each number, or put the numbers in brackets with the unit after: 20 °C to 25 °C, (20 to 25) °C. 35 × 48 cm could be read as 35 times 48 cm.",
        "The same goes for a value and how far it could be out: (5.0 ± 0.1) g or 5.0 g ± 0.1 g.",
    ]),
    entry("bits-and-bytes", "Bits, bytes and binary prefixes", [
        "1 kB = " + n("1 000") + " bytes. 1 KiB = 1024 bytes",
    ], [
        "B is a byte and b or bit is a bit, and a byte is 8 bits. Broadband speeds are in megabits a second (Mbit/s), so 80 Mbit/s downloads about 10 MB a second.",
        "With SI prefixes, kilo always means a thousand: 1 kB is " + n("1 000") + " bytes and 1 MB a million. For powers of 1024, use the binary prefixes: KiB, MiB, GiB.",
    ]),
]


SHEET = {
    "schemaVersion": 1,
    "title": "SI Units and Prefixes",
    "description": "The seven SI base units and what fixes each, the 22 derived units with special names, made from base units, all 24 prefixes from quetta to quecto, the units used alongside the SI, binary prefixes such as kibi, and how to write units correctly.",
    "tags": ["metric", "physics", "measurement", "science", "engineering"],
    "sections": [
        {"id": "base-units", "title": "The seven base units", "entries": BASE},
        {"id": "derived-mechanics", "title": "Derived units: angles, motion, energy and heat", "entries": DERIVED_MECH},
        {"id": "derived-electricity", "title": "Derived units: electricity and magnetism", "entries": DERIVED_ELEC},
        {"id": "derived-light-radiation", "title": "Derived units: light, radiation and chemistry", "entries": DERIVED_OTHER},
        {"id": "prefixes", "title": "Prefixes, largest first", "entries": [PREFIX_INTRO] + [prefix_entry(*p) for p in PREFIXES]},
        {"id": "units-alongside", "title": "Units used alongside the SI", "entries": ALONGSIDE},
        {"id": "binary-prefixes-section", "title": "Binary prefixes (not SI)", "entries": [BINARY_INTRO] + [binary_entry(*b) for b in BINARY]},
        {"id": "writing-units", "title": "Writing units correctly", "entries": WRITING},
    ],
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "second", "kilogram", "kelvin", "newton", "joule", "watt", "volt", "ohm", "lumen", "sievert", "giga",
    "kilo", "milli", "nano", "hectare", "decibel", "kibi", "gibi", "space-before-unit", "bits-and-bytes",
]

ABOUT = {
    "group": "Science",
    "licence": "CC-BY-4.0",
    "credits": [],
    "preview": PREVIEW,
}


def main():
    os.makedirs(SHEET_DIR, exist_ok=True)
    for name, data in (("sheet.json", SHEET), ("about.json", ABOUT)):
        with open(os.path.join(SHEET_DIR, name), "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
    entries = sum(len(s["entries"]) for s in SHEET["sections"])
    print(f"Wrote {entries} entries in {len(SHEET['sections'])} sections.")


if __name__ == "__main__":
    main()
