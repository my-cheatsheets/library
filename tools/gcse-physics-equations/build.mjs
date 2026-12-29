// Builds sheets/gcse-physics-equations/sheet.json and about.json.
//   node tools/gcse-physics-equations/build.mjs
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { distanceTimeGraph, velocityTimeGraph, seriesCircuit, parallelCircuit } from "./drawings.mjs";

const out = fileURLToPath(new URL("../../sheets/gcse-physics-equations/", import.meta.url));

// Tags on each equation. Their meanings are explained in the first section.
const LEARN = "Learn";
const GIVEN = "Given";
const HIGHER = "Higher only";
const PHYSICS = "Physics only";

const text = (t) => ({ text: t });

/**
 * One equation. `quantities` is a list of [symbol, what it is, unit].
 * `rearranged` and `notes` are optional.
 */
function equation({ id, label, alt, symbols, words, tags, quantities, rearranged, example, notes = [] }) {
  const detail = [text(quantities.map(([s, what, unit]) => (unit ? `${s}: ${what}, in ${unit}` : `${s}: ${what}`)).join("\n"))];
  if (rearranged) detail.push(text(`Rearranged: ${rearranged}`));
  detail.push(text(`Example: ${example}`));
  for (const note of notes) detail.push(text(note));
  const entry = { id, label };
  if (alt) entry.alt = alt;
  entry.answer = [text(symbols), text(words), { tags }];
  entry.detail = detail;
  return entry;
}

/** One unit in the units section. */
const unit = (id, label, answer, notes, alt) => {
  const entry = { id, label };
  if (alt) entry.alt = alt;
  entry.answer = [text(answer)];
  entry.detail = notes.map(text);
  return entry;
};

const images = [
  { id: "distance-time-graph", svg: distanceTimeGraph(), description: "Distance–time graph: a sloping line, a flat part where it's stopped, then a steeper line", size: "300px", position: "centre" },
  { id: "velocity-time-graph", svg: velocityTimeGraph(), description: "Velocity–time graph: speeding up, steady, then slowing to a stop, with the area under it shaded", size: "300px", position: "centre" },
  { id: "series-circuit", svg: seriesCircuit(), description: "A cell and two resistors in series, in one loop", size: "250px", position: "centre" },
  { id: "parallel-circuit", svg: parallelCircuit(), description: "A cell and two resistors in parallel, each on its own branch", size: "250px", position: "centre" },
];

const sections = [];

sections.push({
  id: "using-this-sheet",
  title: "Using this sheet",
  entries: [
    {
      id: "learn-or-given",
      label: "Learn or given?",
      alt: ["Equations to recall", "Equation sheet"],
      answer: [text("Learn: on the exam boards' lists of equations to recall"), text("Given: on the equation sheet in the exam")],
      detail: [
        text("Each exam board's specification splits its equations into two lists: ones to recall and use, and ones to pick from a sheet and use. Each equation here is tagged Learn or Given to match."),
        text("For now, every equation is given. Since the June 2025 exams, AQA, Edexcel and OCR have printed all their physics equations on a sheet in the exam, the Learn ones too. In 2026, Ofqual decided this carries on from 2028 for as long as the current specifications last."),
        text("The Learn ones are still worth learning. You'll work faster, and you need to know which equation fits a question before the sheet can help."),
        text("This sheet covers the AQA, Edexcel and OCR Gateway (Physics A) GCSEs in England, for both GCSE Physics and Combined Science. OCR Twenty First Century (Physics B), WJEC and CCEA have their own lists."),
      ],
    },
    {
      id: "tag-higher-only",
      label: "Higher only",
      alt: ["HT", "Higher tier"],
      answer: [text("Only on Higher tier papers")],
      detail: [text("Foundation tier papers don't use these equations. A note says where boards disagree.")],
    },
    {
      id: "tag-physics-only",
      label: "Physics only",
      alt: ["Separate science", "Triple science"],
      answer: [text("Only in GCSE Physics, not Combined Science")],
      detail: [
        text("Students taking GCSE Physics (separate or triple science) need these. Combined Science (double award or trilogy) students don't."),
        text("Tags such as AQA only or Not OCR mean the equation is on some boards' lists but not all."),
      ],
    },
    {
      id: "letters-differ",
      label: "Letters that differ between boards",
      alt: ["Symbols", "Notation"],
      answer: [text("Extension: e (AQA) or x (Edexcel, OCR)"), text("Distance: s, or x and d (Edexcel)"), text("Latent heat: L, or l (OCR)")],
      detail: [
        text("The physics is the same whichever letters are used. This sheet uses AQA's letters, and notes the others where they differ."),
        text("Edexcel writes thermal energy as Q (ΔQ = mcΔθ and Q = mL), gravitational potential energy as ΔGPE = mgΔh, and work done as E = F × d."),
        text("Kinetic, gravitational and elastic energy are Eₖ, Eₚ and Eₑ in AQA, and just E in OCR."),
      ],
    },
    {
      id: "value-of-g",
      label: "Gravitational field strength, g",
      alt: ["Value of g", "9.8 or 10"],
      answer: [text("About 9.8 N/kg on Earth's surface"), text("Edexcel and OCR use 10 N/kg")],
      detail: [
        text("AQA gives the value of g in any question that needs it. Edexcel and OCR expect you to know it's 10 N/kg."),
        text("g is also the acceleration of anything falling freely, with no air resistance: 9.8 m/s², or 10 m/s²."),
        text("On the Moon, g is about 1.6 N/kg."),
      ],
    },
  ],
});

