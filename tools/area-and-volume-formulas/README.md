# Area and Volume Formulas: build tools

These scripts make [`sheets/area-and-volume-formulas`](../../sheets/area-and-volume-formulas). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text, and writes `sheet.json` and `about.json`. |
| `drawings.py` | Draws each shape as SVG, with its lengths labelled. |
| `glyphs.py` | The letters for the labels, drawn as strokes, since the sheet format's SVG has no text. |
| `verify.py` | Checks every formula numerically, and recalculates every worked example. |

Needs Python 3 only.

```bash
python3 tools/area-and-volume-formulas/verify.py
python3 tools/area-and-volume-formulas/build.py
node scripts/check.mjs
```

## The drawings

- **Size:** every drawing is 240 wide, shown at `"15em"`, so the labels are the same size on every shape and grow with the reader's text. `IMAGE_SIZE` in `build.py` sets it.
- **Colours:** the backgrounds are transparent, so the colours are mid-tones that read in the light and the dark theme. `STYLES` in `drawings.py` holds them, with two other styles that were considered: `card` (dark lines on a white card) and `grey`. `STYLE` in `build.py` picks one.
- **Labels:** use the same letters as the formula. A digit after a letter is a subscript, so `"d1"` draws d₁. To add a letter, add its strokes to `GLYPHS` in `glyphs.py`.
- **Looking at them:** `python3 tools/area-and-volume-formulas/drawings.py out` writes each drawing to `out/` as an `.svg` file.
