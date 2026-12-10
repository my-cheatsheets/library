// Builds the Roman Numerals sheet: sheets/roman-numerals/sheet.json and about.json.
//   node tools/roman-numerals/build.mjs [path to validate.mjs]
// Edit the text here, not the JSON. Every numeral for a number is worked out by toRoman,
// not typed, and all 3,999 are checked both ways first. Numerals typed into the text,
// such as wrong examples, are checked too: see checkText at the end.
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { fromRoman, isStandard, roundTrip, toRoman } from './roman.mjs';
import { clock, vinculum } from './drawings.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '..', '..');
const SHEET_DIR = join(ROOT, 'sheets', 'roman-numerals');

const checked = roundTrip();

const R = toRoman;
// A number with a thousands comma, as the sheet writes them: 1,000 but 999. Years stay as 1984.
const num = (n) => n.toLocaleString('en-GB');

const ids = new Set();
function entry(id, label, answer, detail, alt) {
  if (!/^[a-z0-9][a-z0-9-]{0,39}$/.test(id)) throw new Error(`bad id: ${id}`);
  if (ids.has(id)) throw new Error(`repeated id: ${id}`);
  ids.add(id);
  const en = { id, label };
  if (alt?.length) en.alt = alt;
  en.answer = (Array.isArray(answer) ? answer : [answer]).map((a) => (typeof a === 'string' ? { text: a } : a));
  if (detail) en.detail = (Array.isArray(detail) ? detail : [detail]).map((d) => (typeof d === 'string' ? { text: d } : d));
  return en;
}
const section = (id, title, entries) => ({ id, title, entries });

// A number's entry: the numeral as the answer, and how it's made up as the detail.
function number(prefix, n, note) {
  const detail = [];
  if (note) detail.push(note);
  return entry(`${prefix}-${n}`, num(n), R(n), detail.length ? detail : undefined);
}

// ---------------------------------------------------------------------------------------
// The seven symbols

const symbols = section('symbols', 'The seven symbols', [
  entry('i', 'I', '1'),
  entry('v', 'V', '5'),
  entry('x', 'X', '10'),
  entry('l', 'L', '50'),
  entry('c', 'C', '100', 'Like centum, Latin for a hundred, which helps to remember it. Think of a century.'),
  entry('d', 'D', '500', 'It started as half of an old symbol for 1,000, written CIↃ.'),
  entry('m', 'M', '1,000', 'Like mille, Latin for a thousand. Think of a millennium.'),
  entry('remember-the-order', 'Remembering the order', 'I Value Xylophones Like Cows Dig Milk',
    'The first letters give I, V, X, L, C, D, M, from smallest to largest. Each symbol is 5 or 2 times the one before: 1, 5, 10, 50, 100, 500, 1,000.'),
]);

// ---------------------------------------------------------------------------------------
// The rules, each with a right and a wrong example