sections.push({
  id: "motion",
  title: "Motion",
  entries: [
    equation({
      id: "speed",
      label: "Speed, distance and time",
      alt: ["Distance travelled", "s = vt", "Average speed"],
      symbols: "s = v t",
      words: "distance travelled = speed × time",
      tags: [LEARN],
      quantities: [["s", "distance travelled", "metres (m)"], ["v", "speed", "metres per second (m/s)"], ["t", "time", "seconds (s)"]],
      rearranged: "v = s ÷ t, t = s ÷ v",
      example: "a cyclist who covers 300 m in 60 s is going at 5 m/s.",
      notes: [
        "For a journey whose speed changes, this gives the average speed.",
        "Edexcel also lists wave speed = distance ÷ time (v = x ÷ t), which is the same equation.",
      ],
    }),
    equation({
      id: "acceleration",
      label: "Acceleration",
      alt: ["a = Δv / t", "Change in velocity"],
      symbols: "a = Δv ÷ t, or a = (v − u) ÷ t",
      words: "acceleration = change in velocity ÷ time taken",
      tags: [LEARN],
      quantities: [
        ["a", "acceleration", "metres per second squared (m/s²)"],
        ["Δv", "change in velocity, final velocity v minus initial velocity u", "metres per second (m/s)"],
        ["t", "time taken", "seconds (s)"],
      ],
      rearranged: "Δv = a t, t = Δv ÷ a",
      example: "a car that speeds up from 10 m/s to 25 m/s in 5 s accelerates at 3 m/s².",
      notes: ["A negative answer means it's slowing down, or decelerating."],
    }),
    equation({
      id: "uniform-acceleration",
      label: "Uniform acceleration",
      alt: ["v² − u² = 2as", "Final velocity", "SUVAT"],
      symbols: "v² − u² = 2 a s",
      words: "final velocity² − initial velocity² = 2 × acceleration × distance",
      tags: [GIVEN],
      quantities: [
        ["v", "final velocity", "metres per second (m/s)"],
        ["u", "initial velocity", "metres per second (m/s)"],
        ["a", "acceleration", "metres per second squared (m/s²)"],
        ["s", "distance", "metres (m)"],
      ],
      rearranged: "v² = u² + 2 a s, a = (v² − u²) ÷ (2s), s = (v² − u²) ÷ (2a)",
      example: "a ball dropped from rest falls 5 m with a = 10 m/s². v² = 0 + 2 × 10 × 5 = 100, so v = 10 m/s.",
      notes: ["Only for steady (uniform) acceleration. Edexcel writes it v² − u² = 2 × a × x."],
    }),
    {
      id: "distance-time-graph",
      label: "Distance–time graphs",
      alt: ["Gradient of a distance-time graph", "d-t graph"],
      answer: [{ image: "distance-time-graph" }, text("Gradient = speed"), text("Flat line = stopped. Steeper = faster")],
      detail: [
        text("Gradient is the rise divided by the run: the change in distance up the side ÷ the change in time along the bottom, as the dashed triangle shows."),
        text("A curve means the speed is changing. Its speed at one moment is the gradient of a tangent drawn to the curve there. AQA keeps tangents to Higher tier."),
        text("Example: a line that rises 100 m in 20 s shows a speed of 5 m/s."),
      ],
    },
    {
      id: "velocity-time-graph",
      label: "Velocity–time graphs",
      alt: ["Area under a velocity-time graph", "v-t graph", "Speed-time graph"],
      answer: [{ image: "velocity-time-graph" }, text("Gradient = acceleration"), text("Area under the line = distance travelled")],
      detail: [
        text("A flat line means a steady speed, with no acceleration. A line sloping down means slowing down."),
        text("Split the area into rectangles and triangles, or count squares under a curve. Area of a triangle = ½ × base × height."),
        text("Example: speeding up steadily from rest to 12 m/s in 6 s is an acceleration of 2 m/s², and covers ½ × 6 × 12 = 36 m."),
        text("AQA keeps finding distance from the area to Higher tier. Edexcel asks for it where the acceleration is steady."),
      ],
    },
  ],
});

