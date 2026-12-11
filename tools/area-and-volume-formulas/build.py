"""Writes sheets/area-and-volume-formulas: sheet.json and about.json.

    python3 tools/area-and-volume-formulas/build.py

The text is here, and the drawings come from drawings.py. Every worked example
is checked by verify.py.
"""

import json
from pathlib import Path

from drawings import draw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "sheets" / "area-and-volume-formulas"

# Every drawing is shown at the same width, so its labels are the same size throughout.
# In em, so they grow with the reader's text size.
IMAGE_SIZE = "15em"
IMAGE_POSITION = "centre"
STYLE = "mid-tone"

IMAGES = []


def image(name, description):
    IMAGES.append({"id": name, "svg": draw(name, STYLE), "description": description,
                   "size": IMAGE_SIZE, "position": IMAGE_POSITION})
    return {"image": name}


def entry(id, label, alt, answer, detail, picture=None):
    e = {"id": id, "label": label}
    if alt:
        e["alt"] = alt
    e["answer"] = ([image(*picture)] if picture else []) + [{"text": t} for t in answer]
    if detail:
        e["detail"] = [{"text": t} for t in detail]
    return e


FLAT = [
    entry("square", "Square", [],
          ["Area = s²", "Perimeter = 4 × s"],
          ["s is the length of a side. All four sides are the same length, and every corner is a right angle.",
           "Example: a paving slab 60 cm square has an area of 60 × 60 = 3,600 cm², or 0.36 m², and a perimeter of 4 × 60 = 240 cm.",
           "The diagonal, corner to corner, is s × √2, about 1.414 × s."],
          ("square", "A square with its side labelled s")),

    entry("rectangle", "Rectangle", ["Oblong"],
          ["Area = l × w", "Perimeter = 2 × (l + w)"],
          ["l is the length and w the width. Some books call them b (base) and h (height): it's the same formula.",
           "Example: a wall 4.2 m wide and 2.4 m high has an area of 4.2 × 2.4 = 10.08 m². For paint, take off the windows and doors, multiply by the number of coats, and check the tin for how many m² a litre covers.",
           "Example: a lawn 8 m by 5 m needs 8 × 5 = 40 m² of turf. Buy a little extra for trimming the edges.",
           "The diagonal is √(l² + w²), by Pythagoras."],
          ("rectangle", "A rectangle with its length labelled l and its width w")),

    entry("triangle", "Triangle", ["Area of a triangle"],
          ["Area = ½ × b × h", "Perimeter = a + b + c"],
          ["b is the base and h the perpendicular height: the distance from the base to the opposite corner, measured at right angles to the base. It isn't the length of a sloping side.",
           "Any side can be the base, as long as h is measured at right angles to that side.",
           "If the triangle leans over, its height falls outside it. Extend the base in a straight line to meet it.",
           "A triangle is half of a rectangle b by h, which is why there's a ½.",
           "Example: base 6 cm, height 4 cm. Area = ½ × 6 × 4 = 12 cm².",
           "The angles inside any triangle add up to 180°."],
          ("triangle", "A triangle with base b, sides a and c, and a dashed perpendicular height h")),

    entry("triangle-three-sides", "Triangle from its three sides (Heron's formula)", ["Heron's formula", "Hero's formula"],
          ["s = (a + b + c) ÷ 2", "Area = √(s × (s − a) × (s − b) × (s − c))"],
          ["a, b and c are the lengths of the three sides, and s is half the perimeter.",
           "Use it when you can measure the sides but not the height, such as a triangular flower bed measured with a tape.",
           "Example: sides of 5 m, 6 m and 7 m. s = 18 ÷ 2 = 9, so area = √(9 × 4 × 3 × 2) = √216 ≈ 14.7 m².",
           "It isn't on the GCSE syllabus, but it gives the same answer as ½ × b × h."],
          ("heron", "A triangle with its three sides labelled a, b and c")),

    entry("triangle-two-sides-angle", "Triangle from two sides and the angle between them", ["½ab sin C", "Area using sine"],
          ["Area = ½ × a × b × sin C"],
          ["a and b are two sides, and C is the angle where they meet. It has to be the angle between them, not one of the others.",
           "Example: sides of 8 cm and 5 cm with 30° between them. Area = ½ × 8 × 5 × sin 30° = ½ × 8 × 5 × 0.5 = 10 cm².",
           "Make sure the calculator is set to degrees.",
           "This is on the GCSE higher tier."],
          ("sine-area", "A triangle with sides a and b meeting at the angle C, and the third side opposite")),

    entry("parallelogram", "Parallelogram", [],
          ["Area = b × h", "Perimeter = 2 × (a + b)"],
          ["b is the base and h the perpendicular height between the base and the side opposite. The sloping side, a, isn't the height.",
           "Cut the triangle off one end and move it to the other, and the parallelogram becomes a rectangle b by h. That's why the area is b × h.",
           "Example: base 9 cm, height 4 cm. Area = 9 × 4 = 36 cm²."],
          ("parallelogram", "A parallelogram with base b, sloping side a and a dashed perpendicular height h")),

    entry("trapezium", "Trapezium", ["Trapezoid"],
          ["Area = ½ × (a + b) × h"],
          ["a and b are the two parallel sides, and h is the perpendicular distance between them.",
           "In words: the average of the parallel sides, times the height.",
           "Example: parallel sides of 3 m and 5 m, 2 m apart. Area = ½ × (3 + 5) × 2 = 8 m².",
           "The perimeter is the four sides added together.",
           "In American English this shape is a trapezoid."],
          ("trapezium", "A trapezium with parallel sides a and b, and a dashed perpendicular height h")),

    entry("rhombus", "Rhombus", ["Diamond"],
          ["Area = ½ × d₁ × d₂", "Area = b × h, as for a parallelogram", "Perimeter = 4 × s"],
          ["d₁ and d₂ are the diagonals, corner to opposite corner. In a rhombus they cross at right angles, halfway along each.",
           "s is a side. All four sides are the same length.",
           "Example: diagonals of 6 cm and 8 cm. Area = ½ × 6 × 8 = 24 cm². Each side is 5 cm, by Pythagoras on the half-diagonals 3 and 4, so the perimeter is 20 cm.",
           "A rhombus is a parallelogram, so b × h works too: any side as the base, and the perpendicular height to the side opposite."],
          ("rhombus", "A rhombus with side s and its two diagonals d₁ and d₂ crossing at right angles")),

    entry("kite", "Kite", [],
          ["Area = ½ × d₁ × d₂", "Perimeter = 2 × (a + b)"],
          ["d₁ and d₂ are the diagonals, which cross at right angles.",
           "a and b are the two different side lengths. A kite has two pairs of equal sides next to each other.",
           "Example: diagonals of 50 cm and 80 cm. Area = ½ × 50 × 80 = 2,000 cm², or 0.2 m²."],
          ("kite", "A kite with short sides a, long sides b, and its diagonals d₁ and d₂ crossing at right angles")),

    entry("circle", "Circle", ["Circumference", "Area of a circle"],
          ["Area = π × r²", "Circumference = 2 × π × r = π × d"],
          ["r is the radius, from the centre to the edge. d is the diameter, all the way across through the centre: d = 2 × r.",
           "π (pi) is about 3.14159. Use the calculator's π button. 3.14 is fine for a rough answer.",
           "Square the radius before multiplying by π. With the diameter, area = π × d² ÷ 4.",
           "Example: a round pond 3 m across has r = 1.5 m. Area = π × 1.5² ≈ 7.07 m². The edging round it is π × 3 ≈ 9.42 m.",
           "From the circumference back to the radius: r = C ÷ (2 × π)."],
          ("circle", "A circle with radius r and diameter d")),

    entry("semicircle", "Semicircle", ["Half circle"],
          ["Area = ½ × π × r²", "Perimeter = π × r + 2 × r"],
          ["r is the radius. The perimeter is half the circumference, π × r, plus the straight edge, which is a diameter, 2 × r.",
           "Example: r = 2 m. Area = ½ × π × 2² ≈ 6.28 m². Perimeter = π × 2 + 4 ≈ 10.28 m.",
           "A quarter circle is ¼ × π × r², and its perimeter is ½ × π × r + 2 × r."],
          ("semicircle", "A semicircle with radius r drawn from the middle of its straight edge")),

    entry("sector", "Sector and arc length", ["Arc", "Pie slice", "Segment"],
          ["Area = θ ÷ 360 × π × r²", "Arc length = θ ÷ 360 × 2 × π × r", "Perimeter = arc length + 2 × r"],
          ["r is the radius and θ (theta) is the angle at the centre, in degrees. θ ÷ 360 is the fraction of the whole circle that the sector is.",
           "Example: r = 10 cm and θ = 72°, a fifth of a circle. Area = 72 ÷ 360 × π × 10² ≈ 62.8 cm². Arc length = 72 ÷ 360 × 2 × π × 10 ≈ 12.6 cm. Perimeter ≈ 12.6 + 20 = 32.6 cm.",
           "A segment, the part cut off by a straight line across the circle, is the sector minus the triangle: θ ÷ 360 × π × r² − ½ × r² × sin θ.",
           "With θ in radians: area = ½ × r² × θ and arc length = r × θ."],
          ("sector", "A sector of a circle with its two radii r and the angle θ between them")),

    entry("ellipse", "Ellipse", ["Oval"],
          ["Area = π × a × b"],
          ["a and b are the semi-axes: half the longest width and half the shortest, both from the centre.",
           "A circle is an ellipse with a = b = r, which gives π × r².",
           "Example: an oval table top 1.8 m long and 1 m wide has a = 0.9 and b = 0.5. Area = π × 0.9 × 0.5 ≈ 1.41 m².",
           "There's no simple exact formula for the perimeter. Ramanujan's approximation is within 0.5% for any ellipse: π × (3 × (a + b) − √((3a + b) × (a + 3b))). For the table, about 4.49 m.",
           "It isn't on the GCSE syllabus."],
          ("ellipse", "An ellipse with semi-axes a, from the centre to the side, and b, from the centre to the top")),

    entry("annulus", "Ring (annulus)", ["Annulus", "Washer", "Path round a circle"],
          ["Area = π × (R² − r²)"],
          ["R is the outer radius and r the inner one. The ring is the big circle with the small one taken out.",
           "Example: a path 1 m wide round a round pond of radius 1.5 m. R = 2.5 and r = 1.5, so area = π × (6.25 − 2.25) = 4π ≈ 12.6 m².",
           "Square each radius first. π × (R − r)² is a common mistake, and gives the wrong answer."],
          ("annulus", "A ring with outer radius R and inner radius r")),

    entry("regular-polygon", "Regular polygon", ["Hexagon", "Pentagon", "Octagon", "Interior angles"],
          ["Area = ½ × n × s × a", "Area = n × s² ÷ (4 × tan(180° ÷ n))", "Interior angle = (n − 2) × 180° ÷ n", "Perimeter = n × s"],
          ["A regular polygon has n equal sides of length s, and equal angles. a is the apothem: from the centre to the middle of a side, at right angles to it.",
           "The first formula splits it into n triangles from the centre, each ½ × s × a.",
           "Example: a regular hexagon with 2 cm sides. Area = 6 × 2² ÷ (4 × tan 30°) ≈ 10.4 cm².",
           "Area for a side of s: equilateral triangle 0.433 × s², pentagon 1.720 × s², hexagon 2.598 × s², octagon 4.828 × s².",
           "The interior angles add up to (n − 2) × 180°. The exterior angles always add up to 360°, so each is 360° ÷ n.",
           "Names: pentagon 5 sides, hexagon 6, heptagon 7, octagon 8, nonagon 9, decagon 10, dodecagon 12."],
          ("polygon", "A regular hexagon with side s and the apothem a from the centre to the middle of a side")),
]