const rules = section('rules', 'The rules', [
  entry('largest-first', 'Largest first, then add', 'Write the symbols from largest to smallest, and add them up', [
    `Right: ${R(166)} is 100 + 50 + 10 + 5 + 1 = 166.`,
    `Wrong: IVX for 16. Write ${R(16)}, 10 + 5 + 1. A smaller symbol in front of a larger one means something else: see the next rule.`,
  ]),
  entry('smaller-before-larger', 'Smaller before larger', 'A smaller symbol in front of a larger one is taken away from it', [
    `Right: ${R(4)} is 5 − 1 = 4, and ${R(9)} is 10 − 1 = 9.`,
    `Compare ${R(6)}, 5 + 1 = 6, and ${R(11)}, 10 + 1 = 11.`,
  ], ['Subtractive notation']),
  entry('six-pairs', 'The six subtractive pairs', `${R(4)} 4, ${R(9)} 9, ${R(40)} 40, ${R(90)} 90, ${R(400)} 400, ${R(900)} 900`, [
    'These are the only pairs where a symbol is taken away.',
    `Wrong: IC for 99. Write ${R(99)}, 90 + 9.`,
    `Wrong: IL for 49. Write ${R(49)}, 40 + 9.`,
    `Wrong: IM for 999. Write ${R(999)}, 900 + 90 + 9.`,
  ]),
  entry('which-subtract', 'Which symbols can be taken away?', 'Only I, X and C, and only from the next two symbols up', [
    'I from V and X. X from L and C. C from D and M.',
    `Wrong: XD for 490. Write ${R(490)}, 400 + 90.`,
  ]),
  entry('one-at-a-time', 'One at a time', 'Take away only one symbol, never two', [
    `Right: ${R(8)} for 8.`,
    `Wrong: IIX for 8.`,
    `Wrong: XXC for 80. Write ${R(80)}.`,
  ]),
  entry('three-in-a-row', 'Three in a row at most', "Don't repeat a symbol more than three times", [
    `Right: ${R(3)} for 3, ${R(30)} for 30, ${R(300)} for 300.`,
    `Wrong: XXXX for 40. Write ${R(40)}.`,
    `Wrong: CCCC for 400. Write ${R(400)}.`,
    `IIII for 4 is still common on clock faces. See Oddities.`,
  ]),
  entry('v-l-d-not-repeated', 'V, L and D are never repeated', 'There is a symbol for twice each of them', [
    `Wrong: VV for 10. Write ${R(10)}.`,
    `Wrong: LL for 100. Write ${R(100)}.`,
    `Wrong: DD for 1,000. Write ${R(1000)}.`,
  ]),
  entry('v-l-d-not-subtracted', 'V, L and D are never taken away', 'Only I, X and C go in front of a larger symbol', [
    `Wrong: VX for 5. Write ${R(5)}.`,
    `Wrong: VL for 45. Write ${R(45)}, 40 + 5.`,
    `Wrong: LC for 50. Write ${R(50)}.`,
  ]),
  entry('no-zero', 'Zero', 'There is no symbol for zero', 'You never need one, because there are no columns to keep in place. 105 is just CV, and 2026 is MMXXVI.'),
  entry('biggest-number', 'Biggest number', `${num(3999)}: ${R(3999)}`, [
    `With these rules, 3,999 is the largest number you can write, because M can't be repeated more than three times.`,
    'For bigger numbers, a bar over a numeral multiplies it by 1,000. See Oddities.',
  ]),
]);

// ---------------------------------------------------------------------------------------
// Numbers

const ones = section('one-to-twenty', '1 to 20', Array.from({ length: 20 }, (_, i) => {
  const n = i + 1;
  const notes = {
    4: `5 − 1. On many clock faces, IIII.`,
    9: '10 − 1.',
    14: `10 + (5 − 1).`,
    19: `10 + (10 − 1).`,
  };
  return number('n', n, notes[n]);
}));

const tens = section('tens', 'Tens', Array.from({ length: 9 }, (_, i) => {
  const n = (i + 1) * 10;
  return number('tens', n, { 40: '50 − 10.', 90: '100 − 10.' }[n]);
}));

const hundreds = section('hundreds', 'Hundreds', Array.from({ length: 9 }, (_, i) => {
  const n = (i + 1) * 100;
  return number('hundreds', n, { 400: '500 − 100.', 900: '1,000 − 100.' }[n]);
}));

const thousands = section('thousands', 'Thousands', [
  ...[1000, 2000, 3000].map((n) => number('thousands', n)),
  entry('thousands-3999', num(3999), R(3999), `The largest standard numeral: ${R(3000)} + ${R(900)} + ${R(90)} + ${R(9)}.`),
]);

// ---------------------------------------------------------------------------------------
// Reading and writing long numerals

// The four places of a number, biggest first, leaving out zeros. Thousands can be up to 3,000.
const places = (n) => [Math.floor(n / 1000) * 1000, Math.floor((n % 1000) / 100) * 100, Math.floor((n % 100) / 10) * 10, n % 10].filter((x) => x > 0);
// Years are written without a comma: 1984, not 1,984.
const worked = (n, year = false) => `${places(n).map(R).join(' + ')} = ${places(n).map(num).join(' + ')} = ${year ? n : num(n)}`;

