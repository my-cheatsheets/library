// Draws the sheet's diagrams as SVG. The sheet format doesn't allow <text>, so the numbers and
// unit names are drawn with a small stroke font, GLYPHS below.

// Each glyph is drawn in a box 10 units high, with the baseline at y = 10, and has a width.
const GLYPHS = {
  '0': [6, 'M3,0 C0.6,0 0,3 0,5 C0,7 0.6,10 3,10 C5.4,10 6,7 6,5 C6,3 5.4,0 3,0 Z'],
  '1': [6, 'M1.2,2.2 L3.6,0 V10'],
  '2': [6, 'M0.3,2.2 C0.8,0.6 1.9,0 3,0 C4.8,0 5.8,1.2 5.8,2.7 C5.8,4.6 3.6,6 0.2,10 H6'],
  '3': [6, 'M0.3,1 C1,0.3 2,0 3,0 C4.7,0 5.6,1 5.6,2.4 C5.6,3.9 4.4,4.8 2.6,4.8 C4.8,4.8 6,5.9 6,7.4 C6,9 4.6,10 3,10 C1.8,10 0.8,9.6 0,8.8'],
  '4': [6, 'M4.6,10 V0 L0,7 H6'],
  '5': [6, 'M5.6,0 H1 L0.5,4.5 C1.2,3.9 2.1,3.6 3,3.6 C4.9,3.6 6,4.9 6,6.7 C6,8.6 4.7,10 2.9,10 C1.7,10 0.8,9.5 0,8.7'],
  '6': [6, 'M5.3,0.8 C4.7,0.3 4,0 3.2,0 C1.2,0 0,2.2 0,5.5 C0,8.5 1.3,10 3.1,10 C4.8,10 6,8.8 6,6.9 C6,5 4.8,3.9 3.2,3.9 C1.8,3.9 0.6,4.7 0,6'],
  '7': [6, 'M0,0 H6 L2.2,10'],
  '8': [6, 'M3,4.7 C1.4,4.7 0.4,3.8 0.4,2.4 C0.4,1 1.5,0 3,0 C4.5,0 5.6,1 5.6,2.4 C5.6,3.8 4.6,4.7 3,4.7 C1.2,4.7 0,5.8 0,7.3 C0,8.9 1.3,10 3,10 C4.7,10 6,8.9 6,7.3 C6,5.8 4.8,4.7 3,4.7 Z'],
  '9': [6, 'M0.7,9.2 C1.3,9.7 2,10 2.8,10 C4.8,10 6,7.8 6,4.5 C6,1.5 4.7,0 2.9,0 C1.2,0 0,1.2 0,3.1 C0,5 1.2,6.1 2.8,6.1 C4.2,6.1 5.4,5.3 6,4'],
  '-': [5, 'M0.6,5.5 H4.4'],
  '°': [4, 'M0.4,1.6 a1.3,1.3 0 1,0 2.6,0 a1.3,1.3 0 1,0 -2.6,0 Z'],
  'C': [6, 'M5.8,1.6 C5.1,0.6 4.1,0 3,0 C1.2,0 0,2.2 0,5 C0,7.8 1.2,10 3,10 C4.1,10 5.1,9.4 5.8,8.4'],
  'F': [5.5, 'M5.5,0 H0.3 V10 M0.3,4.8 H4.6'],
  'c': [5, 'M5,5.2 C4.5,4.4 3.8,4 3,4 C1.5,4 0.4,5.2 0.4,7 C0.4,8.8 1.5,10 3,10 C3.8,10 4.5,9.6 5,8.8'],
  'm': [7, 'M0.3,4 V10 M0.3,5.6 C0.7,4.5 1.4,4 2.2,4 C3,4 3.4,4.6 3.4,5.6 V10 M3.4,5.6 C3.8,4.5 4.5,4 5.3,4 C6.1,4 6.6,4.6 6.6,5.6 V10'],
  'i': [1.6, 'M0.8,4 V10 M0.8,1.5 V1.7'],
  'n': [5.2, 'M0.4,4 V10 M0.4,5.8 C0.9,4.6 1.8,4 2.8,4 C4,4 4.8,4.8 4.8,6 V10'],
  ' ': [3, ''],
};
const GAP = 1.6;

const n = (x) => String(Math.round(x * 100) / 100);

