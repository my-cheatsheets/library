# Regular Expressions: build tools

These scripts make [`sheets/regular-expressions`](../../sheets/regular-expressions), and the ten one-flavour sheets beside it, such as [`sheets/regular-expressions-python`](../../sheets/regular-expressions-python). Edit them, not the sheets' JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.mjs` | Holds the sheet's text, and writes `sheet.json` and `about.json` for the main sheet and each one-flavour sheet. It also checks that each feature covers all ten flavours. |
| `checks.mjs` | About 440 checks. Each gives a pattern, some text to search, and the match it should find in the flavours it names, or that the pattern is refused. |
| `verify.mjs` | Runs `checks.mjs` against the regex engines on this computer. |

## Changing the text

Needs Node 20 or later.

```bash
node tools/regular-expressions/build.mjs
node scripts/check.mjs
```

`build.mjs` validates the sheet itself if `validate.mjs` is at the root of the repo. It stops if, in any section after the first two, a feature doesn't give exactly one answer for each of the ten flavours.

- **Flavours:** each feature has one entry for each different syntax, tagged with the flavours that use it. Entries that read the same in every flavour carry all ten tags. Write a variant with `f()` and its ID gets the flavour's short name added, such as `lazy-pcre`. Don't change a published ID.
- **Versions:** the versions the sheet describes are listed in the first section. Notes such as "PCRE2 from 10.43" come from PCRE2's ChangeLog and the Perl release notes.
- **One-flavour sheets:** each keeps its flavour's entry for every feature, "Not supported" included, without the tags. Its IDs are the feature's ID, such as `lazy`, without the flavour's short name. The first two sections are written for each sheet: `FLAVOURS` holds each one's name, versions, description and tags.
- **Notes:** a note only talks about the flavours its entry is tagged with. When part of a note applies to only some of a variant's flavours, give the note as `[[flavours, text], …]`, with `'*'` for text they share, and the variant is split into one entry per different note.
- **Not supported:** a flavour without a feature gets an answer of "Not supported", with a note on the nearest thing it has.

## Checking the syntax

```bash
node tools/regular-expressions/verify.mjs              # every engine found
node tools/regular-expressions/verify.mjs js perl      # just these
```

It runs each check on JavaScript (Node), PCRE2 (`grep -P`), Perl, .NET (Windows PowerShell or `pwsh`), and POSIX ERE and BRE (GNU `grep` and `sed`). An engine that isn't installed is skipped. It exits with 1 if any check fails. On Windows, run it from Git Bash, which provides `grep`, `sed` and `perl`.

- **Other flavours:** Python, Java, Ruby, Go and Rust aren't run. Their entries were checked against each language's own documentation.
- **regex101:** [regex101.com](https://regex101.com/)'s quick reference was used as a list of features, to check none was missing. Where it disagreed with a flavour's documentation, the documentation was followed.
- **grep -P:** GNU grep sets some PCRE2 options itself, so a few checks use Perl instead. The notes at the top of `checks.mjs` explain which.