const reading = section('reading-writing', 'Reading and writing long numerals', [
  entry('read-a-numeral', 'Reading a long numeral', {
    steps: [
      'Thousands: each M at the start is 1,000',
      'Hundreds: CM, CD, or a D and up to three Cs',
      'Tens: XC, XL, or an L and up to three Xs',
      'Units: IX, IV, or a V and up to three Is',
      'Add the four parts',
    ],
  }, [
    `${R(1984)}: ${worked(1984, true)}.`,
    `${R(2749)}: ${worked(2749)}.`,
  ]),
  entry('quick-check', 'A quick way to read one', 'Go left to right. Take away a symbol if the next one is larger; otherwise add it', [
    `${R(49)}: X is less than L, so −10 + 50 − 1 + 10 = 49.`,
    `${R(1994)}: 1,000 − 100 + 1,000 − 10 + 100 − 1 + 5 = 1994.`,
  ]),
  entry('write-a-number', 'Writing a number', {
    steps: [
      'Split it into thousands, hundreds, tens and units',
      'Write each part from the tables above',
      'Put them side by side, largest first',
    ],
  }, [
    `2,749 is 2,000 + 700 + 40 + 9: ${places(2749).map(R).join(' + ')} = ${R(2749)}.`,
    `Never take away across places. 99 is ${R(90)} + ${R(9)} = ${R(99)}, not IC.`,
  ]),
  entry('longest', 'The longest numeral', `${num(3888)}: ${R(3888)}, with ${R(3888).length} symbols`, [
    `The longest year so far is 1888: ${R(1888)}, with ${R(1888).length}.`,
  ]),
  entry('every-symbol-once', 'Every symbol once', `1666: ${R(1666)}`,
    'Each of the seven symbols, once, from largest to smallest. The year of the Great Fire of London.'),
]);

// ---------------------------------------------------------------------------------------
// Years

const famous = [
  [1066, 'The Battle of Hastings and the Norman Conquest of England.'],
  [1215, 'Magna Carta is sealed.'],
  [1492, 'Columbus reaches the Americas.'],
  [1588, 'The Spanish Armada.'],
  [1605, 'The Gunpowder Plot.'],
  [1666, 'The Great Fire of London.'],
  [1776, 'The American Declaration of Independence.'],
  [1815, 'The Battle of Waterloo.'],
  [1914, 'The First World War begins.'],
  [1918, 'The First World War ends.'],
  [1939, 'The Second World War begins.'],
  [1945, 'The Second World War ends.'],
  [1966, 'England win the football World Cup.'],
  [1969, 'The first people land on the Moon.'],
  [1984, "The title of George Orwell's novel."],
  [1999, 'The last year of the 1900s, which all start MCM. No year starts that way again until 2900.'],
  [2000, 'The millennium.'],
];
const famousYears = section('famous-years', 'Famous years', famous.map(([y, what]) =>
  entry(`year-${y}`, String(y), R(y), what)));

const decades = [];
for (let start = 1800; start <= 2030; start += 10) {
  const list = Array.from({ length: 10 }, (_, i) => `${start + i}: ${R(start + i)}`).join('\n');
  decades.push(entry(`decade-${start}s`, `${start}s`, `${R(start)} to ${R(start + 9)}`, list));
}
const decadeSection = section('years-by-decade', 'Every year from 1800 to 2039', decades);

// ---------------------------------------------------------------------------------------
// Where you'll see them

const seen = section('where-you-see-them', "Where you'll see them", [
  entry('monarchs-popes', 'Kings, queens and popes', 'The number of the monarch or pope with that name: Henry VIII, Elizabeth II, Charles III', [
    'Say "the": Henry the Eighth, Elizabeth the Second.',
    'Popes too: Pope Leo XIV, elected in 2025, is the fourteenth Pope Leo.',
  ], ['Regnal numbers']),
  entry('film-copyright', 'Film and TV copyright years', 'The year at the end of the credits, such as MCMXCVII for 1997', [
    'Split it after the M: M, then CM for 900, then the rest. See "Every year from 1800 to 2039" for each year.',
  ]),
  entry('super-bowl', 'Super Bowl', `Each game's number, such as Super Bowl ${R(60)} (60), played in 2026`, [
    'Super Bowl 50, in 2016, was the one exception, written with ordinary numbers. The numerals came back the next year.',
  ]),
  entry('olympics', 'Olympic Games', `The number of the Olympiad: Paris 2024 hosted the Games of the ${R(33)} Olympiad (33rd)`, [
    'Olympiads are counted every four years, including those whose Games were cancelled by war, in 1916, 1940 and 1944.',
  ]),
  entry('front-matter', 'Book page numbers', 'Pages before the main text, such as the contents and preface, are numbered i, ii, iii', [
    'The main text then starts again at page 1, so the front pages can be added to without renumbering the book.',
  ]),
  entry('lists', 'Lists and outlines', 'Lower case for items in a list: (i), (ii), (iii), (iv)', [
    'Common in legal documents and exam papers, usually inside a list that uses letters or numbers.',
  ]),
  entry('chapters-acts', 'Chapters, acts and scenes', 'Chapter IX, Act III, Scene ii', [
    'Plays often use capitals for acts and lower case for scenes.',
  ]),
  entry('sequels', 'Sequels and series', 'Rocky IV, Star Wars: Episode IV, Final Fantasy VII, Grand Theft Auto V'),
  entry('buildings', 'Foundation stones and buildings', 'The year built or opened, carved over a door or on a stone', [
    `Usually from the 1700s, 1800s or 1900s. Split it after the M: ${R(1888)} is M + DCCC + LXXX + VIII, 1888.`,
  ]),
  entry('clocks', 'Clocks and watches', 'The hours on a traditional dial, often with IIII for 4. See Oddities'),
  entry('centuries', 'Centuries in French, Spanish and Italian', 'le XXIe siècle, el siglo XXI, il XXI secolo: the 21st century'),
]);

