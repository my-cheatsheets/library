"""Builds the Kings and Queens of England and Britain sheet: sheet.json and about.json.

    python3 tools/kings-and-queens-of-england/build.py

Edit the text and dates here, then run it. The reign lengths, the longest and shortest
reigns and the counts are worked out from the dates, so they can't drift apart. The
portraits come from traced/ (see trace.py), and their credits from pictures.json.
"""
import json, os, sys, uuid
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "kings-and-queens-of-england")
TRACED_DIR = os.path.join(HERE, "traced")
PICTURES = os.path.join(HERE, "pictures.json")
IMAGE_SIZE = "8em"        # portraits grow with the reader's text
IMAGE_POSITION = "centre"
TODAY = date(2026, 12, 29)  # Charles III's reign is counted to here. Update when rebuilding.

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

# England changed from the Julian to the Gregorian calendar in September 1752. Dates
# before then are as they were written at the time (Old Style), with the year starting
# on 1 January. A reign that crosses the change is counted with its start moved to the
# new calendar, so it isn't 11 days too long.
CHANGEOVER = (1752, 9, 14)


def julian_to_gregorian(y, m, d):
    a = (14 - m) // 12
    yy, mm = y + 4800 - a, m + 12 * a - 3
    jdn = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083
    return date.fromordinal(jdn - 1721425)


def as_gregorian(t):
    return julian_to_gregorian(*t) if t < CHANGEOVER else date(*t)


def span(start, end):
    """Years, months and days from start to end, as dates are counted on a calendar."""
    if start < CHANGEOVER <= end:
        g = as_gregorian(start)
        start = (g.year, g.month, g.day)
    (y1, m1, d1), (y2, m2, d2) = start, end
    years, months, days = y2 - y1, m2 - m1, d2 - d1
    if days < 0:
        months -= 1
        pm, py = (m2 - 1, y2) if m2 > 1 else (12, y2 - 1)
        dim = [31, 29 if py % 4 == 0 and (py % 100 != 0 or py % 400 == 0 or end < CHANGEOVER) else 28,
               31, 30, 31, 30, 31, 31, 30, 31, 30, 31][pm - 1]
        days += dim
    if months < 0:
        years -= 1
        months += 12
    return years, months, days


def total_days(start, end):
    return (as_gregorian(end) - as_gregorian(start)).days


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def length_text(start, end):
    y, m, d = span(start, end)
    if y:
        return ", ".join([plural(y, "year")] + ([plural(m, "month")] if m else []))
    if m:
        return ", ".join([plural(m, "month")] + ([plural(d, "day")] if d else []))
    return plural(d, "day")


def fmt(t):
    y, m, d = t
    return f"{d} {MONTHS[m - 1]} {y}"


def today_tuple():
    return (TODAY.year, TODAY.month, TODAY.day)


# ---------------------------------------------------------------------------
# The monarchs. Each: id, label, other names, reigns, relation to the one before,
# details, and optional overrides:
#   reigns: list of (start, end) dates as (year, month, day); end None = reigning now
#   when / length: the text shown, where the dates are uncertain or need a word
#   house: shown in the detail, where the section doesn't say it
#   counted: False for claimants left out of the counts and records
# Reign dates follow Wikipedia's List of English monarchs and List of British monarchs,
# which follow the Handbook of British Chronology, and are checked against the years on
# the Royal Family's website. See the README.
# ---------------------------------------------------------------------------

def M(id, label, alt, reigns, relation, detail, **kw):
    return dict(id=id, label=label, alt=alt, reigns=reigns, relation=relation, detail=detail, **kw)


