# Vim: build tools

These scripts make [`sheets/vim`](../../sheets/vim). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.mjs` | Holds the sheet's text, and writes `sheet.json` and `about.json`. It also lists the entries with a code block in their detail. |
| `verify.mjs` | Runs about 160 of the sheet's examples in the Vim on this computer, and checks what each one does to some text, or where it leaves the cursor. |

## Changing the text

Needs Node 20 or later.

```bash
node tools/vim/build.mjs
node scripts/check.mjs
```

`build.mjs` validates the sheet itself if `validate.mjs` is at the root of the repo.

- **Keys** are written as Vim's own help writes them: keys pressed in turn are separated by spaces, and keys pressed together by `+`, as in `'Ctrl+w v'`. Each key becomes a keycap, with `then` between keys pressed in turn. The usual typed form, such as `ci"` or `Ctrl-w v`, is added as an alt name, so search finds it.
- **Code blocks**, such as a whole Ex command or a few vimrc lines, are written with `code()`. They can only go in a detail, so an answer that's an Ex command worth copying is repeated as a code block in its detail.
- **Don't change a published ID.**

## Checking the examples

```bash
node tools/vim/verify.mjs [path to vim]
```

Each check starts Vim with `vim --clean -es`, so no vimrc or plugins, puts some lines in a buffer, runs keys or an Ex command, and compares the result. A few checks, such as answering `:s///c`, need a terminal, and run Vim under `script`. Neovim isn't checked: its differences on the sheet come from its documentation.