// ---------------------------------------------------------------------------------------
// Oddities

const oddities = section('oddities', 'Oddities', [
  entry('clock-iiii', 'IIII on clock faces', [{ image: 'clock-iiii' }, { text: 'Many clocks show 4 as IIII, but 9 as IX' }], [
    'No one is sure why. The most common explanation is that IIII balances VIII on the other side of the dial.',
    "Not every clock does it. The Great Clock of the Elizabeth Tower in London, whose bell is Big Ben, uses IV.",
  ], ["Watchmaker's four"]),
  entry('romans-iiii', 'Did the Romans write IIII?', 'Often. The rules were only fixed long after the Romans', [
    'The numbered entrances of the Colosseum in Rome use IIII, not IV, and one is XLIIII for 44.',
    'Irregular forms carried on long after. Admiralty Arch in London gives the year 1910 as MDCCCCX, not MCMX.',
  ]),
  entry('vinculum', 'A bar over a numeral', [{ image: 'vinculum' }, { text: 'Multiplies it by 1,000' }], [
    `Shown: V̅ 5,000, X̅ 10,000, I̅V̅ 4,000 and M̅ 1,000,000.`,
    `Mix them with ordinary numerals: X̅V̅${R(200)} is 15,200.`,
  ], ['Vinculum', 'Overline']),
  entry('box', 'A bar and two sides', 'A numeral framed by a bar and two lines down its sides is multiplied by 100,000', [
    'Mainly found in Roman inscriptions, for very large sums.',
  ]),
  entry('apostrophus', 'CIↃ and IↃ', 'Old ways to write 1,000 and 500', [
    'An I between a C and a backwards C was 1,000. Half of it, IↃ, was 500, and became D.',
    'Adding another C and Ↄ on each side multiplied by ten: CCIↃↃ was 10,000.',
  ], ['Apostrophus']),
  entry('final-j', 'A j at the end', 'Old documents often end a numeral with j instead of i: iij for 3, vj for 6', [
    'It made it hard to add another i afterwards. Doctors still wrote it in prescriptions into the early 20th century.',
  ]),
  entry('nulla', 'Writing nothing', 'The Latin word nulla, meaning none, or just N', [
    'There was no symbol for zero. Around 725, Bede, or someone working with him, used N in a table for working out the date of Easter.',
  ]),
  entry('fractions', 'Fractions', 'Romans counted fractions in twelfths, with S for a half', [
    'A dot stood for each twelfth, and S, for semis, for six twelfths.',
  ]),
]);

// ---------------------------------------------------------------------------------------

const sheet = {
  schemaVersion: 1,
  title: 'Roman Numerals',
  description: "The seven symbols and the rules for using them, 1 to 20, the tens, hundreds and thousands, how to read a long numeral, every year from 1800 to 2039, where you'll see them, and oddities such as IIII on clocks and the bar that multiplies by 1,000.",
  tags: ['maths', 'numbers', 'history', 'latin', 'dates'],
  images: [
    { id: 'clock-iiii', svg: clock(), description: 'A clock face with Roman numerals, showing IIII for 4, its hands at four o\'clock', size: '240px', position: 'centre' },
    { id: 'vinculum', svg: vinculum(), description: 'The numerals V, X, IV and M, each with a bar over it', size: '320px', position: 'centre' },
  ],
  sections: [symbols, rules, ones, tens, hundreds, thousands, reading, famousYears, decadeSection, seen, oddities],
};

