// Builds sheets/units-and-conversions/sheet.json and about.json.
//   node tools/units-and-conversions/build.mjs
// Every figure on the sheet is worked out here from the units' legal definitions, with exact
// fractions, then rounded only when it's written. Nothing is typed in from memory.
import { writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { thermometerVertical, ruler } from './drawings.mjs';

const root = fileURLToPath(new URL('../../', import.meta.url));
const out = `${root}sheets/units-and-conversions/`;

// ---- Exact fractions -------------------------------------------------------------------------

const gcd = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; };
class Q {
  constructor(n, d = 1n) {
    if (d < 0n) { n = -n; d = -d; }
    const g = gcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  static of(x) {
    if (x instanceof Q) return x;
    const s = String(x);
    const [whole, frac = ''] = s.replace('-', '').split('.');
    const n = BigInt(whole + frac) * (s.startsWith('-') ? -1n : 1n);
    return new Q(n, 10n ** BigInt(frac.length));
  }
  mul(o) { o = Q.of(o); return new Q(this.n * o.n, this.d * o.d); }
  div(o) { o = Q.of(o); return new Q(this.n * o.d, this.d * o.n); }
  add(o) { o = Q.of(o); return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return this.add(Q.of(o).mul(-1)); }
  inv() { return new Q(this.d, this.n); }
  num() { return Number(this.n) / Number(this.d); }
}
const q = (x) => Q.of(x);

/** Rounds to `dp` decimal places, halves away from zero, and returns a digit string. */
function round(r, dp) {
  const scale = 10n ** BigInt(dp);
  const neg = r.n < 0n;
  const n = neg ? -r.n : r.n;
  let v = (n * scale * 2n + r.d) / (r.d * 2n);
  let s = v.toString().padStart(dp + 1, '0');
  if (dp) s = `${s.slice(0, -dp)}.${s.slice(-dp)}`;
  return (neg && v !== 0n ? '-' : '') + s;
}
const group = (s) => {
  const [i, f] = s.split('.');
  const neg = i.startsWith('-');
  const digits = neg ? i.slice(1) : i;
  const g = digits.length > 3 ? digits.replace(/\B(?=(\d{3})+$)/g, ',') : digits;
  return (neg ? '−' : '') + g + (f !== undefined ? `.${f}` : '');
};
/** The exact decimal, which must end. */
function exact(r) {
  let d = r.d, places = 0;
  for (const p of [2n, 5n]) while (d % p === 0n) d /= p;
  if (d !== 1n) throw new Error(`${r.n}/${r.d} doesn't end as a decimal`);
  while (10n ** BigInt(places) % r.d !== 0n) places++;
  return group(round(r, places));
}
/** Rounded to `dp` places, dropping trailing zeros unless `keep`. */
function fx(r, dp, keep = false) {
  let s = round(q(r), dp);
  if (!keep && s.includes('.')) s = s.replace(/0+$/, '').replace(/\.$/, '');
  return group(s);
}
const isExactly = (r, s) => { const a = q(r); const b = q(s); return a.n === b.n && a.d === b.d; };

// ---- Definitions -----------------------------------------------------------------------------
// Lengths and masses: the international yard and pound of 1959, as in the UK's Weights and
// Measures Act 1985, Schedule 1. Volumes: the UK gallon (same Act) and the US gallon of 231 cubic
// inches (NIST Handbook 44, Appendix C). Others from the BIPM SI Brochure and NIST SP 811.

const M = {
  inch: q('0.0254'),
  foot: q('0.3048'),
  yard: q('0.9144'),
  mile: q('0.9144').mul(1760),
  nmi: q(1852),
};
const KG = {
  lb: q('0.45359237'),
};
KG.oz = KG.lb.div(16);
KG.st = KG.lb.mul(14);
KG.longTon = KG.lb.mul(2240);
KG.shortTon = KG.lb.mul(2000);
KG.ukCwt = KG.lb.mul(112);
KG.usCwt = KG.lb.mul(100);
KG.troyOz = q('0.0311034768');

const L = {}; // litres
L.ukGal = q('4.54609');
L.ukPint = L.ukGal.div(8);
L.ukQuart = L.ukGal.div(4);
L.ukFlOz = L.ukPint.div(20);
L.cuIn = M.inch.mul(10).mul(M.inch.mul(10)).mul(M.inch.mul(10)); // dm³ = litres
L.cuFt = L.cuIn.mul(1728);
L.usGal = L.cuIn.mul(231);
L.usQuart = L.usGal.div(4);
L.usPint = L.usGal.div(8);
L.usFlOz = L.usGal.div(128);

const M2 = {
  sqIn: M.inch.mul(M.inch),
  sqFt: M.foot.mul(M.foot),
  sqYd: M.yard.mul(M.yard),
  acre: M.yard.mul(M.yard).mul(4840),
  sqMile: M.mile.mul(M.mile),
  ha: q(10000),
};

const g0 = q('9.80665'); // standard gravity, m/s², 3rd CGPM 1901
const PA = {
  psi: KG.lb.mul(g0).div(M2.sqIn),
  bar: q(100000),
  atm: q(101325),
  inHg: q('13595.1').mul(g0).mul(M.inch), // conventional mercury, NIST SP 811
};

const KMH = {
  mph: M.mile.div(1000),
  knot: M.nmi.div(1000),
  ms: q('3.6'),
};

const cToF = (c) => q(c).mul(9).div(5).add(32);
const fToC = (f) => q(f).sub(32).mul(5).div(9);

// Fuel: L/100 km = K / mpg, where K = 100 × litres per gallon ÷ km per mile.
const FUEL = {
  uk: L.ukGal.mul(100).div(M.mile.div(1000)),
  us: L.usGal.mul(100).div(M.mile.div(1000)),
};

// ---- Sanity checks against the published exact values ------------------------------------------
const checks = [
  [M.mile.mul(1000), '1609344', 'mile in mm'],
  [L.ukPint, '0.56826125', 'UK pint'],
  [L.usGal, '3.785411784', 'US gallon'],
  [L.usFlOz.mul(1000), '29.5735295625', 'US fl oz in ml'],
  [L.ukFlOz.mul(1000), '28.4130625', 'UK fl oz in ml'],
  [M2.acre, '4046.8564224', 'acre'],
  [KG.st, '6.35029318', 'stone'],
  [KG.oz.mul(1000), '28.349523125', 'ounce in g'],
  [L.cuIn.mul(1000), '16.387064', 'cubic inch in ml'],
];
for (const [r, want, what] of checks) if (!isExactly(r, want)) throw new Error(`${what}: ${exact(r)} isn't ${want}`);

// ---- Helpers for writing ------------------------------------------------------------------------
const t = (text) => ({ text });
const steps = (list) => ({ steps: list });
const e = (id, label, answer, detail, alt) => ({ id, label, ...(alt ? { alt } : {}), answer: answer.map(t), ...(detail ? { detail: detail.map((d) => (typeof d === 'string' ? t(d) : d)) } : {}) });

/** Feet and inches from metres, to the nearest inch. */
function feetInches(m) {
  const inches = Math.round(q(m).div(M.inch).num());
  return `${Math.floor(inches / 12)} ft ${inches % 12} in`;
}
/** Stone and pounds from kilograms, to the nearest pound. */
function stonePounds(kg) {
  const lb = Math.round(q(kg).div(KG.lb).num());
  return `${Math.floor(lb / 14)} st ${lb % 14} lb`;
}

// ---- The sheet ---------------------------------------------------------------------------------
const mm = (m) => q(m).mul(1000);
const cm = (m) => q(m).mul(100);
const g = (kg) => q(kg).mul(1000);
const ml = (l) => q(l).mul(1000);

const length = {
  id: 'length',
  title: 'Length',
  entries: [
    e('ruler', 'Inches and centimetres side by side', ['1 inch is exactly 2.54 cm'], [
      'Drawn to scale: the inches above, in sixteenths, and the centimetres below, in millimetres.',
      `So 4 inches is ${exact(cm(M.inch.mul(4)))} cm, and 10 cm is about ${fx(q('0.1').div(M.inch), 2)} inches.`,
    ]),
    e('inch', 'Inch (in)', [`Exactly ${exact(mm(M.inch))} mm`, 'About 2.5 cm'], [
      'Quick rule: inches × 2.5 for centimetres, or centimetres × 4 ÷ 10 for inches.',
      `12 inches make a foot. The symbol ″ is sometimes used, as in 5′ 9″.`,
      `1 cm is about ${fx(q('0.01').div(M.inch), 3)} inches. TV and phone screens are still sold by the inch, measured corner to corner: a 55-inch TV is ${fx(cm(M.inch.mul(55)), 0)} cm across its diagonal.`,
    ], ['in', '″']),
    e('foot', 'Foot (ft)', [`Exactly ${exact(cm(M.foot))} cm (${exact(M.foot)} m)`, 'About 30 cm'], [
      'Quick rule: 10 feet is about 3 metres.',
      '12 inches, or a third of a yard. The symbol ′ is sometimes used.',
      `1 metre is about ${fx(q(1).div(M.foot), 2)} feet, or 3 ft ${fx(q(1).div(M.inch).sub(36), 2)} in, near enough 3 ft 3⅜ in.`,
      'The US survey foot, a hair longer, was used for some American land surveys until it was retired at the end of 2022. Everyday feet are the same in the UK and the US.',
    ], ['ft', '′']),
    e('yard', 'Yard (yd)', [`Exactly ${exact(M.yard)} m`, 'About 91 cm, a little less than a metre'], [
      `Quick rule: a metre is about a yard and 3 inches. 100 m is about ${fx(q(100).div(M.yard), 0)} yards.`,
      '3 feet, or 36 inches.',
      'The yard is the base unit the others are defined from: since 1959, the UK, the US and others have agreed it is exactly 0.9144 m.',
      "UK road signs give short distances in yards, such as 'Services 300 yds'.",
    ], ['yd']),
    e('mile', 'Mile (mi)', [`Exactly ${exact(M.mile.div(1000))} km`, 'About 1.6 km'], [
      `Quick rule: 5 miles is about 8 km. Multiply miles by 8 and divide by 5. The other way, 1 km is about ${fx(q(1000).div(M.mile), 2)} miles, a little under two thirds of a mile.`,
      '1,760 yards, or 5,280 feet. The same in the UK and the US.',
      steps([
        `1 mile = ${fx(M.mile.div(1000), 2)} km`,
        `5 miles = ${fx(M.mile.mul(5).div(1000), 1, true)} km`,
        `10 miles = ${fx(M.mile.mul(10).div(1000), 1)} km`,
        `100 miles = ${fx(M.mile.mul(100).div(1000), 0)} km`,
        `5 km = ${fx(q(5000).div(M.mile), 2)} miles`,
        `10 km = ${fx(q(10000).div(M.mile), 2)} miles`,
        `100 km = ${fx(q(100000).div(M.mile), 1)} miles`,
        `A marathon, 42.195 km = ${fx(q(42195).div(M.mile), 2)} miles`,
      ]),
    ], ['mi', 'Statute mile']),
    e('nautical-mile', 'Nautical mile (nmi)', [`Exactly ${exact(M.nmi)} m`, `About ${fx(M.nmi.div(M.mile), 2)} miles`], [
      'Used at sea and in the air. It was based on one minute of latitude, a sixtieth of a degree, so charts double as a scale.',
      `A knot is a speed of one nautical mile an hour. 1 km is about ${fx(q(1000).div(M.nmi), 2)} nautical miles.`,
      'Not to be confused with the ordinary (statute) mile.',
    ], ['nmi', 'NM', 'Sea mile']),
    e('centimetre', 'Centimetre (cm)', [`About ${fx(q('0.01').div(M.inch), 3)} inches`, 'About 2/5 of an inch'], [
      '10 mm make 1 cm, and 100 cm make 1 m.',
      'Quick rule: centimetres ÷ 2.5 for inches. 30 cm is about a foot.',
    ], ['cm']),
    e('metre', 'Metre (m)', [`About ${fx(q(1).div(M.inch), 2)} inches`, `About ${fx(q(1).div(M.foot), 2)} feet, or ${fx(q(1).div(M.yard), 3)} yards`], [
      'Quick rule: a metre is a long stride, a yard plus 3 inches.',
      'Since 1983 it is defined by the speed of light: the distance light travels in 1/299,792,458 of a second.',
    ], ['m']),
    e('kilometre', 'Kilometre (km)', [`About ${fx(q(1000).div(M.mile), 4)} miles`, 'About 5/8 of a mile'], [
      'Quick rule: kilometres × 5 ÷ 8 for miles. 8 km is about 5 miles.',
      `1,000 metres, or about ${fx(q(1000).div(M.yard), 0)} yards.`,
    ], ['km']),
    e('height', 'Height: feet and inches in centimetres', [
      'Height in inches × 2.54 = centimetres',
      `5 ft 9 in = 69 inches = ${fx(cm(M.inch.mul(69)), 1)} cm`,
    ], [
      'Work out the total in inches first: feet × 12, plus the inches. Each line here is rounded to the nearest centimetre.',
      steps([[4, 10], [5, 0], [5, 2], [5, 4], [5, 6], [5, 8], [5, 10], [6, 0], [6, 2], [6, 4], [6, 6]].map(
        ([f, i]) => `${f} ft ${i} in = ${fx(cm(M.inch.mul(f * 12 + i)), 0)} cm`)),
      `The other way: centimetres ÷ 2.54 = inches, then ÷ 12 for feet. 170 cm is ${feetInches(q('1.7'))}, 180 cm is ${feetInches(q('1.8'))}.`,
    ], ['Height in cm', 'How tall in feet']),
  ],
};

const area = {
  id: 'area',
  title: 'Area',
  entries: [
    e('square-foot', 'Square foot (sq ft)', [`Exactly ${exact(M2.sqFt)} m²`, 'About 0.093 m², or 930 cm²'], [
      `Quick rule: 1 m² is about ${fx(q(1).div(M2.sqFt), 2)} sq ft, so divide square feet by about 10.8 for square metres.`,
      `A square a foot each way. Homes are often advertised by floor area: 1,000 sq ft is about ${fx(M2.sqFt.mul(1000), 0)} m².`,
    ], ['sq ft', 'ft²']),
    e('square-yard', 'Square yard (sq yd)', [`Exactly ${exact(M2.sqYd)} m²`, 'About 0.84 m²'], [
      `Quick rule: 1 m² is about ${fx(q(1).div(M2.sqYd), 2)} sq yd, about a fifth more.`,
      '9 square feet. Carpet and turf were sold by the square yard.',
    ], ['sq yd', 'yd²']),
    e('acre', 'Acre', [`Exactly ${exact(M2.acre)} m²`, `About ${fx(M2.acre.div(M2.ha), 2)} hectares`], [
      `Quick rule: 1 hectare is about ${fx(M2.ha.div(M2.acre), 1)} acres, so 5 acres is about 2 hectares.`,
      `4,840 square yards, or 43,560 square feet. A square acre is about ${fx(Math.sqrt(M2.acre.num()), 1)} m (${fx(Math.sqrt(4840), 1)} yards) each side.`,
      'Farms and land in the UK and US are still often measured in acres.',
    ], ['ac']),
    e('hectare', 'Hectare (ha)', [`Exactly 10,000 m²`, `About ${fx(M2.ha.div(M2.acre), 3)} acres`], [
      'A square 100 m each way. 100 hectares make 1 km².',
      'Quick rule: hectares × 2.5 for acres, near enough.',
    ], ['ha']),
    e('square-metre', 'Square metre (m²)', [`About ${fx(q(1).div(M2.sqFt), 2)} square feet`, `About ${fx(q(1).div(M2.sqYd), 2)} square yards`], [
      'A room 4 m by 5 m is 20 m², about 215 sq ft.',
    ], ['m²', 'sq m']),
    e('square-mile', 'Square mile (sq mi)', [`Exactly ${exact(M2.sqMile.div(1000000))} km²`, 'About 2.6 km², or 259 hectares'], [
      `640 acres. 1 km² is about ${fx(q(1000000).div(M2.sqMile), 3)} square miles.`,
      'Quick rule: square miles × 2.6 for square kilometres.',
    ], ['sq mi', 'mi²']),
    e('football-pitch', 'A football pitch, for scale', [
      `105 m × 68 m = ${fx(q(105 * 68), 0)} m²`,
      `About ${fx(q(105 * 68).div(M2.ha), 2)} hectares, or ${fx(q(105 * 68).div(M2.acre), 2)} acres`,
    ], [
      '105 m by 68 m is the size used at many top grounds. The Laws of the Game allow a range, so a local pitch may be smaller.',
      'So a hectare is about 1.4 pitches, and an acre is a little over half of one.',
    ], ['Football field', 'Soccer pitch']),
  ],
};

const kgSteps = [50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 110];
const mass = {
  id: 'weight',
  title: 'Weight and mass',
  entries: [
    e('ounce', 'Ounce (oz)', [`Exactly ${exact(g(KG.oz))} g`, 'About 28 g'], [
      'Quick rule: 1 oz is about 30 g for rough work, and 100 g is about 3½ oz.',
      `16 ounces make a pound. This is the everyday (avoirdupois) ounce, the same in the UK and US. Gold and silver use the heavier troy ounce.`,
    ], ['oz']),
    e('pound', 'Pound (lb)', [`Exactly ${exact(KG.lb)} kg`, 'About 0.45 kg, or 454 g'], [
      `Quick rule: 1 kg is about 2.2 lb. Double the kilograms and add a tenth: 50 kg ≈ 100 + 10 = 110 lb (it's ${fx(q(50).div(KG.lb), 1)}).`,
      '16 ounces. The same in the UK and the US. The pound is defined from the kilogram, by an agreement of 1959.',
    ], ['lb', 'lbs']),
    e('stone', 'Stone (st)', [`Exactly ${exact(KG.st)} kg`, 'About 6.35 kg'], [
      '14 pounds. Used in the UK and Ireland for body weight, as stone and pounds, such as 11 st 4 lb. Not used in the US, where body weight is in pounds only.',
      'Quick rule: stone × 6.35 for kilograms, or kilograms ÷ 6.35 for stone. Roughly, 1 st is about 6⅓ kg.',
    ], ['st']),
    e('body-weight-stone', 'Body weight: stone and pounds in kilograms', [
      'Stone × 14 + pounds = pounds; × 0.4536 = kilograms',
      `11 st 4 lb = 158 lb = ${fx(KG.lb.mul(158), 1)} kg`,
    ], [
      'Each line is rounded to the nearest 0.1 kg. 1 lb is about 0.45 kg, so add about half a kilogram per pound.',
      steps([7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18].map((s) => `${s} st = ${s * 14} lb = ${fx(KG.st.mul(s), 1, true)} kg`)),
    ], ['Weight in kg', 'Stone to kg']),
    e('body-weight-kg', 'Body weight: kilograms in stone and pounds', [
      'Kilograms ÷ 0.4536 = pounds; ÷ 14 = stone, with pounds left over',
      `70 kg = ${fx(q(70).div(KG.lb), 0)} lb = ${stonePounds(70)}`,
    ], [
      'Each line is rounded to the nearest pound.',
      steps(kgSteps.map((k) => `${k} kg = ${stonePounds(k)} (${fx(q(k).div(KG.lb), 0)} lb)`)),
    ], ['Weight in stone', 'kg to stone']),
    e('hundredweight', 'Hundredweight (cwt): UK and US differ', [
      `UK (long): 112 lb, ${fx(KG.ukCwt, 2)} kg`,
      `US (short): 100 lb, ${fx(KG.usCwt, 2)} kg`,
    ], [
      'Twenty hundredweight make a ton, in each country, which is why the two tons differ too. Rarely used now in the UK. In the US, livestock and grain are still often priced per hundredweight.',
    ], ['cwt']),
    e('long-ton', 'Ton (UK, long ton)', [`Exactly ${exact(KG.longTon)} kg`, 'About 1.02 tonnes'], [
      '2,240 pounds, or 160 stone. The traditional UK ton.',
      `It's about 1.6% heavier than a tonne, and 12% heavier than a US ton.`,
    ], ['Long ton', 'Imperial ton', 'UK ton']),
    e('short-ton', 'Ton (US, short ton)', [`Exactly ${exact(KG.shortTon)} kg`, 'About 0.91 tonnes'], [
      '2,000 pounds. What "ton" means in the US.',
      'About 9% lighter than a tonne.',
    ], ['Short ton', 'US ton']),
    e('tonne', 'Tonne (t)', [`Exactly 1,000 kg`, `About ${fx(q(1000).div(KG.lb), 1)} lb`], [
      `About ${fx(q(1000).div(KG.longTon), 3)} UK (long) tons, or ${fx(q(1000).div(KG.shortTon), 3)} US (short) tons.`,
      'Also called a metric ton. The UK ton, the US ton and the tonne are all close, so check which one is meant.',
    ], ['t', 'Metric ton']),
    e('gram', 'Gram (g)', [`About ${fx(q('0.001').div(KG.oz), 4)} ounces`], [
      `100 g is about ${fx(q('0.1').div(KG.oz), 1)} oz, and 500 g about ${fx(q('0.5').div(KG.lb), 1)} lb.`,
    ], ['g']),
    e('kilogram', 'Kilogram (kg)', [`About ${fx(q(1).div(KG.lb), 4)} pounds`, 'About 2.2 lb, or 2 lb 3 oz'], [
      'Quick rule: kilograms × 2.2 for pounds. Pounds ÷ 2.2 (or × 0.45) for kilograms.',
      `1,000 grams. 1 kg is ${fx(q(1).div(KG.st), 3)} stone.`,
    ], ['kg', 'Kilo']),
    e('troy-ounce', 'Troy ounce (oz t)', [`Exactly ${exact(g(KG.troyOz))} g`, 'About 31 g'], [
      'Used to weigh and price gold, silver and other precious metals.',
      `About ${fx(KG.troyOz.div(KG.oz).sub(1).mul(100), 0)}% heavier than an everyday ounce.`,
    ], ['oz t', 'ozt']),
  ],
};

const volume = {
  id: 'volume',
  title: 'Volume',
  entries: [
    e('uk-fluid-ounce', 'Fluid ounce (UK)', [`Exactly ${exact(ml(L.ukFlOz))} ml`, 'About 28 ml'], [
      `A twentieth of a UK pint. About ${fx(L.usFlOz.div(L.ukFlOz).sub(1).mul(100), 0)}% smaller than a US fluid ounce.`,
    ], ['UK fl oz', 'Imperial fluid ounce']),
    e('us-fluid-ounce', 'Fluid ounce (US)', [`Exactly ${exact(ml(L.usFlOz))} ml`, 'About 30 ml'], [
      `A sixteenth of a US pint. US drinks cans and bottles are labelled in fluid ounces: 12 US fl oz is ${fx(ml(L.usFlOz.mul(12)), 0)} ml.`,
      'Food labels in the US round it to 30 ml.',
    ], ['US fl oz']),
    e('uk-pint', 'Pint (UK)', [`Exactly ${exact(ml(L.ukPint))} ml`, 'About 568 ml'], [
      '20 UK fluid ounces, an eighth of a UK gallon.',
      `Quick rule: 1 litre is about 1¾ UK pints (${fx(q(1).div(L.ukPint), 2)}).`,
      'Beer and cider on draught, and milk in returnable bottles, are still sold by the pint in the UK.',
      `A UK pint is about ${fx(L.ukPint.div(L.usPint).sub(1).mul(100), 0)}% bigger than a US pint.`,
    ], ['UK pint', 'Imperial pint', 'pt']),
    e('us-pint', 'Pint (US)', [`Exactly ${exact(ml(L.usPint))} ml`, 'About 473 ml'], [
      '16 US fluid ounces, an eighth of a US gallon.',
      `1 litre is about ${fx(q(1).div(L.usPint), 2)} US pints.`,
      `This is the US liquid pint. The US also has a dry pint, about ${fx(ml(L.cuIn.mul('33.6003125')), 0)} ml, for things like berries.`,
    ], ['US pint']),
    e('uk-quart', 'Quart (UK and US)', [
      `UK: exactly ${exact(L.ukQuart)} litres, 2 UK pints`,
      `US: exactly ${exact(L.usQuart)} litres, 2 US pints`,
    ], [
      'A quarter of a gallon in each country. A US quart is a little under a litre, a UK quart a little over.',
    ], ['qt']),
    e('uk-gallon', 'Gallon (UK)', [`Exactly ${exact(L.ukGal)} litres`, 'About 4.5 litres'], [
      '8 UK pints. Defined in litres by UK law.',
      `Quick rule: litres × 0.22 for UK gallons. 50 litres of petrol is about ${fx(q(50).div(L.ukGal), 1)} UK gallons.`,
      `${fx(L.ukGal.div(L.usGal), 3)} US gallons.`,
    ], ['Imperial gallon', 'UK gal']),
    e('us-gallon', 'Gallon (US)', [`Exactly ${exact(L.usGal)} litres`, 'About 3.8 litres'], [
      '8 US pints, or 231 cubic inches.',
      `Quick rule: litres × 0.26 for US gallons. A US gallon is ${fx(L.usGal.div(L.ukGal), 3)} UK gallons, about five sixths.`,
      'US petrol (gas) prices are per US gallon.',
    ], ['US gal']),
    e('litre', 'Litre (l)', [
      `About ${fx(q(1).div(L.ukPint), 3)} UK pints, or ${fx(q(1).div(L.usPint), 3)} US pints`,
      `About ${fx(q(1).div(L.ukGal), 3)} UK gallons, or ${fx(q(1).div(L.usGal), 3)} US gallons`,
    ], [
      '1,000 millilitres, or a cube 10 cm each way. 1 ml is 1 cm³.',
      `100 ml is about ${fx(q('0.1').div(L.ukFlOz), 1)} UK fl oz or ${fx(q('0.1').div(L.usFlOz), 1)} US fl oz.`,
    ], ['l', 'L', 'Liter']),
    e('cubic-metre', 'Cubic metre (m³)', [`1,000 litres`, `About ${fx(q(1000).div(L.ukGal), 0)} UK gallons, or ${fx(q(1000).div(L.usGal), 0)} US gallons`], [
      `About ${fx(q(1000).div(L.cuFt), 1)} cubic feet. UK water meters, and newer gas meters, read in cubic metres.`,
      '1 m³ of water weighs about a tonne.',
    ], ['m³', 'cu m']),
    e('cubic-foot', 'Cubic foot (cu ft)', [`Exactly ${exact(L.cuFt)} litres`, 'About 28 litres'], [
      `1,728 cubic inches. In the US, fridges and freezers are measured in cubic feet: 10 cu ft is about ${fx(L.cuFt.mul(10), 0)} litres.`,
    ], ['cu ft', 'ft³']),
    e('cubic-inch', 'Cubic inch (cu in)', [`Exactly ${exact(ml(L.cuIn))} ml (cm³)`, 'About 16 ml'], [
      `Older American engine sizes are in cubic inches: a 350 cu in engine is ${fx(L.cuIn.mul(350), 1)} litres.`,
    ], ['cu in', 'in³', 'CID']),
  ],
};

const tempTable = [-20, -10, 0, 5, 10, 15, 20, 25, 30, 35, 40, 100];
const temperature = {
  id: 'temperature',
  title: 'Temperature',
  entries: [
    e('thermometer', 'Celsius and Fahrenheit side by side', ['Read across: °C on the left, °F on the right'], [
      'Drawn to scale from −40 °C to 110 °C. The red line stops at body temperature, 37 °C.',
    ], ['Thermometer']),
    e('celsius-to-fahrenheit', 'Celsius to Fahrenheit', ['°F = °C × 9 ÷ 5 + 32', '°F = °C × 1.8 + 32'], [
      'Quick rule: double it and add 30. Close between about 0 °C and 20 °C, then too high: 30 °C gives 90, but it\'s 86 °F.',
      `Worked example: 25 °C × 1.8 = 45, + 32 = ${fx(cToF(25), 0)} °F.`,
      steps(tempTable.map((c) => `${group(String(c))} °C = ${fx(cToF(c), 0)} °F`)),
    ], ['°C to °F', 'C to F']),
    e('fahrenheit-to-celsius', 'Fahrenheit to Celsius', ['°C = (°F − 32) × 5 ÷ 9', '°C = (°F − 32) ÷ 1.8'], [
      'Quick rule: take off 30 and halve. 70 °F gives 20; it\'s 21 °C.',
      `Worked example: 98.6 °F − 32 = 66.6, ÷ 1.8 = ${fx(fToC('98.6'), 0)} °C.`,
      steps([0, 32, 50, 60, 70, 80, 90, 100, 212].map((f) => `${f} °F = ${fx(fToC(f), 1)} °C`)),
    ], ['°F to °C', 'F to C']),
    e('water-freezes', 'Water freezes', ['0 °C = 32 °F'], [
      'Fresh water, at sea-level pressure. Road salt lowers the freezing point of water on the road.',
    ], ['Freezing point']),
    e('room-temperature', 'A comfortable room', [`20 °C = ${fx(cToF(20), 0)} °F`], [
      'Typical for a living room, or a mild spring day outside.',
    ]),
    e('hot-day', 'A hot summer day', [`30 °C = ${fx(cToF(30), 0)} °F`], [
      `35 °C is ${fx(cToF(35), 0)} °F. The UK's highest recorded temperature, 40.3 °C in July 2022, is ${fx(cToF('40.3'), 1)} °F.`,
    ]),
    e('body-temperature', 'Body temperature', [`37 °C = ${fx(cToF(37), 1)} °F`], [
      'Normal is about 37 °C, varying a little from person to person and through the day.',
      `A high temperature, or fever, is usually 38 °C (${fx(cToF(38), 1)} °F) or above.`,
    ], ['Normal body temperature']),
    e('water-boils', 'Water boils', ['100 °C = 212 °F'], [
      'At sea-level pressure. It boils at a lower temperature high up, about 90 °C at 3,000 m.',
      '180 °F between freezing and boiling, against 100 °C, which is where 9 ÷ 5 comes from.',
    ], ['Boiling point']),
    e('minus-forty', 'Where the scales meet', ['−40 °C = −40 °F'], [
      'The only temperature that reads the same on both scales.',
    ], ['-40']),
    e('kelvin', 'Kelvin (K)', ['K = °C + 273.15', `Absolute zero: 0 K = −273.15 °C = ${fx(cToF('-273.15'), 2)} °F`], [
      'The SI unit of temperature, used in science. A change of 1 K is the same as 1 °C. It is written without a degree sign: 300 K.',
    ], ['K', 'Absolute zero']),
  ],
};

const speedPressure = {
  id: 'speed-and-pressure',
  title: 'Speed and pressure',
  entries: [
    e('mph', 'Miles per hour (mph)', [`Exactly ${exact(KMH.mph)} km/h`, 'About 1.6 km/h'], [
      'Quick rule: × 8 ÷ 5 for km/h. 50 mph is about 80 km/h.',
      steps([20, 30, 40, 50, 60, 70].map((v) => `${v} mph = ${fx(KMH.mph.mul(v), 0)} km/h`)),
      'Those are the UK\'s common speed limits. UK and US road signs are in mph.',
    ], ['mph', 'mi/h']),
    e('kmh', 'Kilometres per hour (km/h)', [`About ${fx(q(1).div(KMH.mph), 4)} mph`, 'About 5/8 of a mph'], [
      'Quick rule: × 5 ÷ 8 for mph. 100 km/h is about 62 mph.',
      steps([30, 50, 80, 90, 100, 110, 120, 130].map((v) => `${v} km/h = ${fx(q(v).div(KMH.mph), 0)} mph`)),
    ], ['kph', 'km/hr']),
    e('knot', 'Knot (kn)', [`Exactly ${exact(KMH.knot)} km/h`, `About ${fx(KMH.knot.div(KMH.mph), 2)} mph`], [
      'One nautical mile an hour. Used for ships, aircraft and wind at sea.',
      `Quick rule: knots × 1.15 for mph, or roughly double for km/h. 20 knots is ${fx(KMH.knot.mul(20), 0)} km/h, ${fx(KMH.knot.mul(20).div(KMH.mph), 0)} mph.`,
    ], ['kn', 'kt']),
    e('metres-per-second', 'Metres per second (m/s)', ['Exactly 3.6 km/h', `About ${fx(q('3.6').div(KMH.mph), 2)} mph`], [
      `Used in science and for wind speeds. 10 m/s is 36 km/h, ${fx(q(36).div(KMH.mph), 0)} mph.`,
    ], ['m/s']),
    e('psi', 'Pounds per square inch (psi)', [`About ${fx(PA.psi.div(1000), 3)} kPa`, `About ${fx(PA.psi.div(PA.bar), 4)} bar`], [
      `Quick rule: 14.5 psi is about 1 bar, so psi ÷ 14.5 for bar. 1 bar is ${fx(PA.bar.div(PA.psi), 2)} psi.`,
      'The pressure of one pound-force on a square inch. Tyre pressures in the UK and US are often given in psi, sometimes alongside bar.',
    ], ['lbf/in²', 'PSI']),
    e('tyre-pressures', 'Tyre pressures', ['psi ÷ 14.5 = bar', 'psi × 6.9 = kPa'], [
      'Tyre gauges read the pressure above the air around them. Each line is rounded.',
      steps([26, 28, 30, 32, 34, 36, 38, 40, 42, 44].map((p) => `${p} psi = ${fx(PA.psi.mul(p).div(PA.bar), 1, true)} bar = ${fx(PA.psi.mul(p).div(1000), 0)} kPa`)),
      'Use the pressures in your car\'s handbook, or on the label inside the door or fuel flap.',
    ], ['Tire pressures', 'psi to bar']),
    e('bar', 'Bar', [`Exactly 100 kPa`, `About ${fx(PA.bar.div(PA.psi), 2)} psi`], [
      `Close to the air pressure at sea level, which is ${fx(PA.atm.div(PA.bar), 5)} bar. Weather charts use millibars: 1,000 mbar is 1 bar.`,
    ], ['bar']),
    e('kilopascal', 'Kilopascal (kPa)', [`About ${fx(q(1000).div(PA.psi), 3)} psi`, '100 kPa = 1 bar'], [
      'The SI unit is the pascal, one newton on a square metre. 1 hPa (hectopascal) is the same as 1 millibar, the unit on UK weather charts.',
    ], ['kPa', 'Pascal']),
    e('atmosphere', 'Standard atmosphere (atm)', ['Exactly 101.325 kPa', `About ${fx(PA.atm.div(PA.psi), 1)} psi, or ${fx(PA.atm.div(PA.bar), 2)} bar`], [
      `Average air pressure at sea level: 1,013.25 hPa (millibars), or ${fx(PA.atm.div(PA.inHg), 2)} inches of mercury.`,
      'Divers count each 10 m of sea water as about one more atmosphere.',
    ], ['atm']),
    e('inches-of-mercury', 'Inches of mercury (inHg)', [`About ${fx(PA.inHg.div(100), 2)} hPa (millibars)`], [
      `US weather reports and aircraft altimeter settings give air pressure in inches of mercury. Standard sea-level pressure is ${fx(PA.atm.div(PA.inHg), 2)} inHg.`,
    ], ['inHg']),
  ],
};

const mpgRows = [20, 25, 30, 35, 40, 45, 50, 55, 60, 70];
const fuel = {
  id: 'fuel-economy',
  title: 'Fuel economy',
  entries: [
    e('fuel-why', 'Why fuel economy doesn\'t convert simply', [
      'mpg is distance per fuel: higher is better',
      'L/100 km is fuel per distance: lower is better',
    ], [
      'So one is the other turned upside down. You divide a fixed number by the figure, rather than multiply.',
      'UK and US mpg differ too, because their gallons do. The same car gets a higher mpg figure in the UK than in the US.',
      'Saving is in fuel, not miles: going from 20 to 25 mpg saves a gallon every 100 miles, but 50 to 60 mpg saves only a third of a gallon.',
    ], ['mpg vs L/100 km']),
    e('uk-mpg', 'Miles per gallon (UK)', [
      `L/100 km = ${fx(FUEL.uk, 2)} ÷ UK mpg`,
      `UK mpg = US mpg × ${fx(L.ukGal.div(L.usGal), 3)}`,
    ], [
      `Worked example: a car doing 45 mpg (UK) uses ${fx(FUEL.uk, 2)} ÷ 45 = ${fx(FUEL.uk.div(45), 1)} litres per 100 km.`,
      `The same number works the other way: 6 L/100 km is ${fx(FUEL.uk, 2)} ÷ 6 = ${fx(FUEL.uk.div(6), 0)} mpg (UK).`,
      steps(mpgRows.map((m) => `${m} mpg (UK) = ${fx(FUEL.uk.div(m), 1, true)} L/100 km = ${fx(L.usGal.div(L.ukGal).mul(m), 1, true)} mpg (US)`)),
    ], ['UK mpg', 'Imperial mpg']),
    e('us-mpg', 'Miles per gallon (US)', [
      `L/100 km = ${fx(FUEL.us, 2)} ÷ US mpg`,
      `US mpg = UK mpg × ${fx(L.usGal.div(L.ukGal), 3)}`,
    ], [
      `Worked example: a car doing 30 mpg (US) uses ${fx(FUEL.us, 2)} ÷ 30 = ${fx(FUEL.us.div(30), 1)} litres per 100 km, and does ${fx(L.ukGal.div(L.usGal).mul(30), 0)} mpg in UK gallons.`,
      steps(mpgRows.map((m) => `${m} mpg (US) = ${fx(FUEL.us.div(m), 1, true)} L/100 km = ${fx(L.ukGal.div(L.usGal).mul(m), 1, true)} mpg (UK)`)),
    ], ['US mpg']),
    e('litres-per-100km', 'Litres per 100 km (L/100 km)', [
      `UK mpg = ${fx(FUEL.uk, 2)} ÷ L/100 km`,
      `US mpg = ${fx(FUEL.us, 2)} ÷ L/100 km`,
    ], [
      'How most of Europe gives fuel use, and UK official figures give it alongside mpg. Lower is better.',
      steps([4, 5, 6, 7, 8, 10, 12].map((l) => `${l} L/100 km = ${fx(FUEL.uk.div(l), 0)} mpg (UK) = ${fx(FUEL.us.div(l), 0)} mpg (US)`)),
    ], ['l/100km', 'Litres per hundred kilometres']),
    e('km-per-litre', 'Kilometres per litre (km/L)', [`km/L = 100 ÷ L/100 km`, `km/L = UK mpg × ${fx(M.mile.div(1000).div(L.ukGal), 3)}`], [
      `Used in some countries, such as Japan and India. Higher is better, like mpg. 1 km/L is ${fx(L.ukGal.div(M.mile.div(1000)), 2)} mpg (UK) or ${fx(L.usGal.div(M.mile.div(1000)), 2)} mpg (US).`,
    ], ['km/l', 'kmpl']),
  ],
};

const sheet = {
  schemaVersion: 1,
  title: 'Units and Conversions: Metric and Imperial',
  description: 'Everyday imperial, US and metric units of length, area, weight, volume, temperature, speed, pressure and fuel economy: each one\'s exact value, a handy round figure and a quick rule, with UK and US units kept apart.',
  tags: ['metric', 'imperial', 'measurement', 'maths', 'miles', 'stone', 'us customary', 'converter'],
  images: [
    { id: 'ruler-inches-cm', svg: ruler(10), description: 'A ruler marked in inches along the top and centimetres along the bottom, to the same scale', size: 'fill', position: 'centre' },
    { id: 'thermometer-c-f', svg: thermometerVertical(), description: 'A thermometer marked in degrees Celsius on the left and Fahrenheit on the right', size: '260px', position: 'centre' },
  ],
  sections: [length, area, mass, volume, temperature, speedPressure, fuel],
};
// Pictures go first in their entries' answers.
sheet.sections[0].entries[0].answer.unshift({ image: 'ruler-inches-cm' });
sheet.sections[4].entries[0].answer.unshift({ image: 'thermometer-c-f' });

// What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
const preview = [
  'ruler', 'inch', 'mile', 'acre', 'football-pitch', 'pound', 'body-weight-stone', 'uk-pint', 'us-pint',
  'uk-gallon', 'thermometer', 'celsius-to-fahrenheit', 'hot-day', 'mph', 'tyre-pressures', 'uk-mpg',
];

const about = { group: 'Maths', licence: 'CC-BY-4.0', credits: [], preview };

writeFileSync(`${out}sheet.json`, `${JSON.stringify(sheet, null, 2)}\n`);
writeFileSync(`${out}about.json`, `${JSON.stringify(about, null, 2)}\n`);

const entries = sheet.sections.reduce((s, x) => s + x.entries.length, 0);
console.log(`Wrote ${sheet.sections.length} sections, ${entries} entries.`);

const validator = `${root}validate.mjs`;
if (existsSync(validator)) {
  const { execFileSync } = await import('node:child_process');
  execFileSync('node', [validator, `${out}sheet.json`], { stdio: 'inherit' });
}