function textWidth(text) {
  return [...text].reduce((sum, ch, i) => sum + GLYPHS[ch][0] + (i ? GAP : 0), 0);
}

/** Text as one stroked path. `size` is the cap height; x is the left, centre or right edge. */
export function text(str, x, y, size, anchor = 'start', colour = '#1c1c1c', weight = 1.1) {
  const scale = size / 10;
  const width = textWidth(str) * scale;
  let left = anchor === 'middle' ? x - width / 2 : anchor === 'end' ? x - width : x;
  let d = '';
  let pen = 0;
  for (const ch of str) {
    const [w, path] = GLYPHS[ch];
    if (path) d += ` ${shift(path, pen)}`;
    pen += w + GAP;
  }
  return `<path transform='translate(${n(left)} ${n(y - size)}) scale(${n(scale)})' d='${d.trim()}' fill='none' stroke='${colour}' stroke-width='${n(weight / scale)}' stroke-linecap='round' stroke-linejoin='round'/>`;
}

// Moves a glyph's absolute coordinates right by dx. Relative (lower-case) commands are left alone.
function shift(path, dx) {
  if (!dx) return path;
  const out = [];
  const tokens = path.match(/[A-Za-z]|-?[0-9.]+/g);
  let cmd = '';
  let i = 0;
  let arg = 0;
  while (i < tokens.length) {
    const t = tokens[i++];
    if (/[A-Za-z]/.test(t)) { cmd = t; arg = 0; out.push(t); continue; }
    let v = Number(t);
    if (cmd === 'H') v += dx;
    else if (cmd === 'M' || cmd === 'L' || cmd === 'C') { if (arg % 2 === 0) v += dx; }
    out.push(n(v));
    arg++;
  }
  return out.join(' ').replace(/ ([A-Za-z]) /g, ' $1').replace(/^([A-Za-z]) /, '$1');
}

const svg = (w, h, body) => `<svg viewBox='0 0 ${w} ${h}' xmlns='http://www.w3.org/2000/svg' width='${w}' height='${h}'>${body}</svg>`;

const INK = '#1c1c1c';
const GREY = '#9e9e9e';
const RED = '#c62828';
const BLUE = '#1565c0';

/** A vertical thermometer, °C on the left and °F on the right, from -40 to 110 °C. */
export function thermometerVertical() {
  const top = 40, bottom = 470, lo = -40, hi = 110;
  const yOf = (c) => bottom - ((c - lo) / (hi - lo)) * (bottom - top);
  const cx = 130;
  let body = '';
  // Tube and bulb.
  body += `<rect x='${cx - 9}' y='${top - 16}' width='18' height='${bottom - top + 30}' rx='9' fill='#ffffff' stroke='${GREY}' stroke-width='1.5'/>`;
  body += `<circle cx='${cx}' cy='${bottom + 30}' r='20' fill='${RED}' stroke='${GREY}' stroke-width='1.5'/>`;
  body += `<rect x='${cx - 4}' y='${n(yOf(37))}' width='8' height='${n(bottom + 14 - yOf(37))}' fill='${RED}'/>`;
  // Celsius ticks on the left.
  for (let c = lo; c <= hi; c += 5) {
    const y = n(yOf(c));
    const major = c % 10 === 0;
    body += `<line x1='${cx - 12}' y1='${y}' x2='${cx - (major ? 30 : 22)}' y2='${y}' stroke='${INK}' stroke-width='${major ? 1.4 : 0.9}'/>`;
    if (major) body += text(String(c), cx - 36, yOf(c) + 4.5, 9, 'end');
  }
  // Fahrenheit ticks on the right, every 10 °F, labelled every 20 °F.
  for (let f = -40; f <= 230; f += 10) {
    const y = n(yOf((f - 32) * 5 / 9));
    const major = f % 20 === 0;
    body += `<line x1='${cx + 12}' y1='${y}' x2='${cx + (major ? 30 : 22)}' y2='${y}' stroke='${INK}' stroke-width='${major ? 1.4 : 0.9}'/>`;
    if (major) body += text(String(f), cx + 36, yOf((f - 32) * 5 / 9) + 4.5, 9, 'start');
  }
  body += text('°C', cx - 36, 22, 11, 'end', BLUE, 1.5);
  body += text('°F', cx + 36, 22, 11, 'start', RED, 1.5);
  return svg(260, 530, body);
}