sections.push({
  id: "forces",
  title: "Forces",
  entries: [
    equation({
      id: "force-mass-acceleration",
      label: "Force, mass and acceleration",
      alt: ["F = ma", "Newton's second law", "Resultant force"],
      symbols: "F = m a",
      words: "resultant force = mass × acceleration",
      tags: [LEARN],
      quantities: [["F", "resultant force", "newtons (N)"], ["m", "mass", "kilograms (kg)"], ["a", "acceleration", "metres per second squared (m/s²)"]],
      rearranged: "a = F ÷ m, m = F ÷ a",
      example: "a 2 kg trolley accelerating at 3 m/s² needs a resultant force of 6 N.",
      notes: ["This is Newton's second law. Use the resultant force: all the forces on the object added up, taking direction into account."],
    }),
    equation({
      id: "weight",
      label: "Weight",
      alt: ["W = mg", "Gravitational force"],
      symbols: "W = m g",
      words: "weight = mass × gravitational field strength",
      tags: [LEARN],
      quantities: [["W", "weight", "newtons (N)"], ["m", "mass", "kilograms (kg)"], ["g", "gravitational field strength", "newtons per kilogram (N/kg)"]],
      rearranged: "m = W ÷ g, g = W ÷ m",
      example: "a 60 kg person weighs 60 × 9.8 = 588 N on Earth.",
      notes: ["Mass stays the same everywhere. Weight is a force, and changes with g. OCR calls it gravitational force."],
    }),
    equation({
      id: "momentum",
      label: "Momentum",
      alt: ["p = mv"],
      symbols: "p = m v",
      words: "momentum = mass × velocity",
      tags: [LEARN, HIGHER],
      quantities: [["p", "momentum", "kilogram metres per second (kg m/s)"], ["m", "mass", "kilograms (kg)"], ["v", "velocity", "metres per second (m/s)"]],
      rearranged: "m = p ÷ v, v = p ÷ m",
      example: "a 1,200 kg car at 15 m/s has 18,000 kg m/s of momentum.",
      notes: ["In a collision or explosion, the total momentum before equals the total momentum after, as long as no outside force acts."],
    }),
    equation({
      id: "force-change-in-momentum",
      label: "Force and change in momentum",
      alt: ["F = mΔv / Δt", "Rate of change of momentum"],
      symbols: "F = m Δv ÷ Δt",
      words: "force = change in momentum ÷ time taken",
      tags: [GIVEN, HIGHER, "Not OCR"],
      quantities: [
        ["F", "force", "newtons (N)"],
        ["m Δv", "change in momentum: mass (kg) × change in velocity (m/s)", "kilogram metres per second (kg m/s)"],
        ["Δt", "time taken", "seconds (s)"],
      ],
      example: "a 0.5 kg ball kicked from rest to 20 m/s in 0.1 s feels a force of 0.5 × 20 ÷ 0.1 = 100 N.",
      notes: [
        "Spreading the change over a longer time means a smaller force. That's how airbags, crumple zones and crash mats work.",
        "AQA has it in GCSE Physics only. Edexcel has it in Combined Science too, written F = (mv − mu) ÷ t.",
      ],
    }),
    equation({
      id: "work-done",
      label: "Work done",
      alt: ["W = Fs", "Energy transferred by a force"],
      symbols: "W = F s",
      words: "work done = force × distance moved along the line of the force",
      tags: [LEARN],
      quantities: [["W", "work done", "joules (J)"], ["F", "force", "newtons (N)"], ["s", "distance moved in the direction of the force", "metres (m)"]],
      rearranged: "F = W ÷ s, s = W ÷ F",
      example: "pushing a box 4 m with a force of 50 N does 200 J of work.",
      notes: ["Work done is energy transferred, so 1 J = 1 N m. Edexcel writes it E = F × d."],
    }),
    equation({
      id: "moment",
      label: "Moment of a force",
      alt: ["M = Fd", "Turning effect", "Principle of moments"],
      symbols: "M = F d",
      words: "moment = force × perpendicular distance from the pivot",
      tags: [LEARN, PHYSICS],
      quantities: [
        ["M", "moment", "newton metres (N m)"],
        ["F", "force", "newtons (N)"],
        ["d", "distance from the pivot, measured at right angles to the force's line", "metres (m)"],
      ],
      rearranged: "F = M ÷ d, d = M ÷ F",
      example: "a 20 N push 0.3 m from a door's hinge has a moment of 6 N m.",
      notes: ["When something is balanced, the clockwise moments add up to the same as the anticlockwise moments about any pivot."],
    }),
    equation({
      id: "pressure",
      label: "Pressure",
      alt: ["p = F / A"],
      symbols: "p = F ÷ A",
      words: "pressure = force at right angles to a surface ÷ area of the surface",
      tags: [LEARN, PHYSICS],
      quantities: [["p", "pressure", "pascals (Pa)"], ["F", "force at right angles (normal) to the surface", "newtons (N)"], ["A", "area", "square metres (m²)"]],
      rearranged: "F = p A, A = F ÷ p",
      example: "a 600 N force on 0.04 m² gives a pressure of 15,000 Pa.",
      notes: ["1 Pa = 1 N/m². Watch for areas in cm²: 1 m² = 10,000 cm²."],
    }),
    equation({
      id: "pressure-in-a-liquid",
      label: "Pressure in a liquid",
      alt: ["p = hρg", "Pressure due to a column of liquid"],
      symbols: "p = h ρ g",
      words: "pressure = depth of liquid × density of liquid × gravitational field strength",
      tags: [GIVEN, HIGHER, PHYSICS],
      quantities: [
        ["p", "pressure from the liquid above", "pascals (Pa)"],
        ["h", "height of the column of liquid, or depth", "metres (m)"],
        ["ρ", "density of the liquid", "kilograms per cubic metre (kg/m³)"],
        ["g", "gravitational field strength", "newtons per kilogram (N/kg)"],
      ],
      example: "10 m under water (1,000 kg/m³), the water adds 10 × 1,000 × 9.8 = 98,000 Pa.",
      notes: ["That's on top of the air's pressure at the surface, about 100,000 Pa. Pressure in a liquid pushes equally in all directions."],
    }),
    equation({
      id: "hookes-law",
      label: "Hooke's law",
      alt: ["F = ke", "Spring constant", "Force on a spring"],
      symbols: "F = k e",
      words: "force on a spring = spring constant × extension",
      tags: [LEARN],
      quantities: [["F", "force stretching or squashing the spring", "newtons (N)"], ["k", "spring constant", "newtons per metre (N/m)"], ["e", "extension, or compression", "metres (m)"]],
      rearranged: "k = F ÷ e, e = F ÷ k",
      example: "stretching a 40 N/m spring by 0.05 m takes a force of 2 N.",
      notes: ["Only works up to the limit of proportionality. Past it, the force–extension graph curves. Edexcel and OCR write it F = k x."],
    }),
  ],
});

