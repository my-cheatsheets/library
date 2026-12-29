# Python Basics: build tools

These scripts make [`sheets/python-basics`](../../sheets/python-basics). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text and examples, and writes `sheet.json` and `about.json`. |
| `verify.py` | Runs every example on the sheet, and checks what each line gives. |
| `runner.py` | Used by `verify.py`: runs the examples inside the Python being checked. |

## Changing the text

Needs Python 3 only.

```bash
python3 tools/python-basics/build.py
python3 tools/python-basics/verify.py
node scripts/check.mjs
```

## Checking the examples

```bash
python3 tools/python-basics/verify.py                    # python3.14 and python3.15, if installed
python3 tools/python-basics/verify.py python3.13         # another Python
python3 tools/python-basics/verify.py --shell            # also the venv and pip commands (macOS or Linux, needs the internet)
```

In `build.py`, a line ending in `#> value` must give that value, or print it, and a line ending in `#@ value` must leave the variable at its start holding it. A line run more than once, as in a loop, gives each value in turn, separated by `, `. An error is written as Python's last line for it, such as `KeyError: 'Bob'`. The sheet shows each as a plain `# value` comment.

On the sheet, each example is a code block in its entry's detail, with its language: `bash` for the Setting up entries' commands, and `python` for the rest. The traceback has a block of its own, titled Output. Code blocks aren't allowed in answers, so those stay as text.

`verify.py` also:
- compiles every answer that's code, adding an empty block to ones such as `def area(width, height):`;
- checks the SyntaxError and IndentationError examples fail with the message the sheet gives;
- runs the traceback example as a script and compares the traceback, with its path as `/home/ada`.

Error messages change between versions. Where a newer Python adds a "Did you mean" hint to a message, `verify.py` accepts it and prints a note, as the sheet shows the message without it. The Windows commands, such as `py` and `.venv\Scripts\activate.bat`, aren't run.