SOLIDS = [
    entry("cube", "Cube", [],
          ["Volume = s³", "Surface area = 6 × s²"],
          ["s is the length of an edge. A cube has 6 square faces, each s².",
           "Example: a storage box 40 cm each way holds 40³ = 64,000 cm³, which is 64 litres. Its surface area is 6 × 40² = 9,600 cm².",
           "The longest diagonal, corner to opposite corner through the middle, is s × √3."],
          ("cube", "A cube with its edges labelled s, hidden edges dashed")),

    entry("cuboid", "Cuboid", ["Rectangular box", "Rectangular prism"],
          ["Volume = l × w × h", "Surface area = 2 × (l × w + l × h + w × h)"],
          ["l is the length, w the width and h the height. The surface area is the six rectangular faces, in three matching pairs.",
           "Example: a raised bed 2 m long, 1 m wide and 0.3 m deep holds 2 × 1 × 0.3 = 0.6 m³ of soil, which is 600 litres.",
           "The longest diagonal is √(l² + w² + h²)."],
          ("cuboid", "A cuboid with length l, width w and height h, hidden edges dashed")),

    entry("prism", "Prism", ["Triangular prism", "Cross-section"],
          ["Volume = A × l", "Surface area = 2 × A + perimeter of the end × l"],
          ["A prism is the same shape all the way along. A is the area of its end, the cross-section, and l is its length.",
           "Cuboids and cylinders are prisms too, so the same formula works for them.",
           "Work out A with the formula for the end's shape first. A triangular end is ½ × b × h.",
           "Example: a tent-shaped prism with a triangular end 3 m wide and 2 m high, 4 m long. A = ½ × 3 × 2 = 3 m², so volume = 3 × 4 = 12 m³."],
          ("prism", "A triangular prism with its end shaded and labelled A, and its length l")),

    entry("cylinder", "Cylinder", ["Volume of a cylinder"],
          ["Volume = π × r² × h", "Curved surface = 2 × π × r × h", "Total surface area = 2 × π × r² + 2 × π × r × h"],
          ["r is the radius of the circular end and h is the height, or length.",
           "It's a prism with a circular end, so its volume is the circle's area, π × r², times h.",
           "The curved surface unrolls into a rectangle h tall and as long as the circumference, 2 × π × r. Add the two circular ends for the total.",
           "Example: a post hole 30 cm across and 60 cm deep. r = 0.15 m, so volume = π × 0.15² × 0.6 ≈ 0.042 m³, about 42 litres of concrete, less the post.",
           "Example: a round pond 3 m across and 0.5 m deep holds π × 1.5² × 0.5 ≈ 3.53 m³, about 3,530 litres of water."],
          ("cylinder", "A cylinder with radius r across its top and height h")),

    entry("cone", "Cone", ["Volume of a cone"],
          ["Volume = ⅓ × π × r² × h", "Curved surface = π × r × l", "Total surface area = π × r × l + π × r²", "l = √(r² + h²)"],
          ["r is the radius of the base, h the perpendicular height from the base to the tip, and l the slant height, from the tip down the side to the edge of the base.",
           "A cone holds a third as much as a cylinder with the same base and height.",
           "Find l from r and h by Pythagoras, or h from l and r.",
           "Example: r = 3 cm and h = 4 cm, so l = 5 cm. Volume = ⅓ × π × 3² × 4 = 12π ≈ 37.7 cm³. Curved surface = π × 3 × 5 = 15π ≈ 47.1 cm². Total = 24π ≈ 75.4 cm²."],
          ("cone", "A cone with base radius r, a dashed perpendicular height h and slant height l")),

    entry("sphere", "Sphere", ["Ball", "Volume of a sphere"],
          ["Volume = ⁴⁄₃ × π × r³", "Surface area = 4 × π × r²"],
          ["r is the radius, from the centre to the surface.",
           "Cube the radius for the volume, square it for the surface area.",
           "Example: a football of radius 11 cm. Volume = ⁴⁄₃ × π × 11³ ≈ 5,575 cm³, about 5.6 litres. Surface area = 4 × π × 11² ≈ 1,521 cm²."],
          ("sphere", "A sphere with radius r from its centre")),

    entry("hemisphere", "Hemisphere", ["Half sphere", "Dome", "Bowl"],
          ["Volume = ⅔ × π × r³", "Curved surface = 2 × π × r²", "Total surface area = 3 × π × r²"],
          ["r is the radius. A hemisphere is half a sphere, so it has half the volume.",
           "The total surface area adds the flat circle, π × r², to the curved half, 2 × π × r². For an open bowl, use the curved surface only.",
           "Example: a bowl of radius 10 cm holds ⅔ × π × 10³ ≈ 2,094 cm³, about 2.1 litres."],
          ("hemisphere", "A hemisphere on its flat face, with radius r")),

    entry("pyramid", "Square-based pyramid", ["Pyramid", "Volume of a pyramid"],
          ["Volume = ⅓ × b² × h", "Any pyramid: volume = ⅓ × base area × h", "Surface area = b² + 2 × b × l", "l = √(h² + (b ÷ 2)²)"],
          ["b is the side of the square base, h the perpendicular height from the base to the tip, and l the slant height of each triangular face, from the middle of a base edge up to the tip.",
           "A pyramid holds a third as much as a prism with the same base and height. That's true whatever shape the base is, including a triangle.",
           "The surface area is the square base and four triangles, each ½ × b × l.",
           "Example: b = 6 m and h = 4 m. Volume = ⅓ × 6² × 4 = 48 m³. l = √(4² + 3²) = 5 m, so surface area = 36 + 2 × 6 × 5 = 96 m²."],
          ("pyramid", "A square-based pyramid with base side b, a dashed perpendicular height h and slant height l")),

    entry("frustum", "Frustum", ["Truncated cone", "Cone with the top cut off", "Bucket"],
          ["Volume = ⅓ × π × h × (R² + R × r + r²)", "Curved surface = π × (R + r) × l", "l = √(h² + (R − r)²)"],
          ["A frustum is a cone with its top cut off, parallel to the base. R and r are the radii of the two ends, h is the perpendicular height between them, and l is the slant height.",
           "The GCSE way: work out the volume of the whole cone and take away the small cone cut off the top. It gives the same answer.",
           "Example: a bucket 20 cm deep, with radii of 15 cm and 10 cm at its ends. Volume = ⅓ × π × 20 × (15² + 15 × 10 + 10²) ≈ 9,948 cm³, about 9.9 litres.",
           "For a pyramid with its top cut off, with ends of area A₁ and A₂: volume = ⅓ × h × (A₁ + A₂ + √(A₁ × A₂))."],
          ("frustum", "A frustum of a cone with end radii R and r, a dashed perpendicular height h and slant height l")),
]

