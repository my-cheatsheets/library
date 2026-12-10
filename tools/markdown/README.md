# Markdown: build tools

These scripts make [`sheets/markdown`](../../sheets/markdown). Edit `entries.mjs`, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `entries.mjs` | Holds the sheet's text, and for each entry the Markdown to try and what it should give. |
| `build.mjs` | Writes `sheet.json` and `about.json`, then validates the sheet if `validate.mjs` is at the root of the repo. |
| `verify.mjs` | Renders each entry's example with CommonMark and with GitHub, and checks the result. |

## Changing the text

Needs Node 20 or later.

```bash
node tools/markdown/build.mjs
node scripts/check.mjs
```

- **Answers:** an entry gives `code`, what you type, when it fits on one line, or `say`, in words, when it doesn't. `block` is an example to copy, which becomes a code block at the start of the detail. `note` is the rest of the detail, which can have code blocks too. The comment at the top of `entries.mjs` gives the details.
- **Tags:** `tag: 'GFM'` marks GitHub Flavored Markdown's extensions (tables, task lists, strikethrough, bare links), and `tag: 'GitHub'` features of GitHub's site only. An entry with no tag works in CommonMark.

## Checking the examples

```bash
node tools/markdown/verify.mjs          # both
node tools/markdown/verify.mjs cm       # CommonMark only
```

- **CommonMark:** [commonmark.js](https://github.com/commonmark/commonmark.js) 0.31.2, the reference implementation of the spec the sheet follows, run with `npx`.
- **GitHub:** `gh api markdown`, GitHub's own renderer. It needs the [GitHub CLI](https://cli.github.com/), signed in. Mode `markdown` renders as in a `.md` file, and `gfm` as in a comment, where mentions, issue links and alerts work.
- **Not run:** each entry's `check` lists text the output must or mustn't contain. What's rendered must include all the entry's code blocks. Entries with no `check` and no `block` are about the sheet itself, or were checked against GitHub's documentation only.
