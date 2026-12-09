# SQL: build tools

These scripts make [`sheets/sql`](../../sheets/sql). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text and the sample database, and writes `sheet.json` and `about.json`. |
| `drawings.py` | Draws the join diagrams, in two styles: `rows` (used now) and `venn`. Change `STYLE` in `build.py` to switch. |
| `verify.py` | Runs every example in SQLite, on a fresh copy of the sample database, and checks the results the sheet states. |

## Changing the text

Needs Python 3.12 or later, whose SQLite is new enough for RIGHT and FULL JOIN.

```bash
python3 tools/sql/build.py
python3 tools/sql/verify.py        # add -v to print every result
node scripts/check.mjs
```

- **Examples:** each SQL example is a `C(...)` part holding only SQL, with no prose, so it can become a code block. Add `expect=[...]` to have `verify.py` check the rows it returns.
- **Other databases:** examples SQLite can't run, such as SQL Server's `TOP` or MySQL's upsert, are marked `run=False`. `verify.py` lists them as skipped. They, and the notes on where databases differ, were checked against each database's own documentation.
- **IDs:** don't change a published entry's `id`.
