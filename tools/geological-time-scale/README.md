# Geological Time Scale: build tools

These scripts make [`sheets/geological-time-scale`](../../sheets/geological-time-scale). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text, works out each unit's length and the year and day scales, and writes `sheet.json` and `about.json`. |
| `units.py` | Every date and colour on the sheet, from the ICS International Chronostratigraphic Chart, and the chart's version. |
| `check_ics.py` | Checks every date, margin and colour in `units.py` against the ICS's published chart data. |
| `drawings.py` | Draws the timeline bars. Run on its own, it writes each one, and the other layouts considered, into `proofs/`, which isn't committed. |
| `glyphs.py` | The bars' letters, drawn as strokes, as the sheet format's SVG has no text. |

Needs Python 3 only.

```bash
python3 tools/geological-time-scale/build.py
node scripts/check.mjs
```

## When the ICS publishes a new chart

The ICS refines its dates now and then, and names each version by year and month, such as v2026/06. Its chart data, under CC BY 4.0, is at [github.com/i-c-stratigraphy/chart](https://github.com/i-c-stratigraphy/chart).

1. Run `python3 tools/geological-time-scale/check_ics.py`. It downloads the current data and lists every figure that has changed.
2. Change those figures in `units.py`, and set `CHART_VERSION` and `CHART_URL` to the new version.
3. Check the text in `build.py` for anything that quotes a changed date, such as the extinctions' entries.
4. Rebuild, and check.

The chart's PDF says which version it is at the top right. Its change log is at [stratigraphy.org/ICSchart](https://stratigraphy.org/ICSchart/ChangeLog2012-2026.txt).