sections.push({
  id: "energy",
  title: "Energy",
  entries: [
    equation({
      id: "kinetic-energy",
      label: "Kinetic energy",
      alt: ["Ek = ½mv²", "KE", "Movement energy"],
      symbols: "Eₖ = ½ m v²",
      words: "kinetic energy = 0.5 × mass × speed²",
      tags: [LEARN],
      quantities: [["Eₖ", "kinetic energy", "joules (J)"], ["m", "mass", "kilograms (kg)"], ["v", "speed", "metres per second (m/s)"]],
      rearranged: "m = 2Eₖ ÷ v², v = √(2Eₖ ÷ m)",
      example: "a 2 kg ball at 3 m/s has 0.5 × 2 × 3² = 9 J of kinetic energy.",
      notes: ["Square the speed before multiplying. Doubling the speed makes four times the kinetic energy."],
    }),
    equation({
      id: "gravitational-potential-energy",
      label: "Gravitational potential energy",
      alt: ["Ep = mgh", "GPE"],
      symbols: "Eₚ = m g h",
      words: "gravitational potential energy = mass × gravitational field strength × height",
      tags: [LEARN],
      quantities: [
        ["Eₚ", "gravitational potential energy gained or lost", "joules (J)"],
        ["m", "mass", "kilograms (kg)"],
        ["g", "gravitational field strength", "newtons per kilogram (N/kg)"],
        ["h", "change in height", "metres (m)"],
      ],
      rearranged: "m = Eₚ ÷ (g h), h = Eₚ ÷ (m g)",
      example: "lifting a 5 kg bag 2 m gives it 5 × 9.8 × 2 = 98 J.",
      notes: ["Falling with no air resistance, the energy lost equals the kinetic energy gained. Edexcel writes it ΔGPE = m × g × Δh."],
    }),
    equation({
      id: "elastic-potential-energy",
      label: "Elastic potential energy",
      alt: ["Ee = ½ke²", "Energy stored in a spring", "Energy in stretching"],
      symbols: "Eₑ = ½ k e²",
      words: "elastic potential energy = 0.5 × spring constant × extension²",
      tags: [GIVEN],
      quantities: [["Eₑ", "elastic potential energy", "joules (J)"], ["k", "spring constant", "newtons per metre (N/m)"], ["e", "extension", "metres (m)"]],
      example: "a 40 N/m spring stretched 0.05 m stores 0.5 × 40 × 0.05² = 0.05 J.",
      notes: ["Only up to the limit of proportionality. Edexcel and OCR write it E = ½ k x², energy transferred in stretching."],
    }),
    equation({
      id: "power-energy",
      label: "Power from energy",
      alt: ["P = E / t", "Rate of energy transfer"],
      symbols: "P = E ÷ t",
      words: "power = energy transferred ÷ time",
      tags: [LEARN],
      quantities: [["P", "power", "watts (W)"], ["E", "energy transferred", "joules (J)"], ["t", "time", "seconds (s)"]],
      rearranged: "E = P t, t = E ÷ P",
      example: "a kettle that transfers 180,000 J in 60 s has a power of 3,000 W, or 3 kW.",
      notes: ["1 W is 1 J every second. OCR lists it as energy transferred = power × time, E = P t."],
    }),
    equation({
      id: "power-work",
      label: "Power from work done",
      alt: ["P = W / t"],
      symbols: "P = W ÷ t",
      words: "power = work done ÷ time",
      tags: [LEARN],
      quantities: [["P", "power", "watts (W)"], ["W", "work done", "joules (J)"], ["t", "time", "seconds (s)"]],
      rearranged: "W = P t, t = W ÷ P",
      example: "a motor doing 400 J of work in 8 s has a power of 50 W.",
      notes: ["Edexcel writes it P = E ÷ t, with E for work done."],
    }),
    equation({
      id: "efficiency",
      label: "Efficiency",
      alt: ["Useful energy out", "Wasted energy"],
      symbols: "efficiency = useful energy out ÷ total energy in",
      words: "or efficiency = useful power out ÷ total power in",
      tags: [LEARN],
      quantities: [
        ["efficiency", "a number from 0 to 1, with no unit. Multiply by 100 for a percentage", null],
        ["energy", "useful output and total input energy", "joules (J)"],
        ["power", "useful output and total input power", "watts (W)"],
      ],
      example: "a lamp that gives out 20 J of light for every 100 J it takes in is 0.2, or 20%, efficient.",
      notes: [
        "Nothing is more than 100% efficient. The rest of the energy is wasted, usually as heat to the surroundings.",
        "Only AQA lists the power version, but it works the same way on any board.",
      ],
    }),
    equation({
      id: "specific-heat-capacity",
      label: "Specific heat capacity",
      alt: ["ΔE = mcΔθ", "Change in thermal energy", "Heating"],
      symbols: "ΔE = m c Δθ",
      words: "change in thermal energy = mass × specific heat capacity × temperature change",
      tags: [GIVEN],
      quantities: [
        ["ΔE", "change in thermal energy", "joules (J)"],
        ["m", "mass", "kilograms (kg)"],
        ["c", "specific heat capacity", "joules per kilogram per degree Celsius (J/kg °C)"],
        ["Δθ", "temperature change", "degrees Celsius (°C)"],
      ],
      rearranged: "c = ΔE ÷ (m Δθ), Δθ = ΔE ÷ (m c)",
      example: "warming 0.5 kg of water (c = 4,200 J/kg °C) by 20 °C takes 0.5 × 4,200 × 20 = 42,000 J.",
      notes: ["Specific heat capacity is the energy that warms 1 kg of a material by 1 °C. Edexcel writes it ΔQ = m × c × Δθ."],
    }),
    equation({
      id: "specific-latent-heat",
      label: "Specific latent heat",
      alt: ["E = mL", "Change of state", "Melting and boiling"],
      symbols: "E = m L",
      words: "energy for a change of state = mass × specific latent heat",
      tags: [GIVEN],
      quantities: [["E", "energy to melt, boil, freeze or condense it", "joules (J)"], ["m", "mass", "kilograms (kg)"], ["L", "specific latent heat", "joules per kilogram (J/kg)"]],
      rearranged: "L = E ÷ m, m = E ÷ L",
      example: "melting 0.2 kg of ice (L = 334,000 J/kg) takes 0.2 × 334,000 = 66,800 J.",
      notes: [
        "The temperature stays the same while the state changes. Latent heat of fusion is for melting and freezing, and of vaporisation for boiling and condensing.",
        "OCR writes it E = m l, and Edexcel Q = m × L.",
      ],
    }),
  ],
});

