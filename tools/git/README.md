# Git: build tools

These scripts make [`sheets/git`](../../sheets/git). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text, and writes `sheet.json` and `about.json`. |
| `drawings.py` | Draws the four pictures: the merge, fast-forward and rebase commit graphs, and the four places work lives. |
| `verify.py` | Runs the sheet's commands in throwaway repositories, and checks each does what the sheet says. |

## Changing the text

Needs Python 3 only.

```bash
python3 tools/git/build.py
node scripts/check.mjs
```

- **Commands:** each entry's answer is its command, in a part of its own, with no prose mixed in. Sequences are a `steps` part of commands only.
- **Code blocks:** only a detail can hold them (`block` in `build.py`). Every command that has a part of its own in a detail is one. An answer that's a sequence, or 27 characters or longer, is repeated in the detail as a block, to copy. It usually comes first, but where a command can lose work it comes after the warning.
- **Warnings:** an entry that can lose uncommitted work is tagged `discards work`, and one that replaces commits `rewrites history`. Each entry in Undoing things says whether it's safe after pushing.
- **Placeholders:** things to fill in are in `<angle brackets>`, such as `<branch>`.
- **Version:** written for Git 2.56. `git switch` and `git restore` need 2.23 or later.

## Checking the commands

Needs Git and Python 3.

```bash
python3 tools/git/verify.py
```

It works in a temporary folder, with `HOME` pointed there, so `--global` settings never touch your own. A bare repository stands in for the remote. It prints one line per group of checks. The last one reads `sheet.json`, and makes sure that every command in an answer or a code block was among those run, apart from any listed in `NOT_RUN`. It exits with 1 if any fails.

## Changing the drawings

The sheet format's SVG can't hold text, so the drawings have no labels: each entry's note says what the colours mean. `STYLE` in `drawings.py` picks whether a commit graph shows the history before and after (`before-after`, used now) or only after (`after`). `IMAGE_SIZE` and `IMAGE_POSITION` in `build.py` set how they're shown.