SAXON = [
    M("aethelstan", "Æthelstan", ["Athelstan", "Aethelstan"], [((927, 7, 12), (939, 10, 27))],
      "Son of Edward the Elder, King of the Anglo-Saxons",
      ["House of Wessex.",
       "The first king to rule all of England. He inherited Wessex and Mercia in 924 and added the Viking kingdom of York in 927.",
       "Beat an alliance of the Scots, the Vikings of Dublin and the Strathclyde Britons at the Battle of Brunanburh in 937."],
      when="927 – 27 October 939", length="12 years over all England, 15 from 924"),
    M("edmund-i", "Edmund I", ["Edmund the Magnificent", "Eadmund"], [((939, 10, 27), (946, 5, 26))],
      "Half-brother of Æthelstan",
      ["House of Wessex.",
       "Won back the north and the Five Boroughs of the East Midlands, which the Vikings had retaken after Æthelstan's death.",
       "Stabbed to death in a brawl at a feast at Pucklechurch, near Bristol."]),
    M("eadred", "Eadred", ["Edred"], [((946, 5, 26), (955, 11, 23))],
      "Brother of Edmund I",
      ["House of Wessex.",
       "Ended the Viking kingdom of York for good in 954, when its last king, Eric Bloodaxe, was driven out.",
       "Often ill, and never married."]),
    M("eadwig", "Eadwig", ["Edwy", "Eadwig All-Fair"], [((955, 11, 23), (959, 10, 1))],
      "Nephew of Eadred, and son of Edmund I",
      ["House of Wessex.",
       "Came to the throne at about 15. He quarrelled with Dunstan, the future Archbishop of Canterbury, and sent him into exile.",
       "From 957 his younger brother Edgar ruled north of the Thames, and Eadwig only the south."]),
    M("edgar", "Edgar", ["Edgar the Peaceful", "Edgar the Peaceable"], [((959, 10, 1), (975, 7, 8))],
      "Brother of Eadwig",
      ["House of Wessex.",
       "A peaceful reign, with the Church reformed under Archbishop Dunstan.",
       "Crowned at Bath in 973, late in his reign, with a service that later coronations were based on."]),
    M("edward-the-martyr", "Edward the Martyr", ["Edward II (Saxon)"], [((975, 7, 8), (978, 3, 18))],
      "Son of Edgar",
      ["House of Wessex.",
       "Murdered at Corfe in Dorset at about 16, probably by supporters of his half-brother Æthelred. He was soon honoured as a saint."]),
    M("aethelred-ii", "Æthelred II", ["Æthelred the Unready", "Ethelred the Unready", "Aethelred"],
      [((978, 3, 18), (1013, 12, 25)), ((1014, 2, 3), (1016, 4, 23))],
      "Half-brother of Edward the Martyr",
      ["House of Wessex.",
       "\"Unready\" is a pun on his name: it meant \"badly advised\", not unprepared.",
       "Paid huge sums, later called Danegeld, to buy off Viking raiders. In 1013 Sweyn of Denmark conquered England and Æthelred fled to Normandy. He came back when Sweyn died in 1014."],
      when="18 March 978 – late 1013, and early 1014 – 23 April 1016", length="About 38 years, in two spells",
      counted_days=round(37.9 * 365.25)),
    M("sweyn", "Sweyn Forkbeard", ["Sweyn", "Svein Forkbeard", "Swein"], [((1013, 12, 25), (1014, 2, 3))],
      "Conqueror. King of Denmark, no relation of Æthelred",
      ["House of Denmark.",
       "Conquered England in 1013 and was accepted as king when Æthelred fled. He died at Gainsborough a few weeks later, never crowned."],
      when="Late 1013 – 3 February 1014", length="A few weeks"),
    M("edmund-ii", "Edmund II", ["Edmund Ironside"], [((1016, 4, 23), (1016, 11, 30))],
      "Son of Æthelred II",
      ["House of Wessex.",
       "Fought Cnut all through 1016. After losing the Battle of Assandun in October, he agreed to split the kingdom: he kept Wessex and Cnut took the north.",
       "He died weeks later, and Cnut took the whole kingdom."]),
    M("cnut", "Cnut", ["Canute", "Cnut the Great", "Knut"], [((1016, 11, 30), (1035, 11, 12))],
      "Son of Sweyn Forkbeard",
      ["House of Denmark.",
       "Also became King of Denmark in 1018 and of Norway in 1028, ruling an empire round the North Sea.",
       "Married Æthelred's widow, Emma of Normandy.",
       "The story of him failing to hold back the tide was first told about a century after his death."],
      when="30 November 1016 – 12 November 1035"),
    M("harold-i", "Harold I", ["Harold Harefoot"], [((1035, 11, 12), (1040, 3, 17))],
      "Son of Cnut",
      ["House of Denmark.",
       "Ruled at first for his half-brother Harthacnut, who was busy in Denmark, and was accepted as king in his own right in 1037.",
       "When Harthacnut became king, he had Harold's body dug up and thrown into a marsh."],
      when="1035 (king from 1037) – 17 March 1040", length="4 years, counted from 1035"),
    M("harthacnut", "Harthacnut", ["Hardicanute", "Hardecanute"], [((1040, 3, 17), (1042, 6, 8))],
      "Half-brother of Harold I",
      ["House of Denmark.",
       "Unpopular for his heavy taxes. He invited his half-brother Edward back from exile in Normandy, and died after collapsing while drinking at a wedding feast in Lambeth.",
       "The last Danish king of England."]),
    M("edward-the-confessor", "Edward the Confessor", ["Edward III (Saxon)", "St Edward"], [((1042, 6, 8), (1066, 1, 5))],
      "Half-brother of Harthacnut, and son of Æthelred II",
      ["House of Wessex.",
       "Rebuilt Westminster Abbey as a great stone church, consecrated days before he died. He was made a saint in 1161.",
       "Died without children, leaving three men with claims to the throne: Harold Godwinson, William of Normandy and Harald Hardrada of Norway."]),
    M("harold-ii", "Harold II", ["Harold Godwinson"], [((1066, 1, 6), (1066, 10, 14))],
      "Brother-in-law of Edward the Confessor",
      ["House of Godwin.",
       "Beat the Norwegian invader Harald Hardrada at Stamford Bridge on 25 September 1066, then marched south to meet William.",
       "Killed at the Battle of Hastings, the last Anglo-Saxon king."]),
]

NORMANDY = [
    M("william-i", "William I", ["William the Conqueror", "William the Bastard"], [((1066, 12, 25), (1087, 9, 9))],
      "Conqueror. First cousin once removed of Edward the Confessor",
      ["Won the Battle of Hastings in 1066 and was crowned in Westminster Abbey on Christmas Day.",
       "Built castles across England, including the Tower of London, and at Christmas 1085 ordered the Domesday survey of who owned what, carried out in 1086."]),
    M("william-ii", "William II", ["William Rufus"], [((1087, 9, 26), (1100, 8, 2))],
      "Son of William I",
      ["Inherited England, while his elder brother Robert got Normandy.",
       "Built Westminster Hall. He was killed by an arrow while hunting in the New Forest."]),
    M("henry-i", "Henry I", ["Henry Beauclerc"], [((1100, 8, 5), (1135, 12, 1))],
      "Brother of William II",
      ["Took the crown three days after William's death, while their brother Robert was away on crusade.",
       "His only legitimate son, William, drowned in the wreck of the White Ship in 1120, so he named his daughter Matilda as his heir."]),
]

BLOIS = [
    M("stephen", "Stephen", ["Stephen of Blois", "King Stephen"], [((1135, 12, 22), (1154, 10, 25))],
      "Nephew of Henry I, and son of Henry's sister Adela",
      ["Seized the crown, though he and the barons had sworn to accept Henry's daughter Matilda.",
       "The civil war with Matilda that followed is called the Anarchy. Stephen was her prisoner for most of 1141.",
       "Agreed in 1153 that Matilda's son Henry would be king after him."]),
    M("matilda", "Matilda", ["Empress Matilda", "Maud", "Lady of the English"], [((1141, 4, 7), (1141, 11, 1))],
      "Daughter of Henry I, and cousin of Stephen",
      ["Never crowned, so she isn't usually counted as a monarch.",
       "Henry I's chosen heir. She held power in 1141 after Stephen was captured, and was named Lady of the English, but the Londoners drove her out before her coronation.",
       "Her son became Henry II."],
      when="Claimed the throne 1141", length="Held power for some months of 1141", counted=False),
]