sections.push({
  id: "electricity",
  title: "Electricity",
  entries: [
    equation({
      id: "charge",
      label: "Charge, current and time",
      alt: ["Q = It", "Charge flow"],
      symbols: "Q = I t",
      words: "charge flow = current × time",
      tags: [LEARN],
      quantities: [["Q", "charge", "coulombs (C)"], ["I", "current", "amperes, or amps (A)"], ["t", "time", "seconds (s)"]],
      rearranged: "I = Q ÷ t, t = Q ÷ I",
      example: "a current of 2 A for 30 s moves 60 C of charge.",
      notes: ["Current is the rate of flow of charge: 1 A is 1 C every second."],
    }),
    equation({
      id: "ohms-law",
      label: "Potential difference, current and resistance",
      alt: ["V = IR", "Ohm's law", "Voltage"],
      symbols: "V = I R",
      words: "potential difference = current × resistance",
      tags: [LEARN],
      quantities: [["V", "potential difference, or voltage", "volts (V)"], ["I", "current", "amperes (A)"], ["R", "resistance", "ohms (Ω)"]],
      rearranged: "I = V ÷ R, R = V ÷ I",
      example: "a current of 0.5 A through a 12 Ω resistor needs a potential difference of 6 V.",
      notes: ["For a resistor at a steady temperature, current is proportional to potential difference: that's Ohm's law. A filament lamp's resistance rises as it heats up."],
    }),
    equation({
      id: "power-current-voltage",
      label: "Power, current and potential difference",
      alt: ["P = IV", "Electrical power"],
      symbols: "P = V I",
      words: "power = potential difference × current",
      tags: [LEARN],
      quantities: [["P", "power", "watts (W)"], ["V", "potential difference", "volts (V)"], ["I", "current", "amperes (A)"]],
      rearranged: "I = P ÷ V, V = P ÷ I",
      example: "a heater on the 230 V mains taking 5 A has a power of 1,150 W.",
    }),
    equation({
      id: "power-current-resistance",
      label: "Power, current and resistance",
      alt: ["P = I²R", "Heating in a wire"],
      symbols: "P = I² R",
      words: "power = current² × resistance",
      tags: [LEARN],
      quantities: [["P", "power", "watts (W)"], ["I", "current", "amperes (A)"], ["R", "resistance", "ohms (Ω)"]],
      rearranged: "R = P ÷ I², I = √(P ÷ R)",
      example: "3 A through a 4 Ω resistor transfers 3² × 4 = 36 W.",
      notes: ["It's why the National Grid sends power at a high voltage and low current: less current means much less energy wasted heating the cables."],
    }),
    equation({
      id: "energy-power-time",
      label: "Energy, power and time",
      alt: ["E = Pt", "Kilowatt-hours"],
      symbols: "E = P t",
      words: "energy transferred = power × time",
      tags: [LEARN],
      quantities: [["E", "energy transferred", "joules (J)"], ["P", "power", "watts (W)"], ["t", "time", "seconds (s)"]],
      rearranged: "P = E ÷ t, t = E ÷ P",
      example: "a 2,000 W heater on for 10 minutes (600 s) transfers 2,000 × 600 = 1,200,000 J.",
      notes: ["With power in kilowatts and time in hours, the energy comes out in kilowatt-hours (kWh), the unit on electricity bills. That heater uses 2 kW × 0.5 h = 1 kWh in half an hour."],
    }),
    equation({
      id: "energy-charge-voltage",
      label: "Energy, charge and potential difference",
      alt: ["E = QV"],
      symbols: "E = Q V",
      words: "energy transferred = charge flow × potential difference",
      tags: [LEARN],
      quantities: [["E", "energy transferred", "joules (J)"], ["Q", "charge", "coulombs (C)"], ["V", "potential difference", "volts (V)"]],
      rearranged: "Q = E ÷ V, V = E ÷ Q",
      example: "10 C passing through a 12 V lamp transfers 120 J.",
      notes: ["So 1 V means 1 J of energy for every coulomb of charge."],
    }),
    equation({
      id: "energy-current-voltage-time",
      label: "Energy, current, potential difference and time",
      alt: ["E = IVt"],
      symbols: "E = I V t",
      words: "energy transferred = current × potential difference × time",
      tags: [GIVEN, "Edexcel only"],
      quantities: [["E", "energy transferred", "joules (J)"], ["I", "current", "amperes (A)"], ["V", "potential difference", "volts (V)"], ["t", "time", "seconds (s)"]],
      example: "2 A at 6 V for 60 s transfers 2 × 6 × 60 = 720 J.",
      notes: ["It's E = P t with P = I V put in, so it works on any board."],
    }),
    {
      id: "series-circuits",
      label: "Series circuits",
      alt: ["Components in series", "Resistors in series"],
      answer: [{ image: "series-circuit" }, text("Same current through every component"), text("Potential differences add up to the supply's"), text("Total resistance R = R₁ + R₂")],
      detail: [
        text("Everything is in one loop, so the current has only one path. Break the loop anywhere and it all stops."),
        text("Adding a resistor in series raises the total resistance, so the current falls."),
        text("Example: a 6 V battery with 4 Ω and 8 Ω in series has 12 Ω in total, so 6 ÷ 12 = 0.5 A flows. The 4 Ω resistor has 2 V across it and the 8 Ω resistor 4 V."),
        text("An ammeter goes in series, in the loop. A voltmeter goes in parallel, across the component."),
      ],
    },
    {
      id: "parallel-circuits",
      label: "Parallel circuits",
      alt: ["Components in parallel", "Resistors in parallel"],
      answer: [{ image: "parallel-circuit" }, text("Same potential difference across every branch"), text("Branch currents add up to the total current"), text("Total resistance is less than the smallest one")],
      detail: [
        text("Each branch is its own loop through the supply, so one can be switched off without the others. House lights are wired this way."),
        text("Adding a branch gives the current another path, so the total resistance falls and the total current rises."),
        text("Example: 6 V across 3 Ω and 6 Ω in parallel drives 2 A and 1 A, so 3 A comes from the battery."),
        text("GCSE doesn't ask you to work out the total resistance of resistors in parallel. That formula, 1/R = 1/R₁ + 1/R₂, comes at A level."),
      ],
    },
  ],
});

