# Units and Conversions: build tools

These scripts make [`sheets/units-and-conversions`](../../sheets/units-and-conversions). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.mjs` | Holds the sheet's text, works out every figure, and writes `sheet.json` and `about.json`. |
| `drawings.mjs` | Draws the ruler and the thermometer as SVG, with a small stroke font for their numbers, because the sheet format doesn't allow SVG text. |

## Changing the text or figures

Needs Node 20 or later.

```bash
node tools/units-and-conversions/build.mjs
node scripts/check.mjs
```

`build.mjs` validates the sheet itself if `validate.mjs` is at the root of the repo.

- **Figures:** each unit is defined from its legal definition, with exact fractions: the 1959 yard (0.9144 m) and pound (0.45359237 kg), the UK gallon (4.54609 litres) and the US gallon (231 cubic inches). Every other figure is worked out from those, and rounded only when it's written. Don't type a converted figure into the text: work it out with `fx()` (rounded) or `exact()` (exact, which stops the build if the value doesn't end as a decimal).
- **Checks:** before writing, it checks a few results against their published exact values, such as the US gallon (3.785411784 litres) and the acre (4,046.8564224 m²), and stops if one differs.
- **IDs:** don't change a published section or entry ID.