PLANTAGENET = [
    M("henry-ii", "Henry II", ["Henry Curtmantle", "Henry Plantagenet"], [((1154, 12, 19), (1189, 7, 6))],
      "Grandson of Henry I, and son of Matilda",
      ["The first of the Plantagenets. With Anjou from his father and Aquitaine from his wife, Eleanor, he ruled from the Scottish border to the Pyrenees.",
       "Laid the foundations of English common law, with royal judges travelling the country.",
       "Knights who thought they were doing his will murdered Archbishop Thomas Becket in Canterbury Cathedral in 1170."]),
    M("richard-i", "Richard I", ["Richard the Lionheart", "Coeur de Lion"], [((1189, 9, 3), (1199, 4, 6))],
      "Son of Henry II",
      ["Spent only about six months of his reign in England.",
       "Led the Third Crusade. On the way home he was captured in Austria and handed to the Holy Roman Emperor, who held him until a huge ransom was paid.",
       "Died of a crossbow wound at a siege in France."]),
    M("john", "John", ["John Lackland", "King John"], [((1199, 5, 27), (1216, 10, 19))],
      "Brother of Richard I",
      ["Lost Normandy to the King of France in 1204.",
       "His rebellious barons made him agree to Magna Carta in 1215, which put the king under the law. He soon went back on it, and died during the war that followed."]),
    M("henry-iii", "Henry III", ["Henry of Winchester"], [((1216, 10, 28), (1272, 11, 16))],
      "Son of John",
      ["Became king at 9.",
       "Rebuilt Westminster Abbey in the Gothic style.",
       "Rebel barons led by Simon de Montfort held him captive in 1264–65. De Montfort's parliament of 1265 included men from the towns as well as the knights of the shires."]),
    M("edward-i", "Edward I", ["Edward Longshanks", "Hammer of the Scots"], [((1272, 11, 20), (1307, 7, 7))],
      "Son of Henry III",
      ["Conquered Wales in 1282–83 and built a ring of castles there, such as Caernarfon, Conwy and Harlech.",
       "Fought William Wallace and Robert the Bruce for Scotland, and died on his way to fight there again.",
       "Expelled England's Jews in 1290."]),
    M("edward-ii", "Edward II", ["Edward of Caernarfon"], [((1307, 7, 8), (1327, 1, 20))],
      "Son of Edward I",
      ["The first heir to the throne to be made Prince of Wales.",
       "Lost to Robert the Bruce's Scots at Bannockburn in 1314.",
       "Deposed by his wife, Isabella, and her lover, Roger Mortimer, and died in Berkeley Castle later in 1327, probably murdered."]),
    M("edward-iii", "Edward III", ["Edward of Windsor"], [((1327, 1, 25), (1377, 6, 21))],
      "Son of Edward II",
      ["Went to war with France in 1337, starting the Hundred Years' War, claimed its throne in 1340, and won at Crécy in 1346.",
       "The Black Death reached England in 1348 and killed perhaps a third or more of the people.",
       "Founded the Order of the Garter."]),
    M("richard-ii", "Richard II", ["Richard of Bordeaux"], [((1377, 6, 22), (1399, 9, 29))],
      "Grandson of Edward III, and son of Edward the Black Prince",
      ["Became king at 10. At 14 he faced the rebels of the Peasants' Revolt of 1381.",
       "Deposed by his cousin Henry Bolingbroke, and died in Pontefract Castle in 1400, probably starved."]),
]

LANCASTER = [
    M("henry-iv", "Henry IV", ["Henry Bolingbroke", "Henry of Bolingbroke"], [((1399, 9, 30), (1413, 3, 20))],
      "Cousin of Richard II, and son of John of Gaunt",
      ["Took the crown from Richard II.",
       "Spent much of his reign putting down revolts, including Owain Glyndŵr's rising in Wales and the Percys' in the north."]),
    M("henry-v", "Henry V", ["Henry of Monmouth"], [((1413, 3, 21), (1422, 8, 31))],
      "Son of Henry IV",
      ["Won the Battle of Agincourt in 1415.",
       "By the Treaty of Troyes in 1420 he married the French king's daughter, Catherine, and was made heir to France. He died two years later, in his mid-thirties."]),
    M("henry-vi", "Henry VI", [], [((1422, 9, 1), (1461, 3, 4)), ((1470, 10, 3), (1471, 4, 11))],
      "Son of Henry V",
      ["Became king at nine months old, the youngest ever, and was also crowned King of France in Paris.",
       "Lost almost all of England's lands in France. His bouts of mental illness helped start the Wars of the Roses.",
       "Deposed by Edward IV in 1461, restored in 1470 and deposed again in 1471. He died in the Tower of London soon after, probably murdered.",
       "Founded Eton College and King's College, Cambridge."],
      when="1 September 1422 – 4 March 1461, and 3 October 1470 – 11 April 1471"),
]

YORK = [
    M("edward-iv", "Edward IV", [], [((1461, 3, 4), (1470, 10, 3)), ((1471, 4, 11), (1483, 4, 9))],
      "Third cousin of Henry VI",
      ["Took the crown in 1461, in the Wars of the Roses, and held it weeks later at Towton, the bloodiest battle fought in England.",
       "Fled abroad when the Earl of Warwick, the \"Kingmaker\", turned against him and brought back Henry VI. He returned in 1471 and won at Barnet and Tewkesbury.",
       "William Caxton set up England's first printing press, at Westminster, in 1476."],
      when="4 March 1461 – 3 October 1470, and 11 April 1471 – 9 April 1483"),
    M("edward-v", "Edward V", [], [((1483, 4, 9), (1483, 6, 25))],
      "Son of Edward IV",
      ["Never crowned. He was 12 when his father died, and his uncle Richard took charge of him.",
       "Edward and his younger brother Richard were declared illegitimate. As the Princes in the Tower, they were never seen again after 1483."]),
    M("richard-iii", "Richard III", [], [((1483, 6, 26), (1485, 8, 22))],
      "Uncle of Edward V, and brother of Edward IV",
      ["Killed at the Battle of Bosworth, the last English king to die in battle.",
       "His skeleton was found under a car park in Leicester in 2012, and reburied in Leicester Cathedral in 2015."]),
]