EXTRAS = [
    entry("pythagoras", "Pythagoras' theorem", ["Pythagoras", "Hypotenuse", "Finding a missing side"],
          ["a² + b² = c²", "c = √(a² + b²)", "a = √(c² − b²)"],
          ["Only for a right-angled triangle. c is the hypotenuse, the longest side, opposite the right angle. a and b are the two shorter sides.",
           "Finding the long side: square the other two, add, then take the square root. Finding a short side: subtract instead of adding.",
           "Example: a = 3 and b = 4, so c = √(9 + 16) = √25 = 5.",
           "Use it to find a height that can't be measured, such as the height of a cone from its slant and radius, or of a triangle from its sides.",
           "Builders check a corner is square with it: mark 3 units along one side and 4 along the other, and the gap between the marks is 5 if the corner is a right angle."],
          ("pythagoras", "A right-angled triangle with short sides a and b and hypotenuse c")),

    entry("area-units", "Converting area units", ["Square metres", "Hectares", "m² to cm²"],
          ["1 cm² = 100 mm²", "1 m² = 10,000 cm²", "1 km² = 1,000,000 m²", "1 hectare = 10,000 m²"],
          ["Square the length conversion. 1 m = 100 cm, so 1 m² = 100 × 100 = 10,000 cm², not 100 cm².",
           "Example: 3,600 cm² ÷ 10,000 = 0.36 m².",
           "A hectare is a square 100 m by 100 m. 1 km² = 100 hectares.",
           "Imperial: 1 square foot ≈ 0.0929 m², so 1 m² ≈ 10.76 square feet. 1 acre ≈ 4,047 m², or 0.405 hectares."],
          None),

    entry("volume-units", "Converting volume and capacity units", ["Litres", "Cubic metres", "m³ to litres"],
          ["1 cm³ = 1,000 mm³", "1 m³ = 1,000,000 cm³", "1 litre = 1,000 cm³", "1 m³ = 1,000 litres", "1 ml = 1 cm³"],
          ["Cube the length conversion. 1 m = 100 cm, so 1 m³ = 100 × 100 × 100 = 1,000,000 cm³.",
           "A litre is the volume of a cube 10 cm each way.",
           "Example: 0.6 m³ × 1,000 = 600 litres. 64,000 cm³ ÷ 1,000 = 64 litres.",
           "A litre of water weighs about 1 kg, so 1 m³ of water weighs about a tonne.",
           "Imperial: 1 UK gallon ≈ 4.546 litres, and 1 UK pint ≈ 0.568 litres. A US gallon is smaller, about 3.785 litres."],
          None),

    entry("angles", "Degrees in a full turn", ["Angles", "Radians", "360 degrees"],
          ["A full turn is 360°", "A half turn is 180°, a right angle 90°"],
          ["A sector's angle out of 360° is the fraction of the circle it is: 90° is a quarter, 120° a third.",
           "The angles in a triangle add up to 180°, and in a quadrilateral to 360°.",
           "Angles on a straight line add up to 180°, and angles round a point to 360°.",
           "In radians, a full turn is 2π, so 180° = π radians and 1 radian ≈ 57.3°. Calculators need to be in the right mode."],
          None),

    entry("pi", "π (pi)", ["Pi", "3.14"],
          ["π ≈ 3.14159 26536"],
          ["π is the circumference of any circle divided by its diameter. Its digits go on for ever without repeating.",
           "Use the calculator's π button. 3.14 or 22⁄7 are fine for a rough answer.",
           "\"Give the answer in terms of π\" means leave π in it: a circle of radius 3 cm has an area of 9π cm², not 28.3 cm²."],
          None),

    entry("similar-shapes", "Scaling up: similar shapes", ["Scale factor", "Enlargement", "Similar solids"],
          ["Lengths × k", "Areas × k²", "Volumes × k³"],
          ["Two shapes are similar if one is an enlargement of the other, with every length multiplied by the same scale factor, k.",
           "Example: double every length (k = 2) and the area is 4 times as big, and the volume 8 times.",
           "Example: a model at 1:10 has a tenth of the length, a hundredth of the area, and a thousandth of the volume.",
           "Going the other way: if the areas are 9 times as big, k = √9 = 3. If the volumes are 8 times as big, k = ∛8 = 2."],
          None),

    entry("compound-shapes", "Compound shapes", ["Composite shapes", "L-shaped room", "Irregular shapes"],
          ["Split it into simple shapes and add their areas", "Or take a missing piece away from a bigger shape"],
          ["Example: an L-shaped room is a rectangle 5 m by 4 m with one 3 m by 2 m beside it. Area = 5 × 4 + 3 × 2 = 26 m².",
           "Example: a rectangular lawn with a round pond in it: the rectangle's area minus the circle's.",
           "Solids work the same way: a house shape is a cuboid with a triangular prism on top, and a tablet is a cylinder with a hemisphere on each end.",
           "For the perimeter, go round the outside edge only. Lines inside the shape, where you split it, don't count."],
          None),

    entry("which-is-which", "Perimeter, area, surface area and volume", ["Units", "What's the difference"],
          ["Perimeter: the distance round the edge, in m or cm", "Area: the space a flat shape covers, in m² or cm²",
           "Surface area: the total area of a solid's outside, in m² or cm²", "Volume: the space inside a solid, in m³, cm³ or litres"],
          ["Paint, turf and carpet cover an area. Fencing and edging go round a perimeter. Concrete, soil and water fill a volume.",
           "Measure everything in the same unit before using a formula: mixing metres and centimetres gives a wrong answer.",
           "Capacity is volume measured in litres or millilitres, usually of a liquid."],
          None),
]

