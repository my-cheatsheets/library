# Kings and Queens of England and Britain: build tools

These scripts make [`sheets/kings-and-queens-of-england`](../../sheets/kings-and-queens-of-england). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text and reign dates, works out each reign's length and the records from the dates, and writes `sheet.json` and `about.json`. |

## Changing the text or dates

Needs Python 3 only.

```bash
python3 tools/kings-and-queens-of-england/build.py
python3 tools/kings-and-queens-of-england/build.py --figures   # every finished reign, longest first, to check the sums
node scripts/check.mjs
```

- **Dates:** each reign's dates are in `build.py`, as (year, month, day). They follow Wikipedia's List of English monarchs and List of British monarchs, which follow the Handbook of British Chronology, and were checked against the years on the Royal Family's website. Keep to one source, so the sheet stays consistent.
- **Before 1752:** dates are Old Style (Julian), as written at the time, with the year starting on 1 January. A reign that crosses the change to the Gregorian calendar, George II's, is counted without the 11 skipped days.
- **Uncertain dates:** where a reign's dates aren't known to the day, such as Sweyn Forkbeard's, the entry gives its own `when` and `length` text, and it's left out of the longest and shortest reigns.
- **Charles III:** his entry gives no length, and he's left out of the longest and shortest reigns, as a reign still going would soon be wrong.