/** The same scale lying down, °C above and °F below, for a wide screen. */
export function thermometerHorizontal() {
  const left = 30, right = 590, lo = -40, hi = 110;
  const xOf = (c) => left + ((c - lo) / (hi - lo)) * (right - left);
  const mid = 70;
  let body = '';
  body += `<rect x='${left - 14}' y='${mid - 7}' width='${right - left + 28}' height='14' rx='7' fill='#ffffff' stroke='${GREY}' stroke-width='1.2'/>`;
  body += `<rect x='${left - 10}' y='${mid - 3}' width='${n(xOf(37) - left + 10)}' height='6' fill='${RED}'/>`;
  for (let c = lo; c <= hi; c += 5) {
    const x = n(xOf(c));
    const major = c % 10 === 0;
    body += `<line x1='${x}' y1='${mid - 9}' x2='${x}' y2='${mid - (major ? 22 : 15)}' stroke='${INK}' stroke-width='${major ? 1.3 : 0.8}'/>`;
    if (major) body += text(String(c), xOf(c), mid - 27, 9, 'middle');
  }
  for (let f = -40; f <= 230; f += 10) {
    const x = n(xOf((f - 32) * 5 / 9));
    const major = f % 20 === 0;
    body += `<line x1='${x}' y1='${mid + 9}' x2='${x}' y2='${mid + (major ? 22 : 15)}' stroke='${INK}' stroke-width='${major ? 1.3 : 0.8}'/>`;
    if (major) body += text(String(f), xOf((f - 32) * 5 / 9), mid + 37, 9, 'middle');
  }
  body += text('°C', 4, 24, 11, 'start', BLUE, 1.5);
  body += text('°F', 4, 128, 11, 'start', RED, 1.5);
  return svg(620, 136, body);
}

/** Inches above centimetres, both to the same scale, `cm` centimetres long. */
export function ruler(cm = 10) {
  const left = 20, pxPerCm = 36, pxPerIn = pxPerCm * 2.54, mid = 66;
  const w = Math.ceil(left * 2 + cm * pxPerCm);
  let body = '';
  body += `<rect x='${left - 10}' y='${mid - 46}' width='${n(cm * pxPerCm + 20)}' height='92' rx='4' fill='#fdf6e3' stroke='${GREY}' stroke-width='1.2'/>`;
  body += `<line x1='${left - 10}' y1='${mid}' x2='${n(left + cm * pxPerCm + 10)}' y2='${mid}' stroke='${GREY}' stroke-width='0.8'/>`;
  // Inches along the top, in sixteenths.
  for (let s = 0; s <= 16 * 6; s++) {
    const x = left + (s / 16) * pxPerIn;
    if (x > left + cm * pxPerCm + 2) break;
    const len = s % 16 === 0 ? 20 : s % 8 === 0 ? 14 : s % 4 === 0 ? 10 : s % 2 === 0 ? 7 : 4;
    body += `<line x1='${n(x)}' y1='${mid - 46}' x2='${n(x)}' y2='${mid - 46 + len}' stroke='${INK}' stroke-width='${s % 16 === 0 ? 1.3 : 0.7}'/>`;
    if (s % 16 === 0 && s > 0) body += text(String(s / 16), x, mid - 12, 11, 'middle');
  }
  // Centimetres along the bottom, in millimetres.
  for (let mm = 0; mm <= cm * 10; mm++) {
    const x = left + (mm / 10) * pxPerCm;
    const len = mm % 10 === 0 ? 20 : mm % 5 === 0 ? 13 : 7;
    body += `<line x1='${n(x)}' y1='${mid + 46}' x2='${n(x)}' y2='${mid + 46 - len}' stroke='${INK}' stroke-width='${mm % 10 === 0 ? 1.3 : 0.6}'/>`;
    if (mm % 10 === 0 && mm > 0 && mm < cm * 10) body += text(String(mm / 10), x, mid + 23, 11, 'middle');
  }
  body += text('in', left + 4, mid - 12, 10, 'start', RED, 1.4);
  body += text('cm', left + 4, mid + 23, 10, 'start', BLUE, 1.4);
  return svg(w, 132, body);
}