sections.push({
  id: "waves",
  title: "Waves and light",
  entries: [
    equation({
      id: "wave-speed",
      label: "Wave speed",
      alt: ["v = fλ", "Wave equation"],
      symbols: "v = f λ",
      words: "wave speed = frequency × wavelength",
      tags: [LEARN],
      quantities: [["v", "wave speed", "metres per second (m/s)"], ["f", "frequency", "hertz (Hz)"], ["λ", "wavelength, said lambda", "metres (m)"]],
      rearranged: "f = v ÷ λ, λ = v ÷ f",
      example: "a water wave with a frequency of 2 Hz and a wavelength of 0.5 m travels at 1 m/s.",
      notes: ["Every electromagnetic wave travels at 300,000,000 m/s (3 × 10⁸ m/s) in a vacuum."],
    }),
    equation({
      id: "period",
      label: "Period and frequency",
      alt: ["T = 1/f", "Time period"],
      symbols: "T = 1 ÷ f",
      words: "period = 1 ÷ frequency",
      tags: [GIVEN, "AQA only"],
      quantities: [["T", "period, the time for one complete wave", "seconds (s)"], ["f", "frequency, waves each second", "hertz (Hz)"]],
      rearranged: "f = 1 ÷ T",
      example: "the UK's 50 Hz mains supply has a period of 1 ÷ 50 = 0.02 s.",
      notes: ["Only AQA lists it, but it's true on any board."],
    }),
    equation({
      id: "magnification",
      label: "Magnification",
      alt: ["Lens magnification", "Image height"],
      symbols: "magnification = image height ÷ object height",
      words: "No unit: it's a ratio",
      tags: [GIVEN, PHYSICS, "AQA only"],
      quantities: [["image height", "height of the image the lens makes", "the same unit as the object height"], ["object height", "height of the object", "any unit, such as cm"]],
      example: "a lens that makes a 6 cm image of a 2 cm object magnifies it 3 times.",
      notes: ["Measure both heights in the same unit, and the units cancel."],
    }),
  ],
});