TUDOR = [
    M("henry-vii", "Henry VII", ["Henry Tudor"], [((1485, 8, 22), (1509, 4, 21))],
      "Won the crown from Richard III. A distant cousin, with a claim through his mother's family",
      ["Married Edward IV's daughter Elizabeth of York, joining the two sides in the Wars of the Roses. The Tudor rose combines their red and white roses.",
       "Left the Crown rich after years of careful money-raising."]),
    M("henry-viii", "Henry VIII", [], [((1509, 4, 22), (1547, 1, 28))],
      "Son of Henry VII",
      ["Married six times. A rhyme for the wives' fates: divorced, beheaded, died; divorced, beheaded, survived.",
       "Broke with the Pope to end his first marriage, and made himself head of the Church of England in 1534. He then closed the monasteries and took their land.",
       "Wales was joined to England in law by the Acts of 1535 and 1542, and from 1541 he was King of Ireland."]),
    M("edward-vi", "Edward VI", [], [((1547, 1, 28), (1553, 7, 6))],
      "Son of Henry VIII and Jane Seymour",
      ["Became king at 9, and died at 15.",
       "England became firmly Protestant, with services in English from the Book of Common Prayer in 1549.",
       "Tried to leave the crown to his Protestant cousin Lady Jane Grey, passing over his half-sisters."]),
    M("lady-jane-grey", "Lady Jane Grey", ["Jane", "The Nine Days' Queen"], [((1553, 7, 10), (1553, 7, 19))],
      "Cousin of Edward VI, and great-niece of Henry VIII",
      ["Her reign is disputed. Edward named her as his heir, but Parliament had put his half-sister Mary next. Most lists include her, some don't.",
       "Proclaimed queen in London on 10 July 1553. The country rallied to Mary, and Jane was deposed nine days later.",
       "Beheaded in February 1554, at about 17."],
      length="9 days"),
    M("mary-i", "Mary I", ["Bloody Mary", "Mary Tudor"], [((1553, 7, 19), (1558, 11, 17))],
      "Half-sister of Edward VI, and daughter of Henry VIII and Catherine of Aragon",
      ["England's first queen to be crowned in her own right.",
       "Brought back the Catholic Church. Nearly 300 Protestants were burned for heresy, which earned her the name Bloody Mary.",
       "Married Philip of Spain, and lost Calais, England's last town in France, in 1558."]),
    M("elizabeth-i", "Elizabeth I", ["Good Queen Bess", "The Virgin Queen", "Gloriana"], [((1558, 11, 17), (1603, 3, 24))],
      "Half-sister of Mary I, and daughter of Henry VIII and Anne Boleyn",
      ["Settled the Church of England as Protestant.",
       "Her navy saw off the Spanish Armada in 1588.",
       "Never married, so the Tudors ended with her. The age of Shakespeare and of Drake's voyage round the world."]),
]

STUART = [
    M("james-i", "James I", ["James VI and I", "James VI of Scotland"], [((1603, 3, 24), (1625, 3, 27))],
      "Cousin of Elizabeth I, and great-great-grandson of Henry VII",
      ["Already King James VI of Scotland, from 1567. From 1603 England and Scotland shared a king, but stayed separate kingdoms.",
       "Catholic plotters tried to blow him up with Parliament in the Gunpowder Plot of 1605.",
       "The King James Bible, an English translation he ordered, came out in 1611."]),
    M("charles-i", "Charles I", [], [((1625, 3, 27), (1649, 1, 30))],
      "Son of James I",
      ["Ruled without Parliament for 11 years, from 1629. His quarrels with it led to the Civil War in 1642.",
       "Lost the war, was tried for treason, and was beheaded outside the Banqueting House in Whitehall. England's only executed king."]),
]

INTERREGNUM = [
    M("commonwealth", "The Commonwealth", ["Interregnum", "Rump Parliament"], [((1649, 1, 30), (1653, 12, 16))],
      "Not a monarch. England was a republic after Charles I's execution",
      ["Parliament abolished the monarchy and the House of Lords in 1649, and ruled through a Council of State.",
       "Scotland proclaimed Charles I's son king as Charles II, and crowned him in 1651. Cromwell's army beat him at Worcester that year, and he fled abroad."],
      counted=False),
    M("oliver-cromwell", "Oliver Cromwell", ["Lord Protector", "Old Ironsides"], [((1653, 12, 16), (1658, 9, 3))],
      "Not a monarch. A general of Parliament's army",
      ["Ruled as Lord Protector, a head of state, but turned down the crown when Parliament offered it in 1657.",
       "Led the New Model Army in the Civil War, and conquered Ireland and Scotland.",
       "After the Restoration his body was dug up and hanged, and his head put on a pole at Westminster Hall."],
      counted=False),
    M("richard-cromwell", "Richard Cromwell", ["Tumbledown Dick"], [((1658, 9, 3), (1659, 5, 7))],
      "Not a monarch. Son of Oliver Cromwell",
      ["Lord Protector after his father, but had no hold over the army, and was pushed out in 1659.",
       "Lived quietly until 1712. In 1660 Parliament invited Charles II back, the Restoration."],
      when="3 September 1658 – May 1659", length="About 8 months", counted=False),
]

STUART_RESTORED = [
    M("charles-ii", "Charles II", ["The Merry Monarch"], [((1660, 5, 29), (1685, 2, 6))],
      "Son of Charles I",
      ["Returned from exile in 1660, on his 30th birthday. Officially his reign is counted from his father's death in 1649.",
       "London had the Great Plague in 1665 and the Great Fire in 1666.",
       "Had many children by his mistresses, but none with his wife, so his brother James came next."]),
    M("james-ii", "James II", ["James VII of Scotland"], [((1685, 2, 6), (1688, 12, 23))],
      "Brother of Charles II",
      ["A Catholic king in a Protestant country. When his son was born in 1688, leading politicians invited his Protestant son-in-law, William of Orange, to invade.",
       "James fled to France, and Parliament said he had given up the throne: the Glorious Revolution.",
       "Lost the Battle of the Boyne in Ireland to William in 1690."]),
    M("mary-ii", "Mary II", [], [((1689, 2, 13), (1694, 12, 28))],
      "Daughter of James II",
      ["House of Stuart.",
       "Reigned jointly with her husband, William III, the only joint reign of two monarchs with equal title. They had to accept the Bill of Rights of 1689, which limited the Crown's powers.",
       "Died of smallpox at 32."]),
    M("william-iii", "William III", ["William of Orange", "William II of Scotland", "King Billy"], [((1689, 2, 13), (1702, 3, 8))],
      "Nephew and son-in-law of James II, and grandson of Charles I",
      ["House of Orange.",
       "Joint monarch with Mary II until her death in 1694, then reigned alone.",
       "Led Europe's alliance against Louis XIV's France. He died after his horse stumbled on a molehill and threw him."]),
    M("anne", "Anne", ["Queen Anne"], [((1702, 3, 8), (1714, 8, 1))],
      "Sister of Mary II, and daughter of James II",
      ["House of Stuart, its last monarch.",
       "England and Scotland became one kingdom, Great Britain, on 1 May 1707, making her its first monarch.",
       "Was pregnant at least 17 times, but none of her children outlived her."]),
]

