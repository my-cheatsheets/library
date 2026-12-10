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

- **Examples:** each SQL example is a `C(...)` part holding only SQL, with no prose. In a detail it becomes a code block, with `title="..."` above it if given. In an answer, which can't have a code block, it's text.
- **Whole queries as answers:** use `Q(...)` with the query laid out over several lines, in lines short enough for a phone. The answer shows it on one line, and the detail starts with it in a code block.
- **Results:** add `expect=[...]` to either to have `verify.py` check the rows it returns. For a `Q(...)`, it runs both layouts.
- **Sample data:** `D(...)` is a code block of rows in columns, which `verify.py` doesn't run.
- **Other databases:** examples SQLite can't run, such as SQL Server's `TOP` or MySQL's upsert, are marked `run=False`. `verify.py` lists them as skipped. They, and the notes on where databases differ, were checked against each database's own documentation.
- **IDs:** don't change a published entry's `id`.