sections.push({
  id: "matter",
  title: "Matter",
  entries: [
    equation({
      id: "density",
      label: "Density",
      alt: ["ρ = m / V", "Rho"],
      symbols: "ρ = m ÷ V",
      words: "density = mass ÷ volume",
      tags: [LEARN],
      quantities: [["ρ", "density, said rho", "kilograms per cubic metre (kg/m³)"], ["m", "mass", "kilograms (kg)"], ["V", "volume", "cubic metres (m³)"]],
      rearranged: "m = ρ V, V = m ÷ ρ",
      example: "a 2 kg block with a volume of 0.001 m³ (1 litre) has a density of 2,000 kg/m³.",
      notes: ["Water's density is 1,000 kg/m³, or 1 g/cm³. Anything denser sinks in it."],
    }),
    equation({
      id: "gas-pressure-volume",
      label: "Pressure and volume of a gas",
      alt: ["pV = constant", "Boyle's law", "p₁V₁ = p₂V₂"],
      symbols: "p V = constant, or p₁ V₁ = p₂ V₂",
      words: "pressure × volume = constant",
      tags: [GIVEN, PHYSICS],
      quantities: [["p", "pressure", "pascals (Pa)"], ["V", "volume", "cubic metres (m³)"]],
      example: "squashing a gas at 100,000 Pa from 0.003 m³ to 0.001 m³ raises its pressure to 300,000 Pa.",
      notes: [
        "Only for a fixed mass of gas kept at the same temperature. Halve the volume and the pressure doubles.",
        "AQA and OCR write it p V = constant, and Edexcel P₁ × V₁ = P₂ × V₂.",
      ],
    }),
  ],
});

sections.push({
  id: "magnetism",
  title: "Magnetism and transformers",
  entries: [
    equation({
      id: "motor-effect",
      label: "Force on a wire in a magnetic field",
      alt: ["F = BIL", "Motor effect", "Magnetic flux density"],
      symbols: "F = B I l",
      words: "force = magnetic flux density × current × length",
      tags: [GIVEN, HIGHER],
      quantities: [
        ["F", "force on the wire", "newtons (N)"],
        ["B", "magnetic flux density", "teslas (T)"],
        ["I", "current", "amperes (A)"],
        ["l", "length of wire in the field", "metres (m)"],
      ],
      rearranged: "B = F ÷ (I l), I = F ÷ (B l), l = F ÷ (B I)",
      example: "0.5 m of wire carrying 3 A at right angles to a 0.2 T field feels a force of 0.2 × 3 × 0.5 = 0.3 N.",
      notes: ["Only when the wire is at right angles to the field. Along the field, there's no force. Fleming's left-hand rule gives the force's direction."],
    }),
    equation({
      id: "transformer-turns",
      label: "Transformer turns",
      alt: ["Vp / Vs = np / ns", "Turns ratio", "Step-up and step-down"],
      symbols: "Vₚ ÷ Vₛ = nₚ ÷ nₛ",
      words: "primary p.d. ÷ secondary p.d. = primary turns ÷ secondary turns",
      tags: [GIVEN, HIGHER, PHYSICS],
      quantities: [
        ["Vₚ, Vₛ", "potential difference across the primary (input) and secondary (output) coils", "volts (V)"],
        ["nₚ, nₛ", "number of turns on the primary and secondary coils, with no unit", null],
      ],
      rearranged: "Vₛ = Vₚ × nₛ ÷ nₚ",
      example: "230 V across 1,000 turns, with 50 turns on the secondary coil, gives 230 × 50 ÷ 1,000 = 11.5 V.",
      notes: ["More turns on the secondary coil steps the voltage up, and fewer steps it down. Transformers only work with alternating current. Edexcel and OCR write the turns as N."],
    }),
    equation({
      id: "transformer-power",
      label: "Transformer power",
      alt: ["VpIp = VsIs", "Transformer current"],
      symbols: "Vₚ Iₚ = Vₛ Iₛ",
      words: "primary p.d. × primary current = secondary p.d. × secondary current",
      tags: [GIVEN],
      quantities: [["Vₚ, Vₛ", "potential difference across the primary and secondary coils", "volts (V)"], ["Iₚ, Iₛ", "current in the primary and secondary coils", "amperes (A)"]],
      rearranged: "Iₛ = Vₚ Iₚ ÷ Vₛ, Iₚ = Vₛ Iₛ ÷ Vₚ",
      example: "230 V × 0.5 A in is 115 W, so at 11.5 V the secondary coil carries 115 ÷ 11.5 = 10 A.",
      notes: [
        "Power in equals power out, for a transformer that's 100% efficient. Stepping the voltage up steps the current down.",
        "Higher tier only for AQA. Edexcel and OCR use it in both tiers.",
      ],
    }),
  ],
});