HANOVER = [
    M("george-i", "George I", [], [((1714, 8, 1), (1727, 6, 11))],
      "Second cousin of Anne, and great-grandson of James I",
      ["Elector of Hanover in Germany. The Act of Settlement of 1701 gave the crown to his Protestant mother, Sophia, and her heirs, passing over dozens of closer Catholic relatives.",
       "Preferred French and German to English. Robert Walpole, in office from 1721, is counted as the first Prime Minister."]),
    M("george-ii", "George II", [], [((1727, 6, 11), (1760, 10, 25))],
      "Son of George I",
      ["The last British monarch to lead an army into battle, at Dettingen in 1743.",
       "The Jacobites, led by Bonnie Prince Charlie, tried to take the throne back for the Stuarts in 1745, and were crushed at Culloden in 1746."]),
    M("george-iii", "George III", ["Farmer George"], [((1760, 10, 25), (1820, 1, 29))],
      "Grandson of George II",
      ["Lost the American colonies in the War of Independence.",
       "Great Britain and Ireland became the United Kingdom on 1 January 1801.",
       "Bouts of mental illness ended his rule in 1811, and his son governed as Prince Regent for the rest of the reign."]),
    M("george-iv", "George IV", ["The Prince Regent", "Prinny"], [((1820, 1, 29), (1830, 6, 26))],
      "Son of George III",
      ["Regent from 1811 to 1820, the Regency.",
       "Known for spending: he built the Royal Pavilion in Brighton and remodelled Windsor Castle and Buckingham House.",
       "Tried to divorce his wife, Caroline, and had her shut out of his coronation."]),
    M("william-iv", "William IV", ["The Sailor King", "Silly Billy"], [((1830, 6, 26), (1837, 6, 20))],
      "Brother of George IV",
      ["Served in the Navy as a young man. He became king at 64, the oldest until Charles III.",
       "The Great Reform Act of 1832 changed who could vote, and an act of 1833 abolished slavery in most of the British Empire."]),
    M("victoria", "Victoria", ["Queen Victoria"], [((1837, 6, 20), (1901, 1, 22))],
      "Niece of William IV",
      ["The longest reign until Elizabeth II's. She became Empress of India in 1876.",
       "Married her cousin Albert, and mourned him for nearly 40 years after his death in 1861. Their nine children married into royal families across Europe.",
       "Hanover's crown could only pass to a man, so it went to her uncle, and Britain and Hanover parted."]),
]

SAXE_COBURG = [
    M("edward-vii", "Edward VII", ["Bertie"], [((1901, 1, 22), (1910, 5, 6))],
      "Son of Victoria and Prince Albert",
      ["House of Saxe-Coburg and Gotha, his father's family.",
       "Heir for almost 60 years, and king at 59.",
       "Helped bring about the Entente Cordiale with France in 1904."]),
]

WINDSOR = [
    M("george-v", "George V", [], [((1910, 5, 6), (1936, 1, 20))],
      "Son of Edward VII",
      ["King from 1910. In 1917, during the war with Germany, he changed the family's name from Saxe-Coburg and Gotha to Windsor.",
       "Reigned through the First World War and the founding of the Irish Free State.",
       "Gave the first royal Christmas broadcast, on the radio, in 1932."]),
    M("edward-viii", "Edward VIII", ["Duke of Windsor"], [((1936, 1, 20), (1936, 12, 11))],
      "Son of George V",
      ["Abdicated to marry Wallis Simpson, an American divorcee, and was never crowned.",
       "Became the Duke of Windsor, and lived mostly in France until his death in 1972."]),
    M("george-vi", "George VI", ["Bertie"], [((1936, 12, 11), (1952, 2, 6))],
      "Brother of Edward VIII",
      ["Never expected to be king. He worked hard to overcome a stammer.",
       "Stayed in London through the Blitz in the Second World War, and Buckingham Palace was bombed.",
       "The last Emperor of India. India became independent in 1947, and he dropped the title in 1948."]),
    M("elizabeth-ii", "Elizabeth II", ["The Queen", "Queen Elizabeth"], [((1952, 2, 6), (2022, 9, 8))],
      "Daughter of George VI",
      ["The longest reign of any British monarch. She became queen at 25, in Kenya, and was crowned in 1953.",
       "Saw the Empire become the Commonwealth, and worked with 15 Prime Ministers, from Winston Churchill to Liz Truss."]),
    M("charles-iii", "Charles III", ["The King", "King Charles"], [((2022, 9, 8), None)],
      "Son of Elizabeth II",
      ["Prince of Wales for 64 years, from 1958, longer than anyone, and king at 73, the oldest to come to the throne.",
       "Crowned in Westminster Abbey on 6 May 2023."]),
]

SECTIONS = [
    ("saxon-and-danish-kings", "Saxon and Danish kings (927–1066)", SAXON),
    ("normandy", "House of Normandy (1066–1135)", NORMANDY),
    ("blois", "House of Blois (1135–1154)", BLOIS),
    ("plantagenet", "Plantagenets, or Angevins (1154–1399)", PLANTAGENET),
    ("lancaster", "House of Lancaster (1399–1461, 1470–1471)", LANCASTER),
    ("york", "House of York (1461–1485)", YORK),
    ("tudor", "House of Tudor (1485–1603)", TUDOR),
    ("stuart", "House of Stuart (1603–1649)", STUART),
    ("commonwealth", "Commonwealth and Protectorate (1649–1660)", INTERREGNUM),
    ("stuart-restored", "Stuarts restored, and Orange (1660–1714)", STUART_RESTORED),
    ("hanover", "House of Hanover (1714–1901)", HANOVER),
    ("saxe-coburg-and-gotha", "House of Saxe-Coburg and Gotha (1901–1910)", SAXE_COBURG),
    ("windsor", "House of Windsor (from 1910, named 1917)", WINDSOR),
]

ALL = [m for _, _, ms in SECTIONS for m in ms]


def reign_end(r):
    return r[1] if r[1] is not None else today_tuple()


def reign_days(m):
    if "counted_days" in m:
        return m["counted_days"]
    return sum(total_days(r[0], reign_end(r)) for r in m["reigns"])


def when_text(m):
    if "when" in m:
        return m["when"]
    parts = []
    for s, e in m["reigns"]:
        if e is None:
            parts.append(f"{fmt(s)} – now")
        elif s[0] != e[0]:
            parts.append(f"{fmt(s)} – {fmt(e)}")
        elif s[1] != e[1]:
            parts.append(f"{s[2]} {MONTHS[s[1] - 1]} – {fmt(e)}")
        else:
            parts.append(f"{s[2]}–{fmt(e)}")
    return ", and ".join(parts)