// What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
const preview = [
  'c', 'd', 'six-pairs', 'three-in-a-row', 'n-4', 'n-9', 'n-14', 'tens-40', 'tens-90', 'hundreds-400',
  'thousands-3999', 'read-a-numeral', 'year-1066', 'year-1666', 'year-1999', 'decade-1980s', 'decade-2020s',
  'super-bowl', 'clocks', 'clock-iiii',
];

const about = { group: 'Maths', licence: 'CC-BY-4.0', credits: [], preview };

// ---------------------------------------------------------------------------------------
// Checks the text: every run of two or more capital numeral letters that stands alone is
// either a standard numeral or one of the known wrong or old forms, and every "N: numeral"
// pair says the right number.

const KNOWN_NONSTANDARD = new Set(['IIII', 'IVX', 'IC', 'IL', 'IM', 'XD', 'IIX', 'XXC', 'XXXX', 'CCCC', 'VV', 'LL',
  'DD', 'VX', 'VL', 'LC', 'XLIIII', 'MDCCCCX', 'CIↃ', 'IↃ', 'CCIↃↃ']);
function checkText() {
  const problems = [];
  const texts = [];
  for (const s of sheet.sections) for (const e of s.entries) {
    texts.push([e.id, e.label]);
    for (const p of [...e.answer, ...(e.detail ?? [])]) {
      if (p.text) texts.push([e.id, p.text]);
      if (p.steps) for (const t of p.steps) texts.push([e.id, t]);
    }
  }
  const words = /(?<![A-Za-z])[IVXLCDMↃ]{2,}(?![A-Za-z])/g;
  for (const [id, text] of texts) {
    for (const [w] of text.matchAll(words)) {
      if (!isStandard(w) && !KNOWN_NONSTANDARD.has(w)) problems.push(`${id}: ${w} isn't a standard numeral`);
    }
    // "1984: MCMLXXXIV" and "MCMXCVII for 1997" style pairs.
    for (const m of text.matchAll(/(?<![\d,])(\d{1,3}(?:,\d{3})?|\d{4}): ([IVXLCDM]+)(?=[.,;)\n]|$)/g)) {
      const value = Number(m[1].replace(',', ''));
      if (fromRoman(m[2]) !== value) problems.push(`${id}: ${m[0]} is wrong`);
    }
    for (const m of text.matchAll(/(?<![A-Za-z\u0305])([IVXLCDM]+) (?:for|is) (\d{1,3}(?:,\d{3})?|\d{4})(?=[.,;)\n]|$)/g)) {
      if (KNOWN_NONSTANDARD.has(m[1]) && text.startsWith('Wrong')) continue;
      if (fromRoman(m[1]) !== Number(m[2].replace(',', '')) && !KNOWN_NONSTANDARD.has(m[1])) problems.push(`${id}: ${m[0]} is wrong`);
    }
  }
  // Number entries: the label's value and the answer agree.
  for (const s of sheet.sections) for (const e of s.entries) {
    const label = Number(e.label.replace(',', ''));
    const answer = e.answer[0].text;
    if (Number.isInteger(label) && answer && /^[IVXLCDM]+$/.test(answer) && fromRoman(answer) !== label)
      problems.push(`${e.id}: ${e.label} isn't ${answer}`);
  }
  return problems;
}
const problems = checkText();
if (problems.length) {
  console.error(problems.join('\n'));
  process.exit(1);
}

const validatorPath = resolve(process.argv[2] ?? join(ROOT, 'validate.mjs'));
const validator = existsSync(validatorPath) ? (await import(pathToFileURL(validatorPath).href)).validate : null;
if (!validator) console.log(`Not validated: no validator at ${validatorPath}`);

const text = JSON.stringify(sheet, null, 2) + '\n';
mkdirSync(SHEET_DIR, { recursive: true });
writeFileSync(join(SHEET_DIR, 'sheet.json'), text);
writeFileSync(join(SHEET_DIR, 'about.json'), JSON.stringify(about, null, 2) + '\n');
let state = '';
if (validator) {
  const result = validator(text);
  state = result.valid ? ' Valid.' : ` Not valid: ${JSON.stringify(result.errors).slice(0, 1500)}`;
  if (!result.valid) process.exitCode = 1;
}
const count = sheet.sections.reduce((sum, s) => sum + s.entries.length, 0);
console.log(`Checked all ${checked} numerals both ways. ${sheet.title}: ${count} entries in ${sheet.sections.length} sections, ${Buffer.byteLength(text)} bytes.${state}`);