SHEET = {
    "schemaVersion": 1,
    "title": "Area and Volume Formulas",
    "description": "The area and perimeter of every flat shape, and the volume and surface area of every solid, that GCSE maths covers, each with a labelled drawing and a worked example, then Pythagoras, unit conversions and other handy extras.",
    "tags": ["maths", "geometry", "shapes", "gcse", "ks3", "homework", "diy"],
    "images": IMAGES,
    "sections": [
        {"id": "flat-shapes", "title": "Flat shapes: area and perimeter", "entries": FLAT},
        {"id": "solids", "title": "Solids: volume and surface area", "entries": SOLIDS},
        {"id": "extras", "title": "Helpful extras", "entries": EXTRAS},
    ],
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "triangle", "trapezium", "circle", "cuboid", "cylinder", "sphere", "pythagoras", "pi",
]

ABOUT = {"group": "Maths", "licence": "CC-BY-4.0", "credits": [], "preview": PREVIEW}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sheet.json").write_text(json.dumps(SHEET, ensure_ascii=False, indent=2) + "\n")
    (OUT / "about.json").write_text(json.dumps(ABOUT, ensure_ascii=False, indent=2) + "\n")
    n = sum(len(s["entries"]) for s in SHEET["sections"])
    print(f"Wrote {n} entries in {len(SHEET['sections'])} sections, with {len(IMAGES)} drawings.")


if __name__ == "__main__":
    main()