def length_of(m):
    if "length" in m:
        return m["length"]
    s, e = m["reigns"][0][0], reign_end(m["reigns"][0])
    if len(m["reigns"]) > 1:
        days = reign_days(m)
        half = round(days / 365.2425 * 2) / 2
        y = f"{int(half)}½" if half % 1 else f"{int(half)}"
        return f"About {y} years in all, in two spells"
    text = length_text(s, e)
    return ("So far " + text[0].lower() + text[1:]) if m["reigns"][0][1] is None else text


# ---------------------------------------------------------------------------
# Pictures
# ---------------------------------------------------------------------------
PICS = {}
if os.path.exists(PICTURES):
    PICS = {p["id"]: p for p in json.load(open(PICTURES))}


def has_picture(mid):
    return mid in PICS and os.path.exists(os.path.join(TRACED_DIR, f"{mid}.svg"))


def picture(mid):
    return open(os.path.join(TRACED_DIR, f"{mid}.svg")).read().strip()


def describe(m, p):
    """The picture's description: its credit, without "Portrait of", cut to the limit."""
    text = p.get("description") or p["credit_text"].removeprefix("Portrait of ")
    text = text.split(" (")[0] if len(text) > 120 else text
    return text if len(text) <= 120 else text[:117].rsplit(" ", 1)[0] + "…"


def monarch_entry(m):
    e = {"id": m["id"], "label": m["label"]}
    if m["alt"]:
        e["alt"] = m["alt"]
    answer = [{"image": f"portrait-{m['id']}"}] if has_picture(m["id"]) else []
    when = when_text(m)
    answer += [{"text": when}, {"text": length_of(m)}, {"text": m["relation"]}]
    e["answer"] = answer
    e["detail"] = [{"text": t} for t in m["detail"]]
    return e


# ---------------------------------------------------------------------------
# Figures worked out from the dates
# ---------------------------------------------------------------------------
COUNTED = [m for m in ALL if m.get("counted", True)]
# Reigns since 1066 counted as monarchs: William I to Charles III. Lady Jane Grey is
# counted separately, as lists differ.
SINCE_1066 = [m for m in COUNTED if m["reigns"][0][0] >= (1066, 12, 25)]
SINCE_1066_NO_JANE = [m for m in SINCE_1066 if m["id"] != "lady-jane-grey"]
EXACT = [m for m in COUNTED if "length" not in m or m["id"] == "lady-jane-grey"]
BY_LENGTH = sorted(EXACT, key=reign_days, reverse=True)


def records():
    longest = [m for m in BY_LENGTH if m["id"] not in ("aethelred-ii",)][:5]
    shortest = sorted(EXACT, key=reign_days)[:5]
    return longest, shortest


def extras():
    longest, shortest = records()
    E = []

    def entry(id, label, alt, answer, detail=None, steps=None):
        e = {"id": id, "label": label}
        if alt:
            e["alt"] = alt
        e["answer"] = [{"text": t} for t in answer]
        d = []
        if steps:
            d.append({"steps": steps})
        d += [{"text": t} for t in (detail or [])]
        if d:
            e["detail"] = d
        return e

    E.append(entry("longest-reigns", "Longest reigns", ["Longest reigning monarchs"],
                   [f"{m['label']}: {length_of(m)}" for m in longest[:3]],
                   [f"Next come {longest[3]['label']} ({length_of(longest[3]).lower()}) and {longest[4]['label']} ({length_of(longest[4]).lower()}).",
                    f"Charles III's reign is counted to {fmt(today_tuple())}, when this sheet was made."]))
    E.append(entry("shortest-reigns", "Shortest reigns", ["Shortest reigning monarchs"],
                   [f"{m['label']}: {length_of(m)}" for m in shortest[:3]],
                   [f"Next come {shortest[3]['label']} ({length_of(shortest[3]).lower()}) and {shortest[4]['label']} ({length_of(shortest[4]).lower()}).",
                    "Sweyn Forkbeard reigned only a few weeks, but the exact dates aren't known, so he isn't ranked.",
                    "Lady Jane Grey's nine days are the shortest if she's counted, and Edward V's the shortest if she isn't."]))
    E.append(entry("how-many-monarchs", "How many monarchs since 1066", ["Number of kings and queens"],
                   [f"{len(SINCE_1066)}, from William I to Charles III, counting Lady Jane Grey",
                    "William III and Mary II count as two"],
                   [f"Without Jane, {len(SINCE_1066_NO_JANE)}. Lists differ on her, and on Empress Matilda, who isn't counted here.",
                    f"From Æthelstan in 927, this sheet has {len(COUNTED)} monarchs, counting Jane and Sweyn Forkbeard but not Matilda or the Cromwells."]))
    E.append(entry("youngest-and-oldest", "Youngest and oldest to come to the throne", ["Youngest monarch", "Oldest monarch"],
                   ["Youngest: Henry VI, at nine months old, in 1422",
                    "Oldest: Charles III, at 73, in 2022"],
                   ["Before Charles III, the oldest was William IV, at 64, in 1830.",
                    "Others who came to the throne as children include Henry III at 9, Richard II at 10, Edward V at 12 and Edward VI at 9."]))
    E.append(entry("regnal-numbers", "How regnal numbers work", ["Why Edward I is Edward I", "Royal numbers", "Two Elizabeths"],
                   ["Counted from the Norman Conquest of 1066",
                    "A monarch has no number until a second has the same name"],
                   ["There were three Anglo-Saxon King Edwards, but the next, in 1272, was Edward I, as the count starts again in 1066. The Saxons are told apart by nicknames, such as the Confessor.",
                    "So Elizabeth I was just Queen Elizabeth in her lifetime, and got her number when Elizabeth II came along. Victoria, Anne, John and Stephen have none.",
                    "Some names were simply used more: there have been eight Henrys and eight Edwards but only two Elizabeths and two Marys.",
                    "Scotland counts separately. James I of England was James VI of Scotland, and William III was William II there. Since 1953 the convention is to use whichever number is higher, England's or Scotland's."]))
    E.append(entry("when-a-reign-starts", "When a reign starts", ["Accession", "The king is dead, long live the king", "Reign dates"],
                   ["Since 1272, from the death or abdication of the last monarch, or within days of it",
                    "From 1066 to 1272, usually from the new king's coronation"],
                   ["Edward I was away on crusade when his father died, so his reign was counted from his father's funeral, four days later, not from his coronation. From then on the heir became king at once. That's why some kings before him have a gap between reigns on this sheet.",
                    "Dates before September 1752 are in the old Julian calendar, as written at the time, with the year starting on 1 January. Britain then moved to the Gregorian calendar by skipping 11 days.",
                    "Dates for the Saxon and Danish kings are less certain, and vary a little between sources."]))
    E.append(entry("rhyme", "A rhyme for the order since 1066", ["Mnemonic", "Remember the order"],
                   ["Will, Will, Henry, Stephen; Henry, Richard, John…"],
                   ["Ned is Edward, Bess is Elizabeth I and Will is William. The Cromwells aren't monarchs, so they're left out. Lady Jane Grey is left out too."],
                   steps=["Will, Will, Henry, Stephen; Henry, Richard, John,",
                          "Henry, Ned and Ned and Ned, then Richard; Henrys on:",
                          "Four, five, six; then Ned and Ned, then Richard, killed in fight;",
                          "Henry, Henry, Ned and Mary, Bess, the Tudors' last light.",
                          "James and Charles, then Charles and James, then Will and Mary, Anne;",
                          "Four Georges, William, Victoria, then Ned, as the 1900s began;",
                          "George, then Ned, who gave it up; then George, Elizabeth, Charles."]))
    E.append(entry("royal-houses", "The royal houses in order", ["Dynasties", "Royal families"],
                   ["Wessex, Denmark, Godwin, Normandy, Blois, Plantagenet", "Lancaster, York, Tudor, Stuart, Orange",
                    "Hanover, Saxe-Coburg and Gotha, Windsor"],
                   ["A new house starts when the crown passes through a woman, or to another family. Victoria was the last of the Hanoverians, and her son Edward VII took his father Prince Albert's family name.",
                    "Plantagenet comes from the sprig of broom, planta genista in Latin, said to have been worn by Henry II's father, Geoffrey of Anjou. The family only took it as a surname in the 1400s, so Henry II, Richard I and John are also called the Angevins, from Anjou.",
                    "Lancaster and York were two branches of the Plantagenets, both descended from Edward III.", "Some houses come round twice: Wessex returned between the Danish kings, and the Stuarts with Anne after William III."]))
    return E


