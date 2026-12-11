"""Checks the sheet's dates, places and parties against the Miller Center's fact panels.

    python3 tools/us-presidents/verify.py

Downloads each president's page from millercenter.org into pages/ (not committed), and
compares its birth date, death date, place of birth and party with build.py's.
Also checks each presidency's years against the House of Representatives' list, typed in
below from https://history.house.gov/Institution/Presidents-Coinciding/Presidents-Coinciding/
"""
import html, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, "pages")
sys.path.insert(0, HERE)
import build

# Miller Center's page for each person.
SLUG = {
    "george-washington": "washington", "john-adams": "adams", "thomas-jefferson": "jefferson",
    "james-madison": "madison", "james-monroe": "monroe", "john-quincy-adams": "jqadams",
    "andrew-jackson": "jackson", "martin-van-buren": "vanburen", "william-henry-harrison": "harrison",
    "john-tyler": "tyler", "james-k-polk": "polk", "zachary-taylor": "taylor", "millard-fillmore": "fillmore",
    "franklin-pierce": "pierce", "james-buchanan": "buchanan", "abraham-lincoln": "abraham-lincoln",
    "andrew-johnson": "johnson", "ulysses-s-grant": "grant", "rutherford-b-hayes": "hayes",
    "james-a-garfield": "garfield", "chester-a-arthur": "arthur", "grover-cleveland": "cleveland",
    "benjamin-harrison": "bharrison", "william-mckinley": "mckinley", "theodore-roosevelt": "roosevelt",
    "william-howard-taft": "taft", "woodrow-wilson": "wilson", "warren-g-harding": "harding",
    "calvin-coolidge": "coolidge", "herbert-hoover": "hoover", "franklin-d-roosevelt": "fdroosevelt",
    "harry-s-truman": "truman", "dwight-d-eisenhower": "eisenhower", "john-f-kennedy": "kennedy",
    "lyndon-b-johnson": "lbjohnson", "richard-nixon": "nixon", "gerald-ford": "ford", "jimmy-carter": "carter",
    "ronald-reagan": "reagan", "george-h-w-bush": "bush", "bill-clinton": "clinton", "george-w-bush": "gwbush",
    "barack-obama": "obama", "donald-trump": "trump", "joe-biden": "biden",
}

# Start and end years from the House's list, by number.
HOUSE_YEARS = {
    1: (1789, 1797), 2: (1797, 1801), 3: (1801, 1809), 4: (1809, 1817), 5: (1817, 1825), 6: (1825, 1829),
    7: (1829, 1837), 8: (1837, 1841), 9: (1841, 1841), 10: (1841, 1845), 11: (1845, 1849), 12: (1849, 1850),
    13: (1850, 1853), 14: (1853, 1857), 15: (1857, 1861), 16: (1861, 1865), 17: (1865, 1869), 18: (1869, 1877),
    19: (1877, 1881), 20: (1881, 1881), 21: (1881, 1885), 22: (1885, 1889), 23: (1889, 1893), 24: (1893, 1897),
    25: (1897, 1901), 26: (1901, 1909), 27: (1909, 1913), 28: (1913, 1921), 29: (1921, 1923), 30: (1923, 1929),
    31: (1929, 1933), 32: (1933, 1945), 33: (1945, 1953), 34: (1953, 1961), 35: (1961, 1963), 36: (1963, 1969),
    37: (1969, 1974), 38: (1974, 1977), 39: (1977, 1981), 40: (1981, 1989), 41: (1989, 1993), 42: (1993, 2001),
    43: (2001, 2009), 44: (2009, 2017), 45: (2017, 2021), 46: (2021, 2025), 47: (2025, None),
}

# Miller Center's party names, where they differ from the sheet's, and why.
PARTY_NOTES = {
    1: "Miller Center says Federalist; he never joined a party (see the oddities entry)",
    6: "Miller Center lists his whole career: Federalist, Democratic-Republican, Whig",
    10: "Miller Center says Democrat, Whig: elected as a Whig, earlier a Democrat",
    16: "Miller Center says Whig; Republican: a Whig before 1856",
    17: "Miller Center says Democrat; Unionist",
}

MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                       "September", "October", "November", "December"], 1)}


def page(person):
    os.makedirs(PAGES, exist_ok=True)
    path = os.path.join(PAGES, f"{person}.html")
    if not os.path.exists(path):
        subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "-o", path,
                        f"https://millercenter.org/president/{SLUG[person]}"], check=True)
        time.sleep(1)
    h = open(path).read()
    facts = {}
    for m in re.finditer(r"<label>([^<]+)</label>(.*?)</div>\s*</div>", h, re.S):
        facts[m.group(1)] = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
    return facts


def iso(text):
    m = re.match(r"(\w+) (\d+), (\d{4})", text or "")
    return f"{m.group(3)}-{MONTHS[m.group(1)]:02}-{int(m.group(2)):02}" if m else None


STATE_ABBR = {"MO": "Missouri"}

problems = []
for p in build.P:
    f = page(p["person"])
    n = p["n"]
    if iso(f.get("Birth Date")) != p["born"]:
        problems.append(f"{n} born {p['born']}, Miller Center {f.get('Birth Date')}")
    if iso(f.get("Death Date")) != p["died"]:
        problems.append(f"{n} died {p['died']}, Miller Center {f.get('Death Date')}")
    place = f.get("Birth Place", "")
    for abbr, state in STATE_ABBR.items():
        place = re.sub(rf"\b{abbr}\b", state, place)
    if p["born_in"] not in place and not (n == 7 and "North Carolina-South Carolina" in place):
        problems.append(f"{n} born in {p['born_in']}, Miller Center {place}")
    party = f.get("Political Party", "")
    if n not in PARTY_NOTES and p["party"].split(" ")[0].rstrip(",").replace("Democratic", "Democrat") not in party.replace("Democratic", "Democrat"):
        problems.append(f"{n} party {p['party']}, Miller Center {party}")
    if (p["start"], p["end"]) != HOUSE_YEARS[n]:
        problems.append(f"{n} years {p['start']}-{p['end']}, House {HOUSE_YEARS[n]}")
    numbers = f.get("President Number", "").split()
    if str(n) not in numbers:
        problems.append(f"{n} numbered {numbers} by Miller Center")

for n, note in PARTY_NOTES.items():
    print(f"note: {n}: {note}")
if problems:
    print("\n".join(problems))
    sys.exit(1)
print(f"All {len(build.P)} presidencies match.")
