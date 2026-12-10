# Library sheet PRs to review

All 15 suggestion issues were built as **draft** PRs on 2026-12-09. Each PR's description has the full list of open questions, sources and anything unverified. This is the short version.

Every PR adds a README row. Three add **Maths** to `groups.json` (#37, #38, #40) and two add **History** (#49, #50), so expect small conflict fixes as earlier ones merge.

**How to pick one up:** start here, then read the PR's "For you to decide" section, then open any proof sheet linked below. Each sheet's build script is in its PR under `tools/<sheet-id>/`, so it can be rebuilt after a decision. Branches are named by sheet ID (the Git sheet's branch is `git`), and all are pushed.

**On a new device:** clone `my-cheatsheets/library`, then `git switch <sheet-id> --` for a sheet. The checks need Node 24 or later, and the website's validator, which isn't committed:

```bash
curl -o validate.mjs https://my-cheatsheets.com/validate.mjs
node scripts/check.mjs
```

Edit a sheet's build script in `tools/`, not its `sheet.json`, then rebuild. The proof sheets are private artifacts, so sign in to claude.ai with the same account to see them.

## Priority 1: choose the Markdown implementation

There are two Markdown sheets for issue #21. Choose one before reviewing #44 or anything else Markdown.

- [ ] **Choose between them:**
  - **A. Draft PR #44** (branch `markdown`, pushed): one CommonMark sheet with GitHub-only features marked, as the issue asked. It has `tools/markdown/entries.mjs` and `verify.mjs`. The questions to decide for it are under #44 below.
  - **B. The flavour version** (branch `markdown-flavours`, made 2026-12-09, code blocks added 2026-12-10 in `89e2ae7`). It's pushed to GitHub, but there's no PR for it yet.
- [ ] **What B contains:** it's built the same way as Regular Expressions (PR #34).
  - A combined `sheets/markdown` sheet with 282 entries, each tagged with the flavours it works in. You chose the ten flavours: CommonMark, GitHub, GitLab, Pandoc, Obsidian, Discord, Reddit, Slack, Microsoft Teams and Jira.
  - Ten one-flavour sheets, from `sheets/markdown-commonmark` to `sheets/markdown-jira`, with about 64 entries each. They keep "Not supported" entries and drop the tags.
  - All 11 sheets are written by `tools/markdown/build.mjs`, which also checks that each feature covers all ten flavours. There's a `tools/markdown/README.md` and 11 README rows. All sheets passed `node scripts/check.mjs`.
  - Its sections: Text, Headings, Lists, Links and images, Code, Quotes/lines/boxes, Tables, Mentions/emoji/notes, and Escaping and HTML.
  - Jira's entries give its wiki markup, with a note wherever Jira Cloud's editor takes Markdown instead.
- [ ] **They clash:** both use `sheets/markdown`, `tools/markdown` and the README's Markdown row. Choosing B means closing #44 or replacing its contents, and could bring in #44's `verify.mjs` checks. Choosing A means deleting `markdown-flavours`.
- [x] **Either way, convert to code blocks before approving:** see Code block sheets below. B's multi-line answers, such as fenced blocks and tables, are written on one line with an example in the detail, because answers can't contain line breaks.
- [ ] **If B: what's verified.** Checked against official help pages:
  - **Teams:** `*bold*`, `_italic_`, `~strike~`, `#`–`###` headings and `[text](url)`. It can't be typed on a phone.
  - **Slack:** typed markup needs Preferences, Advanced, Format messages with markup. It covers `*bold*`, `_italic_`, `~strike~`, `>quote` and `[text](url)`, with lists from `* ` or `1. ` and Shift+Enter for a new line.
  - **Jira Cloud's editor:** `**bold**`, `#` headings, `[] ` task items, `---` and `[text](url)`. `**` doesn't nest lists: use Tab instead.
- [ ] **If B: still to check.** Discord, Reddit and Jira wiki markup refused automated fetches, so they're from knowledge. So are GitHub, GitLab, CommonMark, Pandoc and Obsidian. The claims I'm least sure of:
  - Teams: nesting with Tab, and code-snippet languages
  - GitLab: `[!note]` alerts, and `{width=200}` on images
  - Discord: a list starting at 5
  - Reddit: `\|` in a table cell
  - Jira: `*_text_*` and `[!image.png!|url]`
- [ ] **If B: check its code blocks.** None has been tried in a real renderer.
  - Pandoc's grid table with a line break in a cell is the one most worth trying.
  - Examples that showed on flavours where they don't work (code blocks, code languages, tables and collapsible sections) were removed or replaced: check the replacements for Jira and Obsidian.
  - The two-space line break's trailing spaces are invisible, so it relies on its title, "Two spaces".
- [ ] **If B: open a PR.** Its description should follow PR #34's, and it closes #21.
- Note: pushing to main gives "Bypassed rule violations" (it should go through a PR, and "Check the sheets" doesn't run). That's fine for TODO edits.

## Decisions already made

- **Order:** computing sheets were built last, as they're the code block candidates.
- **Groups:** a new **Maths** group (units #11, area and volume #12, Roman numerals #15), **History** (#26, #27) and **Food and drink** (#24). SI units #13 and physics #14 stay in **Science**.
- **Kings and queens (#26)** starts at Æthelstan, 927.
- **All 15 PRs are drafts,** to review and finish off over time.

## Rules for images

Sheets with images should use suitably licensed SVGs, or images traced or drawn for the sheet. Whichever route, check the licence suits the sheet's licence, and credit anything taken from elsewhere in `about.json`. Where there are several good options, prepare a private proof sheet comparing them, link it in the PR, and use the best one in the meantime.

## Code block sheets: convert before approving

These five should use the **code block** feature before their PRs are approved. Decided 2026-12-09: convert before approval, not after. Done 2026-12-10, on both Markdown versions too. Answers stay as text, as code blocks can only go in a detail.

- [x] #44 Markdown: the answer is what you type, including fenced blocks
- [x] #45 Git: commands and multi-line workflows (undo recipes, branching)
- [x] #46 SQL: every entry's answer is an example query
- [x] #47 Vim: key sequences and ex commands, such as `:%s` substitutions
- [x] #48 Python basics: every entry's answer is a short Python snippet
**How it was done,** to undo or change if you disagree:

| Sheet | Commit | Code blocks | Choices made |
|---|---|---|---|
| #44 Markdown | `dabc928` | 41 in 39 entries | No block where it would only repeat a short answer, such as `**bold**`. Example file names and table cells are made up. The colour sample adds `hsl(212, 92%, 45%)`, which GitHub rendered |
| #45 Git | `3887d17` | 65 in 51 entries | Repeats an answer in a block if it's a command of 27 characters or more, or a list of commands. Where a repeated answer can lose work, its block comes after the warning. Fix a merge conflict stays as steps. Move the last commit to a new branch is two numbered blocks, so a failed first one can't lead into `reset --hard`. Connecting to a remote adds `git push -u origin HEAD` |
| #46 SQL | `dc1f077` | 106 in 83 entries | No block for one-clause answers or one-line column definitions. Date entries have one block per database. `UPDATE` and `DELETE` with no `WHERE` stay as prose, so they get no copy button |
| #47 Vim | `752ed7a` | 15 in 12 entries | Only substitutions, `:g` commands, `:help` and vimrc lines. Keys stay as keycaps. Only one title, `~/.vimrc` |
| #48 Python basics | `2298a10` | 101 in 100 entries | Eight blocks gained the answer, with two or three lines of made-up setup. Seven have lines over 80 characters, which scroll |
| `markdown-flavours` | `89e2ae7` | 100 in the combined sheet, 302 in all 11 | No block for pipe in a cell or paragraphs, as one example doesn't suit every flavour sharing the entry |

**The format:** `{ "code": { "text", "title", "caption", "language" } }`, with only `text` required, in a detail and never an answer. Text is up to 2,000 characters and 40 lines, with no blank space at its end. The full spec is `_design/specs/58-code-blocks.md` in `haggisandchips/CheatSheets`.

**Checked:** every branch passes `node scripts/check.mjs`, the five PRs' checks are green, and nothing outside the entries' details changed. Not run: PostgreSQL, MySQL, SQL Server or Oracle for SQL, Neovim for Vim, and any renderer for `markdown-flavours`.

- [ ] Later, as a follow-up PR (not a blocker): consider the code block for the merged Regular Expressions sheets' "code to use them in each language" entries
- [ ] View the code blocks in the app and on the website: nobody has looked at them yet, in any of the sheets
- [ ] Update the PR descriptions of #44–#48: their "Code blocks" sections still say the conversion is to come. Also out of date:
  - #44: "Needs a reviewer's eye" on two-space line breaks and the indented code example, and the intro's description of examples
  - #45: 25 groups of checks is now 27; the `code --wait` setting and `git log -p` are now run; the local branch isn't `sheet-git`
  - #46: the Sources counts are now 149 examples run, 82 with their rows checked and 34 skipped
  - #48: "All pass on both" was true of the commit before the code blocks

## PRs

### [ ] #36 SI units and prefixes (closes #13)
- [ ] Unit names in lowercase (`newton`, `kilo`), unlike the other sheets: keep?
- [ ] Thin-space digit grouping ("86 400"), so searching "86400" won't find it: keep or use commas?
- [ ] Extras beyond the issue: all 15 units used alongside the SI (not 10), and a whole binary prefixes section: keep?
- [ ] Spot-check everyday examples written from memory (bananas in Bq, mSv doses, lux and lumens)
- No images: the BIPM SI logo is CC BY-ND, which the library can't accept

### [ ] #37 Units and conversions (closes #11)
- [ ] **Artifact:** [thermometer and ruler proof sheet](https://claude.ai/artifact/HUtcqfutLMBBAgVNGcHkYt): upright, lying down or Commons thermometer; ruler at 10 cm or 15 cm; or no images
- [ ] Group: Maths (your choice) vs Science (the issue's suggestion)
- [ ] Verify the figures that weren't checked against a source: 105 × 68 m football pitch, water boiling at about 90 °C at 3,000 m, US labels rounding 1 fl oz to 30 ml, UK figures quoting L/100 km
- [ ] NHS, Met Office and BIPM/NIST figures were from memory, not looked up

### [ ] #38 Roman numerals (closes #15)
- [ ] **Artifact:** [clock face proof sheet](https://claude.ai/artifact/YbtyYM3X5MWfNrPKq8HX9N): its own drawing or the 1906 public-domain one
- [ ] Is every year from 1800 to 2039, by decade, the right range?
- [ ] Label entries by numeral as well as by number?
- [ ] Verify facts from memory: Pope Leo XIV, Super Bowl LX, Olympiad numbers, fractions in twelfths, centuries in French/Spanish/Italian
- [ ] The order mnemonic is a common one, not original wording: OK?

### [ ] #39 GCSE physics equations (closes #14)
- [ ] All boards now print every equation in the exam (Ofqual, through 2028): keep, rename or drop the Learn/Given tags?
- [ ] `AQA only`, `Edexcel only`, `Not OCR`: tags or notes?
- [ ] Edexcel was checked against specification Issue 3 only
- [ ] Scope: OCR B (Twenty First Century), WJEC and CCEA not covered: OK?
- Four diagrams drawn by the agent itself, so no proof sheet

### [ ] #40 Area and volume formulas (closes #12)
- [ ] **Artifact:** [drawing style proof sheet](https://claude.ai/artifact/YBBDtLJmPbRrv5KWhnQrLt): three styles, light and dark
- [ ] Drawing size: `15em` centred or `240px`?
- [ ] Title: "Formulas" or "Formulae"?
- [ ] Tags: `perimeter` dropped, `ks3` and `diy` added: OK?
- [ ] View the drawings in the app (the kite's d₂ label sits close to an edge)

### [ ] #41 Windows 11 keyboard shortcuts (closes #22)
- [ ] An added Touchpad section (to match the MacBook sheet): keep?
- [ ] Keys joined with `+` (Microsoft style) vs the MacBook sheet's hyphens
- [ ] Not tried on a real Windows PC; details not found on a Microsoft page are listed in the PR
- [ ] Left out Win+, (peek), Win+Ctrl+S (speech recognition, removed) and HDR: OK?
- [ ] `windows` left out of the tags because it's in the title: OK?

### [ ] #42 Cooking conversions (closes #24)
- [ ] Oats: sources range from 81 to 113 g; the sheet says about 90 g and to weigh them
- [ ] Golden syrup 340 g isn't verified (taken from honey and corn syrup)
- [ ] Caster sugar has only one source
- [ ] Gas marks: 3 is 160 or 170 °C, 9 is 240 or 250 °C, and ¼ and ½ differ by source: pick
- [ ] Rules of thumb, such as old recipes rounding 1 oz to 25 g; tags differ from the issue's

### [ ] #43 Geological time scale (closes #28)
- [ ] **Artifact:** [timeline layout proof sheet](https://claude.ai/artifact/Cg6D9Hf5iXmX9ag8gjCYfF): zoom ladder (now), log bar or linear bar
- [ ] Keep the letters drawn on the bars?
- [ ] Keep the added dinosaur section?
- [ ] Dates at the chart's precision ("66.00") or rounded?
- [ ] Unconfirmed: Panama closing in the Pliocene; flowering plants covering most land by the end of the Cretaceous
- [ ] Ranges that vary between sources: extinction percentages, dinosaur dates
- [ ] View the bars in the app

### [ ] #44 Markdown (closes #21): code block sheet
- [x] Convert to code blocks before approving
- [ ] The two-space line break's trailing spaces are invisible in its code block, so it relies on its title, "With two spaces": OK?
- [ ] GitLab/Obsidian/Slack/Discord support claims not checked against their docs
- [ ] Tag `GitHub` or `GitHub only`? Should `<details>` have a tag?
- [ ] Section title "Extras on GitHub": OK?
- [ ] Extras beyond the issue (maths, colour samples, HTML character codes): keep?
- [ ] First, choose between this and the flavour version: see Priority 1 at the top

### [ ] #45 Git (closes #17): code block sheet
- [x] Convert to code blocks before approving
- [ ] **Artifact:** [diagram proof sheet](https://claude.ai/artifact/FYwhmm6nJHpmwtoeHgbL2n): before → after (now) or after only
- [ ] Keep the "four places" drawing, which has no labels?
- [ ] Title just "Git"?
- [ ] Keep the added "How Git keeps your work" section?

### [ ] #46 SQL (closes #20): code block sheet
- [x] Convert to code blocks before approving
- [ ] **Artifact:** [join diagram proof sheet](https://claude.ai/artifact/R2SLFwaAddE1NhwVNUc4wz): rows style (now) or Venn circles
- [ ] Title "SQL"? Diagram size 8em?
- [ ] Not run in PostgreSQL: 22 dialect-only examples checked against docs only
- [ ] Dialect claims from knowledge: integer division, SQL Server allowing one NULL in a UNIQUE column, no `CREATE TABLE IF NOT EXISTS` in SQL Server
- [ ] An added section on dates and text across databases: keep?

### [ ] #47 Vim (closes #19): code block sheet
- [x] Convert to code blocks before approving (5 entries listed)
- [ ] Notation: one keycap per key with "then" (`c then i then "`) vs one keycap holding `ci"`
- [ ] Counts the bundled `comment` package as stock, though the issue says no plugins: OK?
- [ ] 165 entries: too many?
- [ ] An added `terminal` tag: OK?
- [ ] Unrun: `:cq` cancelling a Git commit (from Git's source)

### [ ] #48 Python basics (closes #23): code block sheet
- [x] Convert to code blocks before approving
- [ ] Run `tools/python-basics/verify.py` on 3.14 and 3.15: since the code block change, it's only been run on 3.12. Its three failures there are differences in 3.12's error wording, and they failed before the change too
- [ ] Two code blocks give a `NameError` if pasted on their own: Indentation and blocks (`x`) and Check for a key (`ages`). Add the missing setup?
- [ ] Says "checked on 3.14 and 3.15": OK? (The Homebrew Pythons it used have since been uninstalled.)
- [ ] Outputs shown as `# value` comments; a loop's output on one line with commas
- [ ] Classes section with only one entry
- [ ] Extras beyond the issue (walrus operator, type hints, scope): keep?
- [ ] Error messages use 3.14/3.15 wording

### [ ] #49 US presidents (closes #27)
- [ ] **Artifact:** [portrait style proof sheet](https://claude.ai/artifact/Wgpr7Lx96haNXSv8K7X6Gy): colour (now), grey or ink; size 6em?
- [ ] **Spot-check about 100 facts about each term that weren't individually verified**
- [ ] "Home state" became state of birth: keep?
- [ ] Era boundaries (Bush senior in the Cold War section)
- [ ] Parties where sources disagree: Washington, J. Q. Adams, Tyler, Andrew Johnson
- [ ] Is the wording on recent presidents balanced?
- [ ] Sheet is about 1.8 MB with the portraits: OK?

### [ ] #50 Kings and queens of England and Britain (closes #26)
- [ ] **Artifact:** [portraits, coats of arms or no images](https://claude.ai/artifact/6bkc9tvwUjBdTTGbPCESPm); the royal arms SVGs checked are all share-alike, which would force CC BY-SA
- [ ] Portrait size; sheet is about 2.5 MB: OK?
- [ ] **Licences:** Charles III's photo may be the Open Parliament Licence rather than OGL; George VI's and Edward VIII's photos aren't confirmed public domain in the UK
- [ ] Saxon and Danish kings share one section: OK?
- [ ] Who counts: Jane and Sweyn in; Matilda, Edgar Ætheling and the Cromwells out
- [ ] Dates that vary between sources (e.g. James II's reign ending 23 vs 11 December 1688)

## Housekeeping
- [ ] After merging, resolve the README and `groups.json` conflicts on the later PRs