ODDITIES = [
    {"id": "edgar-aetheling", "label": "Edgar Ætheling", "alt": ["Edgar the Atheling", "Edgar Atheling"],
     "answer": [{"text": "Chosen as king after Hastings in October 1066, but never crowned"},
                {"text": "Great-nephew of Edward the Confessor, and grandson of Edmund II"}],
     "detail": [{"text": "London's leaders chose him after Harold II was killed, but he was a teenager with no army. He gave in to William before William's coronation."},
                {"text": "Most lists of monarchs leave him out, though the Royal Family's website and some others include him, as king without a crown."}]},
    {"id": "henry-the-young-king", "label": "Henry the Young King", "alt": ["Young Henry"],
     "answer": [{"text": "Crowned in 1170, in his father Henry II's lifetime, but never reigned"},
                {"text": "Not counted, which is why Henry III is the third Henry"}],
     "detail": [{"text": "Crowning the heir early was a French custom, to secure the succession. He rebelled against his father, and died in 1183, before him."}]},
    {"id": "louis-of-france", "label": "Prince Louis of France", "alt": ["Louis VIII", "Louis the Lion"],
     "answer": [{"text": "Invited by the barons who rebelled against John, and proclaimed king in London in 1216"},
                {"text": "Never crowned, and gave up his claim in 1217"}],
     "detail": [{"text": "He held London and much of the south-east. After John died, many barons went over to the boy king Henry III, and Louis was beaten at Lincoln and at sea off Sandwich. He later became King Louis VIII of France."}]},
    {"id": "philip-of-spain", "label": "Philip of Spain", "alt": ["Philip II of Spain", "King Philip"],
     "answer": [{"text": "King of England by marriage to Mary I, from 1554 to 1558"},
                {"text": "Not counted as a monarch: he couldn't rule in his own right"}],
     "detail": [{"text": "The marriage treaty made him king for Mary's lifetime only, and kept him from bringing Spaniards into English government. He became King of Spain in 1556, and later sent the Armada against Elizabeth I."}]},
    {"id": "mary-queen-of-scots", "label": "Mary, Queen of Scots", "alt": ["Mary Stuart"],
     "answer": [{"text": "Queen of Scotland, 1542–1567. Never Queen of England"},
                {"text": "Mother of James VI and I, through whom the Stuarts came to the English throne"}],
     "detail": [{"text": "A great-granddaughter of Henry VII, so Catholics saw her as Elizabeth I's heir, or rival. She fled to England in 1568, was held prisoner for 19 years, and was beheaded in 1587 for plotting against Elizabeth."}]},
    {"id": "gaps-without-a-monarch", "label": "Times without a monarch", "alt": ["Interregnum", "Gaps"],
     "answer": [{"text": "1649–1660: the Commonwealth and Protectorate"},
                {"text": "December 1688 to February 1689, after James II fled"}],
     "detail": [{"text": "In the Middle Ages there were also short gaps between a king's death and the next king's coronation. See \"When a reign starts\"."},
                {"text": "The Commonwealth years are counted, officially, as part of Charles II's reign."}]},
]

