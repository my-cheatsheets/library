# Cooking Conversions: build tool

`build.py` makes [`sheets/cooking-conversions`](../../sheets/cooking-conversions). Edit it, not the sheet's JSON, so a rebuild doesn't lose your change.

It holds the sheet's text, and works out every figure that follows from a definition: spoons and cups from the US fluid ounce, pints from the UK and US fluid ounces, grams from the ounce, °C from °F, and the areas of cake tins. If a rounded figure on the sheet is too far from its exact value, it stops with an error.

The cups-to-grams figures come from two sources, written beside each ingredient in `CUPS`: the [King Arthur Baking ingredient weight chart](https://www.kingarthurbaking.com/learn/ingredient-weight-chart) and the portion weights in [USDA FoodData Central](https://fdc.nal.usda.gov/) (SR Legacy). The sheet shows a round figure between them, and both sources in the detail.

## Changing the text or figures

Needs Python 3 only.

```bash
python3 tools/cooking-conversions/build.py
node scripts/check.mjs
```
