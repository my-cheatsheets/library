"""Checks every age, margin and colour in units.py against the ICS's published chart data.

    python3 tools/geological-time-scale/check_ics.py            # downloads chart.ttl
    python3 tools/geological-time-scale/check_ics.py chart.ttl  # or reads a copy

The data is the RDF the ICS generates its online chart from, at
https://github.com/i-c-stratigraphy/chart (CC BY 4.0). It prints each difference, and exits
with 1 if there is any.
"""
import os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import units

TTL_URL = "https://raw.githubusercontent.com/i-c-stratigraphy/chart/main/chart.ttl"


def read_chart(text):
    """Each concept in the chart: its English name, ages, margins and colour."""
    found = {}
    for block in re.split(r"\n(?=gtsd:[A-Za-z0-9]+\n)", text):
        if not re.match(r"gtsd:[A-Za-z0-9]+\n", block) or "gts:rank" not in block or "skos:prefLabel" not in block:
            continue
        label = re.search(r'"([^"]+)"@en\b', block.split("skos:prefLabel", 1)[1])
        begin = re.search(r"time:hasBeginning\s*\[(.*?)\]", block, re.S)
        end = re.search(r"time:hasEnd\s*\[(.*?)\]", block, re.S)
        colour = re.search(r'schema:color "([^"]+)"', block)

        def field(match, name):
            value = match and re.search(name + r'\s+"?([0-9.]+)', match.group(1))
            return value.group(1) if value else None

        found[label.group(1)] = (field(begin, "gtsd:inMYA"), field(begin, "schema:marginOfError"),
                                 field(end, "gtsd:inMYA"), colour.group(1) if colour else None)
    return found


def main():
    if len(sys.argv) > 1:
        text = open(sys.argv[1], encoding="utf-8").read()
    else:
        text = urllib.request.urlopen(TTL_URL).read().decode("utf-8")
    chart = read_chart(text)
    problems = 0
    for key, (name, start, margin, end, colour, _) in units.ALL.items():
        if name not in chart:
            print(f"{name}: not in the chart data")
            problems += 1
            continue
        c_start, c_margin, c_end, c_colour = chart[name]
        same = (float(start) == float(c_start) and float(end) == float(c_end)
                and (margin is None) == (c_margin is None)
                and (margin is None or float(margin) == float(c_margin))
                and (colour is None or colour.upper() == (c_colour or "").upper()))
        if not same:
            print(f"{name}: units.py has {start} ±{margin} to {end} {colour}; "
                  f"the chart has {c_start} ±{c_margin} to {c_end} {c_colour}")
            problems += 1
    print(f"{len(units.ALL)} units checked, {problems} differences, against chart version {units.CHART_VERSION}")
    sys.exit(1 if problems else 0)


main()