BRITAIN = [
    {"id": "england-927", "label": "927: one kingdom of England", "alt": ["Kingdom of England"],
     "answer": [{"text": "Æthelstan takes York and becomes the first king of all England"}],
     "detail": [{"text": "Before then England was several kingdoms. Æthelstan's grandfather, Alfred the Great, was King of Wessex, and later of the Anglo-Saxons."}]},
    {"id": "wales-joined", "label": "1284 and 1535–42: Wales", "alt": ["Wales", "Prince of Wales"],
     "answer": [{"text": "Conquered by Edward I, then joined to England in law by Henry VIII"}],
     "detail": [{"text": "The Statute of Rhuddlan of 1284 brought Wales under the English Crown. The Laws in Wales Acts of 1535 and 1542 made it part of the kingdom of England. It never had its own kingdom title in the monarch's name."},
                {"text": "Since Edward II, the heir to the throne has usually been made Prince of Wales."}]},
    {"id": "ireland-1542", "label": "1541: King of Ireland", "alt": ["Ireland"],
     "answer": [{"text": "Henry VIII becomes King of Ireland, instead of Lord of Ireland, by an act of the Irish Parliament"}],
     "detail": [{"text": "English kings had been Lords of Ireland since Henry II's time. Ireland stayed a separate kingdom with the same monarch until 1801."}]},
    {"id": "union-of-the-crowns", "label": "1603: one king for England and Scotland", "alt": ["Union of the Crowns"],
     "answer": [{"text": "James VI of Scotland becomes James I of England"}],
     "detail": [{"text": "Two kingdoms with their own parliaments, laws and churches, sharing one monarch. James called himself King of Great Britain, but it wasn't yet a single country."}]},
    {"id": "great-britain-1707", "label": "1707: Kingdom of Great Britain", "alt": ["Act of Union", "Acts of Union"],
     "answer": [{"text": "England and Scotland unite on 1 May 1707, under Anne"}],
     "detail": [{"text": "One parliament, at Westminster, but Scotland kept its own law, courts and church. From here the monarch is \"of Great Britain\", not \"of England\"."}]},
    {"id": "united-kingdom-1801", "label": "1801: the United Kingdom", "alt": ["UK", "Union with Ireland"],
     "answer": [{"text": "Great Britain and Ireland unite on 1 January 1801, under George III"}],
     "detail": [{"text": "The United Kingdom of Great Britain and Ireland. The new Union Flag added the cross of St Patrick."},
                {"text": "After most of Ireland left as the Irish Free State in 1922, the name became the United Kingdom of Great Britain and Northern Ireland, in 1927."}]},
]


# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "aethelstan", "cnut", "william-i", "henry-ii", "richard-i", "henry-v", "richard-iii", "henry-viii",
    "lady-jane-grey", "elizabeth-i", "charles-i", "oliver-cromwell", "charles-ii", "anne", "george-iii",
    "victoria", "elizabeth-ii", "mary-queen-of-scots", "great-britain-1707", "longest-reigns",
]


def sheet_id():
    """The sheet's own ID, which never changes: kept from the file, or a new one if there's no file yet."""
    path = os.path.join(SHEET_DIR, "sheet.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            kept = json.load(f).get("id")
        if kept:
            return kept
    return str(uuid.uuid4())


def build():
    sections = []
    for sid, title, ms in SECTIONS:
        sections.append({"id": sid, "title": title, "entries": [monarch_entry(m) for m in ms]})
    sections.append({"id": "claimants-and-gaps", "title": "Claimants, gaps and near-misses", "entries": ODDITIES})
    sections.append({"id": "england-to-britain", "title": "From England to Britain", "entries": BRITAIN})
    sections.append({"id": "records-and-numbers", "title": "Records, numbers and a rhyme", "entries": extras()})

    images = []
    # One credit for the public domain pictures, as one each would fill the sheet's page. Each picture's
    # description names its source too. Any other licence needs a credit of its own.
    credits = DATA_CREDITS + [PICTURES_CREDIT]
    for m in ALL:
        if has_picture(m["id"]):
            p = PICS[m["id"]]
            images.append({"id": f"portrait-{m['id']}", "svg": picture(m["id"]),
                           "description": describe(m, p),
                           "size": IMAGE_SIZE, "position": IMAGE_POSITION})
            if p["licence"] != "Public domain":
                credits.append({"text": p["credit_text"], "url": p["page_url"]})

    sheet = {
        "schemaVersion": 1,
        "id": sheet_id(),
        "title": "Kings and Queens of England and Britain",
        "description": "Every monarch from Æthelstan, the first king of all England in 927, to Charles III, house by house: when each reigned, for how long, how they were related to the one before, and a fact or two. Then the claimants and gaps, how England became Britain, and the records.",
        "tags": ["history", "monarchy", "royal family", "uk", "britain", "tudors", "quiz"],
    }
    if images:
        sheet["images"] = images
    sheet["sections"] = sections

    os.makedirs(SHEET_DIR, exist_ok=True)
    with open(os.path.join(SHEET_DIR, "sheet.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(sheet, f, ensure_ascii=False, indent=2)
        f.write("\n")
    about = {"group": "History", "licence": "CC-BY-4.0", "credits": credits, "preview": PREVIEW}
    with open(os.path.join(SHEET_DIR, "about.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(about, f, ensure_ascii=False, indent=2)
        f.write("\n")
    n = sum(len(s["entries"]) for s in sections)
    size = os.path.getsize(os.path.join(SHEET_DIR, "sheet.json"))
    print(f"{n} entries in {len(sections)} sections, {len(images)} portraits, {size / 1024:.0f} KB")


DATA_CREDITS = [
    {"text": "Reign dates: Wikipedia, List of English monarchs (following the Handbook of British Chronology)",
     "url": "https://en.wikipedia.org/wiki/List_of_English_monarchs"},
    {"text": "Reign dates after 1707: Wikipedia, List of British monarchs",
     "url": "https://en.wikipedia.org/wiki/List_of_British_monarchs"},
    {"text": "Reign years checked against: The Royal Family, English Monarchs and United Kingdom Monarchs",
     "url": "https://www.royal.uk/english-monarchs-ad-400-1603"},
]

PICTURES_CREDIT = {
    "text": "Portraits: traced from public domain pictures on Wikimedia Commons, each listed with its source",
    "url": "https://github.com/my-cheatsheets/library/blob/main/tools/kings-and-queens-of-england/PICTURES.md"}


def write_picture_list():
    """PICTURES.md, which the sheet's credit links to: every portrait, its source and its licence."""
    rows = [PICS[m["id"]] for m in ALL if has_picture(m["id"])]
    lines = ["# Kings and Queens of England and Britain: the portraits' sources", "",
             "Each portrait in the sheet is traced from a picture on Wikimedia Commons. `build.py` writes this list from `pictures.json`.", "",
             "| Portrait | Traced from | Licence |", "|---|---|---|"]
    for p in rows:
        source = p["credit_text"].split(", traced from ", 1)[1]
        lines.append(f"| {p['name']} | [{source[0].upper() + source[1:]}]({p['page_url']}) | {p['licence']} |")
    with open(os.path.join(HERE, "PICTURES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    if "--figures" in sys.argv:
        for m in sorted(ALL, key=reign_days, reverse=True):
            print(f"{m['label']:24} {reign_days(m):6}  {when_text(m)}  |  {length_of(m)}")
        sys.exit()
    build()
    write_picture_list()
