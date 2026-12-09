// Converts between numbers and standard Roman numerals, from 1 to 3,999.

const PARTS = [
  [1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'],
  [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'],
  [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I'],
];
const VALUES = { I: 1, V: 5, X: 10, L: 50, C: 100, D: 500, M: 1000 };
// Standard form: thousands, then hundreds, tens and units, each written on its own.
const STANDARD = /^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$/;

/** The standard numeral for a whole number from 1 to 3,999. */
export function toRoman(n) {
  if (!Number.isInteger(n) || n < 1 || n > 3999) throw new Error(`can't write ${n}`);
  let out = '';
  for (const [value, symbols] of PARTS) {
    while (n >= value) { out += symbols; n -= value; }
  }
  return out;
}

/** Whether a numeral is in standard form. */
export function isStandard(numeral) {
  return numeral !== '' && STANDARD.test(numeral);
}

/**
 * A numeral's value, read a different way from toRoman: a symbol smaller than the one
 * after it is taken away, any other is added. Reads non-standard numerals too, such as IIII.
 */
export function fromRoman(numeral) {
  let total = 0;
  for (let i = 0; i < numeral.length; i++) {
    const value = VALUES[numeral[i]];
    if (value === undefined) throw new Error(`not a numeral: ${numeral}`);
    const next = VALUES[numeral[i + 1]] ?? 0;
    total += value < next ? -value : value;
  }
  return total;
}

/**
 * Checks every number from 1 to 3,999 both ways, and that the standard form allows no
 * other numerals. Throws if anything is wrong; returns how many numbers were checked.
 */
export function roundTrip() {
  const seen = new Set();
  for (let n = 1; n <= 3999; n++) {
    const numeral = toRoman(n);
    if (!isStandard(numeral)) throw new Error(`${n} gave ${numeral}, which isn't standard`);
    if (fromRoman(numeral) !== n) throw new Error(`${n} gave ${numeral}, which reads as ${fromRoman(numeral)}`);
    if (seen.has(numeral)) throw new Error(`${numeral} written twice`);
    seen.add(numeral);
  }
  // Every string the standard pattern accepts must be one of the 3,999.
  const options = (one, five, ten) => ['', one, one + one, one + one + one, one + five, five,
    five + one, five + one + one, five + one + one + one, one + ten];
  for (const m of ['', 'M', 'MM', 'MMM'])
    for (const c of options('C', 'D', 'M'))
      for (const x of options('X', 'L', 'C'))
        for (const i of options('I', 'V', 'X')) {
          const numeral = m + c + x + i;
          if (numeral && !seen.has(numeral)) throw new Error(`${numeral} isn't any number's numeral`);
        }
  return seen.size;
}
