"""Runs every example on the SQL sheet in SQLite, and checks the results the sheet states.

    python3 tools/sql/verify.py           # check, print a summary
    python3 tools/sql/verify.py -v        # also print every example's result

Every code block and every query in an answer is an example. A query that's in both, on one
line in the answer and laid out in a block, runs both ways and counts twice.

Each example runs in a fresh in-memory copy of the sample database (SCHEMA and SETUP in
build.py), with foreign keys on. An example with expect=[...] must return exactly those
rows, in any order. Examples marked run=False, such as SQL Server's TOP, are listed as
skipped: they were checked against each database's documentation instead.

Needs SQLite 3.39 or later (for RIGHT and FULL JOIN), as bundled with Python 3.12 or later.
Exits with 1 if any example fails.
"""
import os, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build

VERBOSE = "-v" in sys.argv


def statements(sql):
    """Splits a script into statements."""
    out, current = [], ""
    for line in sql.splitlines(keepends=True):
        current += line
        if sqlite3.complete_statement(current):
            out.append(current.strip())
            current = ""
    if current.strip():
        out.append(current.strip())
    return out


def run(sql):
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(build.SCHEMA + build.SETUP)
    rows = None
    for statement in statements(sql):
        cursor = db.execute(statement)
        if cursor.description is not None:
            rows = cursor.fetchall()
    db.close()
    return rows


def key(row):
    return tuple((v is None, str(type(v) is str), v if v is not None else 0) for v in row)


def main():
    print(f"SQLite {sqlite3.sqlite_version}")
    ran = skipped = checked = 0
    failures = []
    for section in build.SECTIONS:
        for entry in section["entries"]:
            for code in entry["_code"]:
                if not code.run:
                    skipped += 1
                    continue
                ran += 1
                try:
                    rows = run(code.sql)
                except sqlite3.Error as error:
                    failures.append((entry["id"], code.sql, f"error: {error}"))
                    continue
                if VERBOSE:
                    print(f"\n[{entry['id']}] {code.sql}\n  -> {rows}")
                if code.expect is not None:
                    checked += 1
                    if sorted(rows or [], key=key) != sorted(code.expect, key=key):
                        failures.append((entry["id"], code.sql, f"got {rows}, expected {code.expect}"))
    print(f"Ran {ran} examples ({checked} with their results checked), skipped {skipped}.")
    for entry_id, sql, problem in failures:
        print(f"FAIL [{entry_id}] {sql}\n  {problem}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