sections.push({
  id: "units",
  title: "Quantities and units",
  entries: [
    unit("unit-distance", "Distance, length, height", "metre (m)", ["Symbols s, d, h, l, x and λ, depending on the equation. 1 km = 1,000 m, 1 m = 100 cm = 1,000 mm."], ["Length", "Metre"]),
    unit("unit-mass", "Mass", "kilogram (kg)", ["Symbol m. 1 kg = 1,000 g. Convert grams to kilograms before using an equation."], ["Kilogram"]),
    unit("unit-time", "Time", "second (s)", ["Symbol t. 1 minute = 60 s, 1 hour = 3,600 s. Convert before using an equation, except for kilowatt-hours."], ["Second"]),
    unit("unit-temperature", "Temperature", "degree Celsius (°C), or kelvin (K)", ["Symbol θ for °C, T for kelvin. A change of 1 °C is the same as a change of 1 K.", "0 K, absolute zero, is −273 °C. To turn °C into kelvin, add 273."], ["Kelvin", "Celsius"]),
    unit("unit-area", "Area", "square metre (m²)", ["Symbol A. 1 m² = 10,000 cm²."]),
    unit("unit-volume", "Volume", "cubic metre (m³)", ["Symbol V. 1 m³ = 1,000 litres = 1,000,000 cm³. 1 litre = 1,000 cm³ = 1 dm³."]),
    unit("unit-density", "Density", "kilogram per cubic metre (kg/m³)", ["Symbol ρ. 1 g/cm³ = 1,000 kg/m³."]),
    unit("unit-speed", "Speed and velocity", "metre per second (m/s)", ["Symbols v, and u for an initial velocity. Velocity is speed in a given direction.", "To turn km/h into m/s, divide by 3.6."], ["Velocity"]),
    unit("unit-acceleration", "Acceleration", "metre per second squared (m/s²)", ["Symbol a. Velocity changes by that many m/s every second."]),
    unit("unit-force", "Force and weight", "newton (N)", ["Symbols F, and W for weight. 1 N accelerates 1 kg at 1 m/s²."], ["Newton", "Weight"]),
    unit("unit-momentum", "Momentum", "kilogram metre per second (kg m/s)", ["Symbol p."]),
    unit("unit-energy", "Energy and work done", "joule (J)", ["Symbols E, and W for work done. 1 J = 1 N m. 1 kJ = 1,000 J, 1 MJ = 1,000,000 J.", "Electricity bills use kilowatt-hours: 1 kWh = 3,600,000 J."], ["Joule", "Work", "Kilowatt-hour"]),
    unit("unit-power", "Power", "watt (W)", ["Symbol P. 1 W = 1 J/s. 1 kW = 1,000 W."], ["Watt"]),
    unit("unit-pressure", "Pressure", "pascal (Pa)", ["Symbol p. 1 Pa = 1 N/m². The air's pressure at sea level is about 100,000 Pa, or 100 kPa."], ["Pascal"]),
    unit("unit-charge", "Charge", "coulomb (C)", ["Symbol Q. 1 C = 1 A for 1 s."], ["Coulomb"]),
    unit("unit-current", "Current", "ampere, or amp (A)", ["Symbol I. 1 mA = 0.001 A."], ["Ampere", "Amp"]),
    unit("unit-potential-difference", "Potential difference", "volt (V)", ["Symbol V. Often called voltage. 1 V = 1 J/C."], ["Voltage", "Volt", "p.d."]),
    unit("unit-resistance", "Resistance", "ohm (Ω)", ["Symbol R. 1 Ω = 1 V/A. 1 kΩ = 1,000 Ω."], ["Ohm"]),
    unit("unit-frequency", "Frequency", "hertz (Hz)", ["Symbol f. 1 Hz is one wave, or cycle, every second. 1 kHz = 1,000 Hz."], ["Hertz"]),
    unit("unit-spring-constant", "Spring constant", "newton per metre (N/m)", ["Symbol k. A stiffer spring has a bigger spring constant."]),
    unit("unit-field-strength", "Gravitational field strength", "newton per kilogram (N/kg)", ["Symbol g. The same as m/s², the acceleration of a falling object."]),
    unit("unit-specific-heat-capacity", "Specific heat capacity", "joule per kilogram per degree Celsius (J/kg °C)", ["Symbol c. Water's is about 4,200 J/kg °C, high compared with most materials."]),
    unit("unit-specific-latent-heat", "Specific latent heat", "joule per kilogram (J/kg)", ["Symbol L. No temperature in the unit, as the temperature doesn't change while the state does."]),
    unit("unit-flux-density", "Magnetic flux density", "tesla (T)", ["Symbol B. The strength of a magnetic field."], ["Tesla"]),
    unit("unit-moment", "Moment", "newton metre (N m)", ["Symbol M. A force times a distance."]),
    {
      id: "unit-prefixes",
      label: "Prefixes",
      alt: ["Kilo, mega, milli", "Standard form"],
      answer: [text("giga (G) ×10⁹, mega (M) ×10⁶, kilo (k) ×10³"), text("centi (c) ×10⁻², milli (m) ×10⁻³, micro (μ) ×10⁻⁶, nano (n) ×10⁻⁹")],
      detail: [
        text("Convert to the base unit before using an equation: 3 kW = 3,000 W, 5 mA = 0.005 A, 2 μs = 0.000002 s."),
        text("Example: 250 nm (nanometres) of wavelength is 250 × 10⁻⁹ m = 2.5 × 10⁻⁷ m."),
      ],
    },
  ],
});

const sheet = {
  schemaVersion: 1,
  title: "GCSE Physics Equations",
  description: "Every equation for GCSE Physics and Combined Science (AQA, Edexcel and OCR Gateway), each with what its letters stand for, their units and an example, tagged learn or given, Higher only and Physics only, with graphs, circuits and units.",
  tags: ["physics", "gcse", "revision", "science", "formulas", "exams"],
  images,
  sections,
};

// What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
const preview = [
  "speed", "uniform-acceleration", "velocity-time-graph", "force-mass-acceleration", "moment", "hookes-law",
  "kinetic-energy", "efficiency", "specific-heat-capacity", "charge", "ohms-law", "series-circuits",
  "wave-speed", "density", "motor-effect", "unit-force", "unit-energy",
];

const about = {
  group: "Science",
  licence: "CC-BY-4.0",
  credits: [],
  preview,
};

writeFileSync(`${out}sheet.json`, JSON.stringify(sheet, null, 2) + "\n");
writeFileSync(`${out}about.json`, JSON.stringify(about, null, 2) + "\n");
const entries = sections.reduce((n, s) => n + s.entries.length, 0);
console.log(`Wrote ${sections.length} sections, ${entries} entries, ${images.length} images.`);
