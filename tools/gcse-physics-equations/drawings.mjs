// Draws the sheet's four diagrams as SVG: two motion graphs and two circuits.
// The sheet format allows no <text> in an SVG, so the few letters on the axes are drawn as lines.

const INK = "#1c1c1c";
const FAINT = "#6b6b6b";
const LINE = "#1565c0";
const SHADE = "#bbdefb";

const svg = (width, height, body) =>
  `<svg viewBox='0 0 ${width} ${height}' xmlns='http://www.w3.org/2000/svg' width='${width}' height='${height}'>` +
  `<rect x='0.5' y='0.5' width='${width - 1}' height='${height - 1}' rx='6' fill='#ffffff' stroke='#9e9e9e'/>` +
  body +
  `</svg>`;

const stroke = (colour, width = 2) =>
  `fill='none' stroke='${colour}' stroke-width='${width}' stroke-linecap='round' stroke-linejoin='round'`;

// Lower-case letters about 12 units tall, with (x, y) at the top left.
const LETTERS = {
  d: (x, y) => `M${x + 7},${y} V${y + 12} M${x + 7},${y + 8.5} A3.5,3.5 0 1,0 ${x},${y + 8.5} A3.5,3.5 0 1,0 ${x + 7},${y + 8.5}`,
  t: (x, y) => `M${x + 2.5},${y + 1} V${y + 10} Q${x + 2.5},${y + 12} ${x + 5.5},${y + 12} M${x},${y + 5} H${x + 5.5}`,
  v: (x, y) => `M${x},${y + 5} L${x + 3.5},${y + 12} L${x + 7},${y + 5}`,
};
const letter = (name, x, y) => `<path d='${LETTERS[name](x, y)}' ${stroke(INK, 1.6)}/>`;

// Axes with arrowheads, origin at (30, 135), and the two axis letters.
const axes = (yLetter) =>
  `<path d='M30,135 V18 M25,25 L30,15 L35,25 M30,135 H222 M215,130 L225,135 L215,140' ${stroke(INK)}/>` +
  letter(yLetter, 10, 18) +
  letter("t", 214, 142);

// A dashed right-angled triangle under part of a line, to show its gradient.
const gradientTriangle = (x1, y1, x2, y2) =>
  `<path d='M${x1},${y1} H${x2} V${y2}' ${stroke(FAINT, 1.4)} stroke-dasharray='4 3'/>`;

export function distanceTimeGraph() {
  // Steady speed, then stopped, then a faster steady speed.
  const line = `<path d='M30,135 L120,55 L165,55 L205,22' ${stroke(LINE, 3)}/>`;
  // On the first part, from x = 50 to x = 100: y = 135 - (x - 30) * 80 / 90.
  const triangle = gradientTriangle(50, 117.2, 100, 72.8);
  return svg(240, 160, axes("d") + triangle + line);
}

export function velocityTimeGraph() {
  // Speeding up, then a steady speed, then slowing to a stop. The area under it is shaded.
  const area = `<path d='M30,135 L100,60 L165,60 L205,135 Z' fill='${SHADE}'/>`;
  const line = `<path d='M30,135 L100,60 L165,60 L205,135' ${stroke(LINE, 3)}/>`;
  // On the first part, from x = 45 to x = 85: y = 135 - (x - 30) * 75 / 70.
  const triangle = gradientTriangle(45, 118.9, 85, 76.1);
  return svg(240, 160, area + axes("v") + triangle + line);
}

// A cell: a long thin plate and a short thick one, with a gap in the wire between.
const cell = (x, y) =>
  `<rect x='${x - 8}' y='${y - 14}' width='16' height='28' fill='#ffffff'/>` +
  `<path d='M${x - 4},${y - 13} V${y + 13}' ${stroke(INK, 2)}/>` +
  `<path d='M${x + 4},${y - 7} V${y + 7}' ${stroke(INK, 4)}/>`;

// A resistor: a rectangle over the wire.
const resistor = (x, y) => `<rect x='${x - 16}' y='${y - 6}' width='32' height='12' fill='#ffffff' stroke='${INK}' stroke-width='2'/>`;

const dot = (x, y) => `<circle cx='${x}' cy='${y}' r='3.2' fill='${INK}'/>`;

export function seriesCircuit() {
  const wire = `<path d='M30,30 H170 V105 H30 Z' ${stroke(INK)}/>`;
  return svg(200, 135, wire + resistor(70, 30) + resistor(130, 30) + cell(100, 105));
}

export function parallelCircuit() {
  const wire = `<path d='M30,25 H170 M30,62 H170 M30,25 V105 H170 V25' ${stroke(INK)}/>`;
  return svg(200, 135, wire + resistor(100, 25) + resistor(100, 62) + dot(30, 62) + dot(170, 62) + cell(100, 105));
}
