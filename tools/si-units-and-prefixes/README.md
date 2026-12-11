# SI Units and Prefixes: build tool

`build.py` makes [`sheets/si-units-and-prefixes`](../../sheets/si-units-and-prefixes). It holds the sheet's text, and writes `sheet.json` and `about.json`. Edit it, not the sheet's JSON, so a rebuild doesn't lose your change.

Needs Python 3 only.

```bash
python3 tools/si-units-and-prefixes/build.py
node scripts/check.mjs
```

- **Numbers:** write them with ordinary spaces between groups of three digits, inside `n()`, such as `n("299 792 458")`. It swaps the spaces for narrow no-break spaces, the SI's thin space, and leaves four-digit numbers unsplit.
- **Binary prefixes:** their values, and how much bigger each is than its SI prefix, are worked out by the script.
- **IDs:** keep each entry's `id` when changing its wording, so people's copies update.
