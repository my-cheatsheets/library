// Draws the sheet's pictures as SVG: a clock face with IIII for four, and numerals with
// a bar over them. The sheet format has no <text> element, so each letter is drawn from
// shapes, in the style of carved Roman capitals: thick and thin strokes, with serifs.

const INK = '#222222';
const PAPER = '#fbf7ec';
const H = 100; // Letter height, in the letters' own units.
const GAP = 8; // Space between letters.

const n = (x) => +x.toFixed(2);
const poly = (...pts) => `M${pts.map(([x, y]) => `${n(x)},${n(y)}`).join(' L')} Z`;
const rect = (x, y, w, h) => poly([x, y], [x + w, y], [x + w, y + h], [x, y + h]);
// A stroke from (top, 0) to (bottom, H), its width changing from wTop to wBottom.
const arm = (top, bottom, wTop, wBottom = wTop) =>
  poly([top - wTop / 2, 0], [top + wTop / 2, 0], [bottom + wBottom / 2, H], [bottom - wBottom / 2, H]);
const serif = (x, y, w = 26) => rect(x - w / 2, y === 0 ? 0 : H - 5, w, 5);
// A point on an ellipse at an angle in degrees, clockwise from the right, y down.
const at = (cx, cy, rx, ry, deg) => [cx + rx * Math.cos((deg * Math.PI) / 180), cy + ry * Math.sin((deg * Math.PI) / 180)];

const THICK = 16;
const THIN = 7;

// Each letter: its width, and the path's d, drawn from x = 0.
const LETTERS = {
  I: { width: 26, d: [rect(13 - THICK / 2, 0, THICK, H), serif(13, 0), serif(13, H)] },
  V: {
    width: 72,
    d: [arm(16, 36, THICK + 2, 3), arm(60, 36, THIN, 3), serif(16, 0, 30), serif(60, 0, 22)],
  },
  X: {
    width: 70,
    d: [arm(16, 56, THICK + 2), arm(56, 14, THIN), serif(16, 0, 28), serif(56, 0, 22),
      serif(14, H, 22), serif(56, H, 28)],
  },
  L: {
    width: 58,
    d: [rect(13 - THICK / 2, 0, THICK, H), serif(13, 0), serif(13, H), rect(5, H - THIN, 53, THIN),
      rect(53, H - 24, 5, 24)],
  },
  C: {
    width: 70,
    d: (() => {
      const [cx, cy] = [38, 50];
      const o1 = at(cx, cy, 36, 50, -48), o2 = at(cx, cy, 36, 50, 48);
      const i1 = at(cx + 5, cy, 24, 43, -48), i2 = at(cx + 5, cy, 24, 43, 48);
      return [
        `M${n(o1[0])},${n(o1[1])} A36,50 0 1 0 ${n(o2[0])},${n(o2[1])} L${n(i2[0])},${n(i2[1])} A24,43 0 1 1 ${n(i1[0])},${n(i1[1])} Z`,
        rect(o1[0] - 6, o1[1] - 1, 7, 19), rect(o2[0] - 6, o2[1] - 18, 7, 19),
      ];
    })(),
  },
  D: {
    width: 78,
    d: [
      // The bowl's inside is drawn the other way round, so it's left as a hole.
      `M5,0 H30 A44,50 0 0 1 30,100 H5 Z M${13 + THICK / 2},${THIN} V${100 - THIN} H29 A29,${50 - THIN} 0 0 0 29,${THIN} Z`,
      serif(13, 0), serif(13, H),
    ],
  },
  M: {
    width: 104,
    d: [arm(14, 12, THIN), arm(17, 52, THICK + 2, 3), arm(86, 52, THIN, 3), arm(88, 90, THICK),
      serif(14, 0, 18), serif(12, H, 22), serif(88, 0, 22), serif(90, H, 28)],
  },
};

/** How wide a numeral is, in letter units. */
export function width(numeral) {
  return [...numeral].reduce((sum, ch) => sum + LETTERS[ch].width, 0) + GAP * (numeral.length - 1);
}

