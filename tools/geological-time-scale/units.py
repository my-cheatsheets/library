"""The units of geological time on the sheet, from the ICS International Chronostratigraphic Chart.

Each unit: (name, start, start margin, end, colour, symbol). Ages are in millions of years ago
(Ma), as the chart writes them, so "66.00" keeps its two decimal places. A margin of None means
the chart gives none. Colours are the chart's RGB hex codes, which follow the Commission for the
Geological Map of the World (CGMW). The symbol labels the unit in the drawings.

check_ics.py compares every figure here with the ICS's published chart data. Run it after the ICS
publishes a new version, and update CHART_VERSION with the figures.
"""

CHART_VERSION = "v2026/06"
CHART_URL = "https://stratigraphy.org/ICSchart/ChronostratChart2026-06.pdf"
DATA_URL = "https://github.com/i-c-stratigraphy/chart"

EONS = {
    "Hadean": ("Hadean", "4567", None, "4031", "#AE027E", "H"),
    "Archean": ("Archean", "4031", "3", "2500", "#F0047F", "A"),
    "Proterozoic": ("Proterozoic", "2500", None, "538.8", "#F73563", "P"),
    "Phanerozoic": ("Phanerozoic", "538.8", "0.6", "0", "#9AD9DD", "Ph"),
}

# The informal name for everything before the Phanerozoic.
PRECAMBRIAN = ("Precambrian", "4567", None, "538.8", "#F74370", "")

ERAS = {
    "Paleozoic": ("Paleozoic", "538.8", "0.6", "251.902", "#99C08D", "Pz"),
    "Mesozoic": ("Mesozoic", "251.902", "0.024", "66.00", "#67C5CA", "Mz"),
    "Cenozoic": ("Cenozoic", "66.00", None, "0", "#F2F91D", "Cz"),
}

PRECAMBRIAN_ERAS = {
    "Eoarchean": ("Eoarchean", "4031", "3", "3600", "#DA037F", ""),
    "Paleoarchean": ("Paleoarchean", "3600", None, "3200", "#F4449F", ""),
    "Mesoarchean": ("Mesoarchean", "3200", None, "2800", "#F768A9", ""),
    "Neoarchean": ("Neoarchean", "2800", None, "2500", "#F99BC1", ""),
    "Paleoproterozoic": ("Paleoproterozoic", "2500", None, "1600", "#F74370", ""),
    "Mesoproterozoic": ("Mesoproterozoic", "1600", None, "1000", "#FDB462", ""),
    "Neoproterozoic": ("Neoproterozoic", "1000", None, "538.8", "#FEB342", ""),
}

PERIODS = {
    "Cambrian": ("Cambrian", "538.8", "0.6", "486.85", "#7FA056", "Є"),
    "Ordovician": ("Ordovician", "486.85", "1.5", "443.1", "#009270", "O"),
    "Silurian": ("Silurian", "443.1", "1.0", "419.62", "#B3E1B6", "S"),
    "Devonian": ("Devonian", "419.62", "1.36", "358.86", "#CB8C37", "D"),
    "Carboniferous": ("Carboniferous", "358.86", "0.19", "298.9", "#67A599", "C"),
    "Permian": ("Permian", "298.9", "0.15", "251.902", "#F04028", "P"),
    "Triassic": ("Triassic", "251.902", "0.024", "201.4", "#812B92", "T"),
    "Jurassic": ("Jurassic", "201.4", "0.2", "143.1", "#34B2C9", "J"),
    "Cretaceous": ("Cretaceous", "143.1", "0.6", "66.00", "#7FC64E", "K"),
    "Paleogene": ("Paleogene", "66.00", None, "23.04", "#FD9A52", "Pg"),
    "Neogene": ("Neogene", "23.04", None, "2.58", "#FFE619", "N"),
    "Quaternary": ("Quaternary", "2.58", None, "0", "#F9F97F", "Q"),
}

PROTEROZOIC_PERIODS = {
    "Siderian": ("Siderian", "2500", None, "2300", "#F74F7C", ""),
    "Rhyacian": ("Rhyacian", "2300", None, "2050", "#F75B89", ""),
    "Orosirian": ("Orosirian", "2050", None, "1800", "#F76898", ""),
    "Statherian": ("Statherian", "1800", None, "1600", "#F875A7", ""),
    "Calymmian": ("Calymmian", "1600", None, "1400", "#FDC07A", ""),
    "Ectasian": ("Ectasian", "1400", None, "1200", "#FDCC8A", ""),
    "Stenian": ("Stenian", "1200", None, "1000", "#FED99A", ""),
    "Tonian": ("Tonian", "1000", None, "720", "#FEBF4E", ""),
    "Cryogenian": ("Cryogenian", "720", None, "635", "#FECC5C", ""),
    "Ediacaran": ("Ediacaran", "635", None, "538.8", "#FED96A", ""),
}

EPOCHS = {
    "Paleocene": ("Paleocene", "66.00", None, "56.00", "#FDA75F", "Pa"),
    "Eocene": ("Eocene", "56.00", None, "33.9", "#FDB46C", "Eo"),
    "Oligocene": ("Oligocene", "33.9", None, "23.04", "#FEC07A", "Ol"),
    "Miocene": ("Miocene", "23.04", None, "5.333", "#FFFF00", "Mi"),
    "Pliocene": ("Pliocene", "5.333", None, "2.58", "#FFFF99", "Pli"),
    "Pleistocene": ("Pleistocene", "2.58", None, "0.0117", "#FFEFAF", "Ple"),
    "Holocene": ("Holocene", "0.0117", None, "0", "#FEEBD2", "H"),
}

# The Holocene's three ages, for its entry.
HOLOCENE_AGES = {
    "Greenlandian": ("Greenlandian", "0.0117", None, "0.0082", "#FEECDB", ""),
    "Northgrippian": ("Northgrippian", "0.0082", None, "0.0042", "#FDECE4", ""),
    "Meghalayan": ("Meghalayan", "0.0042", None, "0", "#FDEDEC", ""),
}

# Boundaries the extinctions entries quote, which are stage boundaries on the chart.
STAGE_BOUNDARIES = {
    "Hirnantian": ("Hirnantian", "445.2", "0.9", "443.1", None, ""),
    "Famennian": ("Famennian", "372.15", "0.46", "358.86", None, ""),
}

ALL = {**EONS, "Precambrian": PRECAMBRIAN, **ERAS, **PRECAMBRIAN_ERAS, **PERIODS,
       **PROTEROZOIC_PERIODS, **EPOCHS, **HOLOCENE_AGES, **STAGE_BOUNDARIES}


def start(unit):
    return float(unit[1])


def end(unit):
    return float(unit[3])
