# Roman Numerals: build tools

These scripts make [`sheets/roman-numerals`](../../sheets/roman-numerals). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.mjs` | Holds the sheet's text, and writes `sheet.json` and `about.json`. |
| `roman.mjs` | Converts numbers to numerals and back, and checks all 3,999 both ways. |
| `drawings.mjs` | Draws the clock face and the numerals with a bar over them, letter by letter, since the sheet format has no text in pictures. |

## Changing the text

Needs Node 20 or later.

```bash
node tools/roman-numerals/build.mjs
node scripts/check.mjs
```

`build.mjs` validates the sheet itself if `validate.mjs` is at the root of the repo. Before writing anything it:

- **Checks every numeral from 1 to 3,999:** each is written by `toRoman`, read back by `fromRoman`, which works a different way, and must match the standard pattern. It also checks the pattern allows no other numerals.
- **Writes numbers' numerals for you:** use `R(1984)` in the text, never type `MCMLXXXIV`.
- **Checks the text:** any run of numeral letters must be standard, or listed in `KNOWN_NONSTANDARD`, such as the wrong examples (`IC`) and old forms (`MDCCCCX`). Pairs such as `1984: MCMLXXXIV` and `MCMXCVII for 1997` must agree.

Don't change a published entry's ID.
