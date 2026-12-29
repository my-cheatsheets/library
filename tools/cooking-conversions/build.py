"""Builds the Cooking Conversions sheet: sheet.json and about.json.

    python3 tools/cooking-conversions/build.py

Edit the text and figures here, then run it. Every figure worked out from a
definition (spoons, cups, pints, ounces, °F, tin areas) is computed below, and
the script stops if a rounded figure on the sheet doesn't match its exact value.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "cooking-conversions")

# Exact definitions
US_FL_OZ = 29.5735295625       # ml (US customary)
UK_FL_OZ = 28.4130625          # ml (imperial)
US_CUP = 8 * US_FL_OZ          # 236.588 ml
US_TBSP = US_CUP / 16          # 14.787 ml
US_TSP = US_TBSP / 3           # 4.929 ml
US_PINT = 16 * US_FL_OZ        # 473.176 ml
UK_PINT = 20 * UK_FL_OZ        # 568.261 ml
OZ = 28.349523125              # g (avoirdupois)
LB = 16 * OZ                   # 453.592 g


def near(value, shown, tolerance):
    """Stops the build if a figure shown on the sheet is further than `tolerance` from the exact value."""
    if abs(value - shown) > tolerance:
        raise SystemExit(f"Figure {shown} doesn't match {value:.3f}")
    return shown


def t(s):
    return {"text": s}


def entry(id, label, answer, detail=None, alt=None):
    e = {"id": id, "label": label}
    if alt:
        e["alt"] = alt
    e["answer"] = [t(a) if isinstance(a, str) else a for a in answer]
    if detail:
        e["detail"] = [t(d) if isinstance(d, str) else d for d in detail]
    return e


def c_of(f):
    return (f - 32) * 5 / 9


# ---------------------------------------------------------------- spoons and cups

near(US_TSP, 4.9, 0.05)
near(US_TBSP, 14.8, 0.05)
near(US_CUP, 236.6, 0.05)

CUP_FRACTIONS = [
    # (id, label, tablespoons and teaspoons, ml shown)
    ("quarter-cup", "¼ cup", "4 tablespoons", 1 / 4, 60),
    ("third-cup", "⅓ cup", "5 tablespoons and 1 teaspoon", 1 / 3, 80),
    ("half-cup", "½ cup", "8 tablespoons", 1 / 2, 120),
    ("two-thirds-cup", "⅔ cup", "10 tablespoons and 2 teaspoons", 2 / 3, 160),
    ("three-quarters-cup", "¾ cup", "12 tablespoons", 3 / 4, 180),
]

spoons = [
    entry("teaspoon", "Teaspoon", ["5 ml"],
          ["Shortened to tsp, or a small t in American recipes.",
           "A US teaspoon is 4.9 ml, which is the same in practice.",
           "Recipes mean a level spoonful: fill it, then scrape the top flat with a knife."],
          alt=["tsp"]),
    entry("dessertspoon", "Dessertspoon", ["10 ml, or 2 teaspoons"],
          ["Used in older British recipes, and shortened to dsp. American recipes don't use it."],
          alt=["dsp"]),
    entry("tablespoon", "Tablespoon", ["15 ml, or 3 teaspoons"],
          ["Shortened to tbsp, or a capital T in American recipes.",
           "In Australia a tablespoon is 20 ml, or 4 teaspoons. For an Australian recipe, use a 15 ml spoon and add another teaspoon each time.",
           "A US tablespoon is 14.8 ml, which is the same in practice."],
          alt=["tbsp", "tbs"]),
    entry("us-cup", "Cup (US)", ["About 240 ml", "16 tablespoons"],
          [f"Exactly {US_CUP:.1f} ml: 8 US fluid ounces, or half a US pint. US food labels round it to 240 ml.",
           "American recipes measure dry ingredients by the cup too, but a cup of flour and a cup of sugar weigh very different amounts. See the cups to grams section, and weigh where you can."],
          alt=["American cup", "c"]),
    entry("metric-cup", "Cup (metric)", ["250 ml"],
          ["Used in Australian, New Zealand and most Canadian recipes. It's about 6% bigger than a US cup, which matters little except in baking.",
           "Japanese recipes use a 200 ml cup, and a rice cooker's cup holds about 180 ml."],
          alt=["Australian cup", "Canadian cup"]),
] + [
    entry(id, label, [f"{spoons_text}", f"About {near(US_CUP * frac, ml, 3)} ml"])
    for id, label, spoons_text, frac, ml in CUP_FRACTIONS
] + [
    entry("cup-in-a-british-recipe", "Cup in an old British recipe", ["Not a fixed measure"],
          ["Older British recipes sometimes mean an ordinary teacup or breakfast cup, which vary in size.",
           "If every ingredient is in cups, use the same cup for all of them, and the proportions stay right."],
          alt=["Teacup", "Breakfast cup"]),
    entry("pinch-dash", "Pinch, dash and smidgen", ["No fixed amount: a small taste", "Dash about ⅛ teaspoon, pinch about 1⁄16"],
          ["A pinch is what you can hold between a finger and thumb.",
           "A dash of a liquid, such as Tabasco, means a few drops or a quick shake.",
           "Some sets of mini measuring spoons are marked with them: a dash is ⅛ teaspoon, a pinch 1⁄16 and a smidgen 1⁄32. That's a maker's custom, not a standard."],
          alt=["Pinch", "Dash", "Smidgen"]),
]

# ---------------------------------------------------------------- liquids

near(UK_FL_OZ, 28.4, 0.05)
near(US_FL_OZ, 29.6, 0.05)
near(UK_PINT, 568, 0.5)
near(US_PINT, 473, 0.5)

liquids = [
    entry("fluid-ounce", "Fluid ounce", ["UK: 28.4 ml", "US: 29.6 ml"],
          ["Shortened to fl oz. The two differ by only 4%, so a few fluid ounces are the same either way. The difference is in the pint, which has 20 UK fluid ounces but only 16 US ones.",
           "A UK fluid ounce of water weighs almost exactly 1 ounce (28 g). A fluid ounce isn't a weight, though: an ounce of flour fills far more than a fluid ounce."],
          alt=["fl oz"]),
    entry("pint", "Pint", ["UK: 568 ml, or 20 fl oz", "US: 473 ml, or 16 fl oz"],
          [f"A US pint is about five-sixths of a UK pint: {US_PINT / UK_PINT:.0%}.",
           f"Half a UK pint is {near(UK_PINT / 2, 284, 0.5)} ml. Half a US pint is a cup, about 240 ml.",
          ],
          alt=["pt"]),
    entry("quart", "Quart", ["US: 946 ml, or 4 cups", "UK: 1.14 litres"],
          [f"A quart is 2 pints, so it's {near(2 * US_PINT, 946, 0.5)} ml in an American recipe, a little under a litre.",
           f"A US gallon is 4 US quarts, {4 * 2 * US_PINT / 1000:.2f} litres. A UK gallon is {8 * UK_PINT / 1000:.2f} litres."],
          alt=["qt"]),
    entry("litre", "1 litre", ["1¾ UK pints", "About 4¼ US cups"],
          [f"Exactly {1000 / UK_PINT:.2f} UK pints, {1000 / US_PINT:.2f} US pints, or {1000 / US_CUP:.2f} US cups.",
           f"100 ml is about 3½ UK fluid ounces ({100 / UK_FL_OZ:.2f}), or 3⅜ US ones ({100 / US_FL_OZ:.2f})."],
          alt=["l", "1000 ml"]),
    entry("weigh-liquids", "Weighing water and milk", ["1 ml of water weighs 1 g"],
          ["So you can weigh water on kitchen scales instead of using a jug, and it's more accurate. Milk is very slightly heavier: 100 ml weighs about 103 g, close enough to count as 100 g.",
           "Oil is lighter: 100 ml weighs about 91 g. Honey and syrup are much heavier: about 140 g for 100 ml."],
          alt=["Millilitres to grams"]),
]
near(1000 / UK_PINT, 1.76, 0.005)
near(1000 / US_CUP, 4.23, 0.005)

# ---------------------------------------------------------------- weight

near(OZ, 28.35, 0.001)
near(LB, 453.6, 0.05)

WEIGHTS = [
    # (id, label, ounces, grams shown, rough UK figure or None)
    ("one-ounce", "1 oz", 1, 28, "25 g"),
    ("two-ounces", "2 oz", 2, 57, "50 g"),
    ("four-ounces", "4 oz (¼ lb)", 4, 113, "100 g or 110 g"),
    ("six-ounces", "6 oz", 6, 170, "175 g"),
    ("eight-ounces", "8 oz (½ lb)", 8, 227, "225 g"),
    ("twelve-ounces", "12 oz (¾ lb)", 12, 340, "350 g"),
    ("one-pound", "1 lb (16 oz)", 16, 454, "450 g"),
    ("two-pounds", "2 lb", 32, 907, "900 g"),
]

weights = [
    entry("ounce", "Ounce", ["28 g"],
          [f"Exactly {OZ:.2f} g, and shortened to oz. The UK and US ounce are the same.",
           "Many British recipes from the switch to metric round 1 oz to 25 g, to keep the sums easy. That's fine, as long as every ingredient in the recipe is rounded the same way: the cake comes out about 12% smaller.",
           "A fluid ounce is a volume, not a weight. See Liquids."],
          alt=["oz"]),
    entry("pound", "Pound", ["454 g, or 16 oz"],
          [f"Exactly {LB:.1f} g, and shortened to lb. The UK and US pound are the same."],
          alt=["lb"]),
] + [
    entry(id, label, [f"{near(oz * OZ, g, 0.5)} g"],
          [f"Older British recipes often round it to {uk}."] if uk else None)
    for id, label, oz, g, uk in WEIGHTS
] + [
    entry("hundred-grams", "100 g", ["3½ oz"], [f"Exactly {100 / OZ:.2f} oz."]),
    entry("kilogram", "1 kg", ["2 lb 3 oz", "2.2 lb"],
          [f"Exactly {1000 / LB:.3f} lb. A 1 kg bag of flour or sugar is a little over 2 lb."],
          alt=["Kilo"]),
]
near(100 / OZ, 3.5, 0.03)
near((1000 / LB - 2) * 16, 3, 0.3)

# ---------------------------------------------------------------- cups to grams
# (id, label, grams shown, King Arthur g per cup, USDA g per cup, detail, alt)
# King Arthur Baking ingredient weight chart, and USDA FoodData Central (SR Legacy) portion weights.
CUPS = [
    ("plain-flour", "Plain flour", 125, 120, 125,
     "Spooned into the cup and levelled. Scooped straight from the bag, a cup can weigh 140 g or more.", ["All-purpose flour"]),
    ("self-raising-flour", "Self-raising flour", 120, 113, 125, None, ["Self-rising flour"]),
    ("bread-flour", "Strong bread flour", 130, 120, 137, None, ["Bread flour"]),
    ("wholemeal-flour", "Wholemeal flour", 120, 113, 120, None, ["Whole wheat flour"]),
    ("granulated-sugar", "Granulated sugar", 200, 198, 200, None, ["White sugar", "Sugar"]),
    ("caster-sugar", "Caster sugar", 200, 190, None,
     "Close enough to granulated sugar to use the same figure.", ["Superfine sugar"]),
    ("brown-sugar", "Brown sugar, packed", 220, 213, 220,
     "American recipes mean pressed firmly into the cup. Loosely spooned, a cup weighs about 145 g.", ["Light brown sugar", "Dark brown sugar", "Soft brown sugar"]),
    ("icing-sugar", "Icing sugar", 120, 113, 120,
     "Not sifted. Sifted first, a cup weighs about 100 g.", ["Powdered sugar", "Confectioners' sugar"]),
    ("butter-cup", "Butter", 225, 226, 227,
     "A cup is 2 US sticks. See Butter and eggs.", None),
    ("rice", "Rice, uncooked", 190, 198, 185,
     "Long-grain white rice. Short-grain rice is a little heavier, about 200 g.", ["Long-grain rice"]),
    ("oats", "Rolled oats", 90, 113, 81,
     "Sources differ most here, because oat flakes vary in size: from about 80 g to about 115 g. Weigh them if it matters.", ["Porridge oats"]),
    ("grated-cheese", "Grated cheese", 115, 113, 113,
     "Hard cheese such as Cheddar, coarsely grated and not pressed down. Finely grated Parmesan is lighter, about 100 g.", ["Shredded cheese", "Cheddar"]),
    ("honey", "Honey", 340, 336, 339,
     "Oil the cup first and it slides out cleanly.", None),
    ("golden-syrup", "Golden syrup, treacle or corn syrup", 340, None, None,
     "About the same as honey. Golden syrup isn't on either chart, so its figure is from honey and the other syrups. Sources for corn syrup: 312 g (King Arthur Baking), 341 g (USDA). For molasses (black treacle): 340 g (King Arthur Baking), 337 g (USDA).", ["Corn syrup", "Molasses", "Black treacle"]),
    ("maple-syrup", "Maple syrup", 315, 312, 315, None, None),
    ("cocoa", "Cocoa powder", 85, 84, 86, "Unsweetened cocoa, not drinking chocolate.", ["Cocoa"]),
    ("chopped-nuts", "Chopped nuts", 115, 113, 117,
     "Walnuts, pecans or hazelnuts. Whole almonds are heavier, about 145 g.", ["Walnuts", "Pecans", "Hazelnuts"]),
    ("ground-almonds", "Ground almonds", 95, 96, 95, None, ["Almond flour", "Almond meal"]),
    ("cornflour", "Cornflour", 120, 112, 128, None, ["Cornstarch"]),
    ("raisins", "Raisins or sultanas", 150, 149, 145, None, ["Dried fruit", "Sultanas"]),
    ("chocolate-chips", "Chocolate chips", 170, 170, 168, None, None),
    ("desiccated-coconut", "Desiccated coconut", 90, 85, 93, None, ["Shredded coconut"]),
    ("water-milk", "Water or milk", 240, None, None,
     "A US cup is 237 ml, and 1 ml of water weighs 1 g. Milk is very slightly heavier.", ["Milk", "Water", "Cream"]),
]

cups_to_grams = [
    entry("why-weigh", "Why weigh instead of using cups?", ["A cup of flour can vary by 20 g or more"],
          ["It depends how the cup is filled: scooped, spooned or shaken down. Scales give the same amount every time, which matters most in baking.",
           "The figures here are for 1 US cup, rounded, and are approximate: two good sources rarely agree to the gram. For a metric cup (250 ml), add about 6%.",
           "To measure a cup of flour, spoon it into the cup without pressing, then level the top with a knife."]),
]
for id, label, g, ka, usda, detail, alt in CUPS:
    # The figure shown must lie within 10 g of each source that lists it (oats excepted: sources differ by 32 g).
    for source in (ka, usda):
        if source is not None and id not in ("oats", "golden-syrup"):
            near(source, g, 10)
    if id == "water-milk":
        near(US_CUP, g, 4)
    parts = [detail] if detail else []
    if ka and usda:
        parts.append(f"Sources: {ka} g (King Arthur Baking), {usda} g (USDA).")
    elif ka:
        parts.append(f"Source: {ka} g (King Arthur Baking).")
    answer = [f"About {g} g per cup"]
    if g >= 60:
        answer.append(f"About {round(g / 16)} g per tablespoon")
    cups_to_grams.append(entry(id, label, answer, parts, alt=alt))

# ---------------------------------------------------------------- oven temperatures
# (gas mark label, id, °F, °C, description). Fan: 20 °C lower.
# Which?'s oven temperature table for gas marks 1 to 9; ¼ and ½ from the gas mark scale's 25 °F steps.
OVEN = [
    ("¼", "gas-mark-quarter", 225, 110, "Very cool"),
    ("½", "gas-mark-half", 250, 120, "Very cool"),
    ("1", "gas-mark-1", 275, 140, "Cool"),
    ("2", "gas-mark-2", 300, 150, "Cool"),
    ("3", "gas-mark-3", 325, 160, "Moderate"),
    ("4", "gas-mark-4", 350, 180, "Moderate"),
    ("5", "gas-mark-5", 375, 190, "Moderately hot"),
    ("6", "gas-mark-6", 400, 200, "Moderately hot"),
    ("7", "gas-mark-7", 425, 220, "Hot"),
    ("8", "gas-mark-8", 450, 230, "Hot"),
    ("9", "gas-mark-9", 475, 240, "Very hot"),
]

oven = []
for mark, id, f, c, words in OVEN:
    exact = c_of(f)
    near(exact, c, 7)
    fan = c - 20
    detail = [f"{f} °F is {exact:.0f} °C, which recipes round to {c} °C."]
    if mark == "3":
        detail.append("Some British recipes give gas mark 3 as 170 °C (fan 150 °C).")
    if mark == "9":
        detail.append("Some recipes give gas mark 9 as 250 °C.")
    oven.append(entry(id, f"Gas mark {mark}",
                      [f"{c} °C, or {fan} °C fan", f"{f} °F", words],
                      detail,
                      alt=[f"{c} °C", f"{f} °F", f"{fan} °C fan", f"{words} oven"]))
oven += [
    entry("fan-oven", "Fan oven", ["Set it about 20 °C lower"],
          ["A fan moves the hot air around, so food cooks faster and more evenly. Many recipes give both temperatures. If a recipe gives only one, check whether it's written for a fan oven.",
           "American recipes usually assume an oven without a fan. For a fan (convection) oven, take off about 25 °F.",
           "Every oven runs a little hot or cool. An oven thermometer tells you how yours compares."],
          alt=["Fan-assisted", "Convection oven"]),
    entry("fahrenheit-to-celsius", "°F to °C", ["Take away 32, then multiply by 5 and divide by 9"],
          ["Example: 350 °F − 32 = 318, × 5 ÷ 9 = 177 °C, which recipes round to 180 °C."],
          alt=["Fahrenheit to Celsius"]),
    entry("celsius-to-fahrenheit", "°C to °F", ["Multiply by 9, divide by 5, then add 32"],
          ["Example: 200 °C × 9 ÷ 5 = 360, + 32 = 392 °F, which recipes round to 400 °F."],
          alt=["Celsius to Fahrenheit"]),
    entry("oven-words", "Slow, moderate and hot ovens", ["Very cool: gas ¼–½", "Cool: gas 1–2", "Moderate: gas 3–4", "Moderately hot: gas 5–6", "Hot: gas 7–8, very hot: gas 9"],
          ["Older recipes describe the heat instead of giving a number. A slow oven is a cool one.",
           "The words aren't exact, and books draw the lines in slightly different places."],
          alt=["Slow oven", "Moderate oven", "Hot oven", "Quick oven"]),
]
near(c_of(350), 177, 0.5)
near(200 * 9 / 5 + 32, 392, 0)

# ---------------------------------------------------------------- UK and US names
# (id, UK name, US name as shown, detail, alt: the US names to search by)
NAMES = [
    ("caster-sugar-name", "Caster sugar", "Superfine sugar", "Fine white sugar that dissolves quickly. Blitz granulated sugar in a blender for a few seconds to make it.", ["Superfine sugar"]),
    ("icing-sugar-name", "Icing sugar", "Powdered sugar, or confectioners' sugar", "American powdered sugar usually has a little cornstarch in it, to stop it caking.", ["Powdered sugar", "Confectioners' sugar"]),
    ("plain-flour-name", "Plain flour", "All-purpose flour", "American all-purpose flour is often a little stronger than British plain flour, but they swap well in most recipes.", ["All-purpose flour"]),
    ("self-raising-flour-name", "Self-raising flour", "Self-rising flour",
     "Plain flour with baking powder mixed in. American self-rising flour has salt in it as well. To make it, mix 1½ to 2 teaspoons of baking powder into 150 g of plain flour.", ["Self-rising flour"]),
    ("strong-flour-name", "Strong flour", "Bread flour", "Flour with more protein, for bread.", ["Bread flour"]),
    ("wholemeal-flour-name", "Wholemeal flour", "Whole wheat flour", None, ["Whole wheat flour"]),
    ("cornflour-name", "Cornflour", "Cornstarch", "American corn flour is something else: finely ground cornmeal.", ["Cornstarch"]),
    ("bicarbonate-of-soda-name", "Bicarbonate of soda", "Baking soda", "Not the same as baking powder, which is much weaker. Don't swap one for the other.", ["Baking soda", "Bicarb"]),
    ("double-cream-name", "Double cream", "Heavy cream",
     "Double cream has at least 48% fat, and heavy cream at least 36%. Heavy cream whips well but is thinner, and is closer to British whipping cream (at least 35%).", ["Heavy cream", "Heavy whipping cream", "Whipping cream"]),
    ("single-cream-name", "Single cream", "Light cream", "Single cream has at least 18% fat. American light cream has 18–30%, and half-and-half 10.5–18%.", ["Light cream", "Half-and-half"]),
    ("golden-syrup-name", "Golden syrup", "No real equivalent: use light corn syrup",
     "Corn syrup works the same way in a recipe but lacks golden syrup's buttery taste. Some shops in the US sell golden syrup.", ["Light corn syrup", "Corn syrup"]),
    ("black-treacle-name", "Black treacle", "Molasses", "Close, though not identical. They swap well in most recipes.", ["Molasses"]),
    ("dark-chocolate-name", "Dark chocolate", "Semisweet or bittersweet chocolate", "Check the cocoa percentage on the packet: recipes often ask for around 70%.", ["Semisweet chocolate", "Bittersweet chocolate"]),
    ("courgette-name", "Courgette", "Zucchini", None, ["Zucchini"]),
    ("aubergine-name", "Aubergine", "Eggplant", None, ["Eggplant"]),
    ("coriander-name", "Coriander (the leaves)", "Cilantro", "In the US, coriander means the seeds.", ["Cilantro"]),
    ("rocket-name", "Rocket", "Arugula", None, ["Arugula"]),
    ("spring-onion-name", "Spring onion", "Scallion, or green onion", None, ["Scallion", "Green onion"]),
    ("beetroot-name", "Beetroot", "Beet", None, ["Beet"]),
    ("mangetout-name", "Mangetout", "Snow peas", None, ["Snow peas"]),
    ("pepper-name", "Pepper (the vegetable)", "Bell pepper", None, ["Bell pepper", "Capsicum"]),
    ("mince-name", "Mince", "Ground beef, or ground meat", None, ["Ground beef", "Minced beef"]),
    ("prawns-name", "Prawns", "Shrimp", None, ["Shrimp"]),
    ("biscuits-name", "Digestive biscuits", "Graham crackers are the nearest swap", "For a cheesecake base, either works.", ["Graham crackers"]),
    ("baking-paper-name", "Baking paper", "Parchment paper", "Greaseproof paper is similar, but things can stick to it.", ["Parchment paper", "Greaseproof paper"]),
    ("cling-film-name", "Cling film", "Plastic wrap", None, ["Plastic wrap"]),
    ("grill-name", "Grill", "Broiler", "Heat from above. In the US, a grill usually means a barbecue.", ["Broiler"]),
    ("hob-name", "Hob", "Stovetop, or burner", None, ["Stovetop", "Burner"]),
    ("tin-name", "Cake tin or baking tray", "Cake pan or baking sheet", None, ["Cake pan", "Baking sheet"]),
]
names = [entry(id, uk, [f"US: {us}"], [d] if d else None, alt=alt) for id, uk, us, d, alt in NAMES]

# ---------------------------------------------------------------- butter and eggs

near(US_CUP / 2, 118, 0.5)

butter_eggs = [
    entry("stick-of-butter", "Stick of butter (US)", ["113 g", "½ cup, 8 tablespoons or 4 oz"],
          ["American butter comes in 1 lb packs of 4 sticks. The wrapper is marked in tablespoons, so you can cut off what you need.",
           "A 250 g British block is about 2¼ sticks."],
          alt=["Butter stick"]),
    entry("salted-unsalted-butter", "Salted or unsalted butter?", ["Use unsalted for baking, unless the recipe says otherwise"],
          ["Unsalted lets you control the salt. Salted butter has about 1.5–2% salt, which varies by brand.",
           "To use salted butter in place of unsalted, leave out about ¼ teaspoon of salt for every 100 g of butter."],
          alt=["Unsalted butter", "Salted butter"]),
    entry("uk-egg-sizes", "Egg sizes (UK and EU)", ["Small: under 53 g", "Medium: 53–63 g", "Large: 63–73 g", "Very large: 73 g or more"],
          ["Each egg is weighed in its shell."],
          alt=["Medium egg", "Large egg UK"]),
    entry("us-egg-sizes", "Egg sizes (US)", ["Medium: about 50 g", "Large: about 57 g", "Extra large: about 64 g", "Jumbo: about 71 g"],
          ["American eggs are graded by the weight of a dozen: at least 21 oz for medium, 24 oz for large, 27 oz for extra large and 30 oz for jumbo. The grams here are a twelfth of that, for one egg in its shell.",
           "American recipes usually mean large eggs."],
          alt=["Large egg US"]),
    entry("large-egg", "Is a UK large egg a US large egg?", ["No: a US large is about a UK medium"],
          ["A US large egg averages about 57 g, in the middle of the UK medium range. A US extra large is about a UK large.",
           "For an American recipe, use British medium eggs. For a British recipe that asks for large eggs, use American extra large."],
          alt=["Egg size"]),
    entry("egg-without-shell", "Egg without its shell", ["About 50 g for a US large or UK medium"],
          ["To halve a recipe with an odd number of eggs, beat the eggs together and weigh out half.",
           "About 33 g of it is white and 17 g yolk."],
          alt=["Half an egg"]),
]
for grade, oz in (("medium", 21), ("large", 24), ("extra large", 27), ("jumbo", 30)):
    shown = {"medium": 50, "large": 57, "extra large": 64, "jumbo": 71}[grade]
    near(oz * OZ / 12, shown, 0.6)

# ---------------------------------------------------------------- tins
# Round tin diameters, cm and inches, and the common square tin closest in area.
SQUARE_TINS = {15: 6, 18: 7, 20: 8, 23: 9, 25: 10, 28: 11, 30: 12}  # cm: in
ROUND_TINS = {18: 7, 20: 8, 23: 9, 25: 10, 28: 11, 30: 12}


def round_area(d):
    return math.pi * d * d / 4


def a(n):
    """"a" or "an" before a number said aloud."""
    return "an" if str(n).startswith("8") or n in (11, 18) else "a"


tins = [
    entry("round-to-square", "Round tin to square tin", ["Use a square tin about 2–3 cm (1 in) smaller"],
          [f"A square holds more than a round tin of the same width: about {4 / math.pi - 1:.0%} more. So a square tin a size smaller holds about the same.",
           "Keep the depth of the mixture about the same and the baking time stays close. Check it a little early."],
          alt=["Square tin to round tin"]),
]
for cm, inch in ROUND_TINS.items():
    area = round_area(cm)
    best = min(SQUARE_TINS, key=lambda s: abs(s * s - area))
    diff = best * best / area - 1
    tins.append(entry(f"round-{cm}cm", f"{cm} cm ({inch} in) round tin",
                      [f"About the same as {a(best)} {best} cm ({SQUARE_TINS[best]} in) square tin"],
                      [f"Its area is {area:.0f} cm². {a(best).capitalize()} {best} cm square is {best * best} cm², {abs(diff):.0%} {'more' if diff >= 0 else 'less'}. The exact match would be a square {math.sqrt(area):.1f} cm across."],
                      alt=[f"{inch} inch round tin"]))
tins += [
    entry("us-pan-sizes", "American tin sizes in cm", ["8 in: 20 cm", "9 in: 23 cm", "9 × 13 in: 23 × 33 cm", "9 × 5 in loaf: 23 × 13 cm"],
          ["American recipes give the tin size in inches, across the top. 1 inch is 2.54 cm.",
           "A 9 × 13 in pan is the usual American traybake and lasagne size."],
          alt=["Pan sizes", "9x13 pan"]),
    entry("scale-to-tin", "Scaling a recipe to a different tin", [{"steps": [
        "Work out the area of each tin: a round tin is diameter × diameter × 0.785, and a square or oblong is length × width.",
        "Divide the new tin's area by the old one's.",
        "Multiply every ingredient by that number.",
    ]}],
          [f"From a 20 cm round tin to a 23 cm one: × {round_area(23) / round_area(20):.2f}. To a 25 cm one: × {round_area(25) / round_area(20):.2f}. To an 18 cm one: × {round_area(18) / round_area(20):.2f}.",
           "This keeps the cake the same depth, so the baking time changes little. Start checking a few minutes early in a smaller tin, and allow longer in a bigger one."],
          alt=["Bigger tin", "Smaller tin"]),
    entry("halve-or-double", "Halving or doubling a recipe", ["Multiply every ingredient by the same number, and weigh them"],
          ["Weights scale exactly, where cups and spoons don't divide neatly.",
           "For half an egg, beat it and weigh out half: about 25 g.",
           "The baking time doesn't halve or double. A deeper cake takes longer and may need a slightly cooler oven so the outside doesn't burn before the middle cooks. Test it with a skewer.",
           "Be careful scaling salt, spices and raising agents up a lot: start with a little less and taste."],
          alt=["Scaling a recipe", "Double a recipe", "Half a recipe"]),
]

# ---------------------------------------------------------------- the sheet

SECTIONS = [
    ("spoons-and-cups", "Spoons and cups", spoons),
    ("liquids", "Liquids", liquids),
    ("weight", "Weight", weights),
    ("cups-to-grams", "Cups to grams", cups_to_grams),
    ("oven-temperatures", "Oven temperatures", oven),
    ("uk-and-us-names", "UK and US names", names),
    ("butter-and-eggs", "Butter and eggs", butter_eggs),
    ("tins-and-scaling", "Cake tins and scaling", tins),
]

sheet = {
    "schemaVersion": 1,
    "title": "Cooking Conversions",
    "description": "Spoons, cups, pints and ounces in UK, US and metric measures, cups to grams for common ingredients, oven temperatures with gas marks, UK and US ingredient names, egg sizes, and swapping cake tins.",
    "tags": ["baking", "recipes", "kitchen", "food", "measuring", "american recipes"],
    "sections": [{"id": i, "title": title, "entries": entries} for i, title, entries in SECTIONS],
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "tablespoon", "us-cup", "cup-in-a-british-recipe", "pint", "weigh-liquids", "ounce", "four-ounces",
    "plain-flour", "caster-sugar", "butter-cup", "honey", "gas-mark-4", "gas-mark-7", "fan-oven",
    "cornflour-name", "double-cream-name", "courgette-name", "stick-of-butter", "uk-egg-sizes",
    "round-to-square",
]

about = {
    "group": "Food and drink",
    "licence": "CC-BY-4.0",
    "credits": [],
    "preview": PREVIEW,
}

ids = [e["id"] for s in sheet["sections"] for e in s["entries"]]
assert len(ids) == len(set(ids)), "duplicate entry ids"

os.makedirs(SHEET_DIR, exist_ok=True)
with open(os.path.join(SHEET_DIR, "sheet.json"), "w", encoding="utf-8") as f:
    json.dump(sheet, f, ensure_ascii=False, indent=2)
    f.write("\n")
with open(os.path.join(SHEET_DIR, "about.json"), "w", encoding="utf-8") as f:
    json.dump(about, f, ensure_ascii=False, indent=2)
    f.write("\n")

print(f"{len(ids)} entries in {len(SECTIONS)} sections:")
for i, title, entries in SECTIONS:
    print(f"  {title}: {len(entries)}")
