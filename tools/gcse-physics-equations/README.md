# GCSE Physics Equations: build tools

These scripts make [`sheets/gcse-physics-equations`](../../sheets/gcse-physics-equations). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.mjs` | Holds the sheet's text, and writes `sheet.json` and `about.json`. |
| `drawings.mjs` | Draws the two motion graphs and the two circuits as SVG. |

## Rebuilding

Needs Node.js 24 or later.

```bash
node tools/gcse-physics-equations/build.mjs
node scripts/check.mjs
```

- **Equations:** each one is written with `equation()`, which lays out its letters and units, the rearranged forms, the example and any notes the same way every time.
- **Tags:** `Learn` and `Given` follow the boards' lists of equations to recall and equations given on the sheet. `Higher only`, `Physics only`, `AQA only`, `Edexcel only` and `Not OCR` are explained in the sheet's first section. If a board changes its lists, check the tags and the notes that mention that board.
- **Drawings:** the sheet format allows no text in an SVG, so the letters on the graphs' axes are drawn as lines, in `LETTERS` in `drawings.mjs`.