/** A numeral's path data, from (0, 0) to (width, H). */
export function numeralPath(numeral) {
  let x = 0;
  const parts = [];
  for (const ch of numeral) {
    const letter = LETTERS[ch];
    if (!letter) throw new Error(`no letter ${ch}`);
    parts.push(`<path transform='translate(${n(x)} 0)' d='${letter.d.join(' ')}'/>`);
    x += letter.width + GAP;
  }
  return parts.join('');
}

const svg = (w, h, body) =>
  `<svg viewBox='0 0 ${w} ${h}' xmlns='http://www.w3.org/2000/svg' width='${w}' height='${h}'>${body}</svg>`;

/** A clock face with radial numerals, IIII for four, its hands at four o'clock. */
export function clock() {
  const size = 240, c = size / 2;
  const scale = 0.25, outer = 97; // Numerals stand between outer and outer - 25.
  let body = `<circle cx='${c}' cy='${c}' r='116' fill='${PAPER}' stroke='${INK}' stroke-width='4'/>`;
  body += `<circle cx='${c}' cy='${c}' r='104' fill='none' stroke='${INK}' stroke-width='1.2'/>`;
  body += `<circle cx='${c}' cy='${c}' r='68' fill='none' stroke='${INK}' stroke-width='1.2'/>`;
  // Minute marks: a ring of short lines, longer at each hour.
  const ticks = [];
  for (let m = 0; m < 60; m++) {
    const a = (m * 6 * Math.PI) / 180, r1 = m % 5 === 0 ? 106 : 108.5;
    ticks.push(`M${n(c + r1 * Math.sin(a))},${n(c - r1 * Math.cos(a))} L${n(c + 113 * Math.sin(a))},${n(c - 113 * Math.cos(a))}`);
  }
  body += `<path d='${ticks.join(' ')}' stroke='${INK}' stroke-width='1.6' fill='none'/>`;
  const hours = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
  body += `<g fill='${INK}'>`;
  hours.forEach((numeral, k) => {
    const w = width(numeral) * scale;
    body += `<g transform='rotate(${k * 30} ${c} ${c}) translate(${n(c - w / 2)} ${c - outer}) scale(${scale})'>${numeralPath(numeral)}</g>`;
  });
  body += '</g>';
  // Hands: the hour hand points at IIII, the minute hand at XII.
  const hand = (deg, length, w, tail) =>
    `<path transform='rotate(${deg} ${c} ${c})' d='${poly([c - w / 2, c + tail], [c - w / 2, c - length + 10], [c, c - length], [c + w / 2, c - length + 10], [c + w / 2, c + tail])}' fill='${INK}'/>`;
  body += hand(120, 58, 7, 14) + hand(0, 92, 4.5, 18);
  body += `<circle cx='${c}' cy='${c}' r='6' fill='${INK}'/><circle cx='${c}' cy='${c}' r='2' fill='${PAPER}'/>`;
  return svg(size, size, body);
}

/** Numerals with a bar over them, side by side on a tablet: V, X, IV and M. */
export function vinculum(numerals = ['V', 'X', 'IV', 'M']) {
  const scale = 0.5, pad = 22, spacing = 46, top = 22;
  const widths = numerals.map((m) => width(m) * scale);
  const w = widths.reduce((a, b) => a + b, 0) + spacing * (numerals.length - 1) + pad * 2;
  const h = top + 14 + H * scale + pad;
  let body = `<rect x='1' y='1' width='${n(w - 2)}' height='${n(h - 2)}' rx='8' fill='${PAPER}' stroke='#9e9e9e' stroke-width='1.5'/>`;
  body += `<g fill='${INK}'>`;
  let x = pad;
  numerals.forEach((numeral, i) => {
    body += `<path d='${rect(x - 2, top, widths[i] + 4, 5)}'/>`;
    body += `<g transform='translate(${n(x)} ${top + 14}) scale(${scale})'>${numeralPath(numeral)}</g>`;
    x += widths[i] + spacing;
  });
  body += '</g>';
  return svg(Math.ceil(w), Math.ceil(h), body);
}
