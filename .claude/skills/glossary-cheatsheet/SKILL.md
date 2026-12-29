---
name: glossary-cheatsheet
description: Look up what an acronym, abbreviation or term stands for, in a personal glossary and then in the sources it's configured with, such as a Confluence site or Wikipedia, and save what's found. Keeps a My CheatSheets cheat sheet of the glossary up to date, with one entry per term per source. Use when the user asks what an acronym or term means or stands for ("what is ABC?", "what does XYZ stand for in Confluence?"), asks to add a glossary source, asks about the glossary cheat sheet, or on /glossary-cheatsheet.
---

# Glossary cheat sheet

Keeps a glossary of acronyms and terms, each with what it stands for in each source it was found in. A term can mean different things in different places, and in the same place, so the glossary records the source of every meaning. The cheat sheet has one entry per term per source, tagged with the source.

Everything personal is in a data folder, `data/` below:

| File | What it holds |
|---|---|
| `data/config.json` | Where the cheat sheet goes, its title, its sections, and the sources. `config.example.json` shows every field. |
| `data/glossary.json` | The glossary. Change it only through the script. |
| `data/validate.mjs` | The website's validator, fetched again after a day, or when it refuses the sheet |

**Where the data folder is:** `${CLAUDE_PLUGIN_DATA}`

- If that's a path, the skill is installed as a plugin. Each update replaces the skill's own folder, so the data is kept in that one instead. Add `--data "<that folder>"` to every command.
- If it's still a variable's name, the skill was copied in, and the data is in its own `data/` folder, which git ignores.

All commands are `node <skill>/scripts/glossary.mjs <command>`, where `<skill>` is this skill's folder. They need Node.js 24 or later. The header of `scripts/glossary.mjs` lists every command and exit code.

## First use

1. If there's no `data/config.json`, run `init`. It configures Wikipedia as the only source.
2. **Where the sheet goes:** if `config` says the cheat sheet isn't set, ask the user where to put it, then run `config --cheatsheet "<file or folder>"`. The config remembers it. A folder gets `Glossary.json`. A path the user gives later replaces it the same way. A build keeps the ID of the sheet it writes over, so importing the new sheet on the website or in the app offers to replace the old one. So keep the path, unless the user wants a sheet of its own.
3. Ask which other sources they want, and set them up as in [Sources](#sources).

## Look up a term

The user may name a source ("what's XS in intranet?"). If they don't, every configured source counts.

1. Check the glossary:

       node <skill>/scripts/glossary.mjs lookup "<term>" [--source <name>]

   It shows each entry found, with its source, then a `STATE` line saying which sources have an entry and which don't, and a `NEXT` line saying what to do. Follow it:

   | The user named | The glossary has | Then |
   |---|---|---|
   | a source | an entry from it | Answer from it. Don't search. |
   | a source | no entry from it | Search **that source only**. |
   | no source | entries from every source | Answer from them all. |
   | no source | entries from some sources | Answer from those, and **don't search the others**. |
   | no source | no entry from any source | Search **every** source. |

   If it finds nothing, it lists close spellings in the glossary. Check them for a near match, such as `MOPS` and `MOPs`, before searching.

2. **Search** each source the table says to, in the config's order:

       node <skill>/scripts/glossary.mjs find <source> "<term>"

   With an expansion in mind, check it with `--phrase "<expansion>"`: a high total, with excerpts using it the same way, confirms it. Read a promising result in full with `read <source> <ref>`, using the ref `find` gave. A source with no script (exit code 4) prints its instructions: search it as they say, with your own tools.

3. **Save** every meaning a source confirms, under that source's name:

       node <skill>/scripts/glossary.mjs add "<term>" --source <name> --stands-for "<expansion>" \
         --synopsis "<one or two plain sentences on what it is>" \
         --ref "<where in the source: a page title, and its space>" --url "<its address>" \
         [--context "<where it's used, if that helps>"] [--section <id>]

   Use the term's usual capitalisation (`MOPs`, `SaaS`). A meaning found in one source is saved under that source only, even when you know another would say the same. When the config has sections, pass `--section` for a new term. A term's other entries keep their section if you leave it out.

   Saving rebuilds the cheat sheet, as in [The cheat sheet](#the-cheat-sheet).

4. **Answer** with each meaning, its synopsis and its source. Then say plainly what state each source was in, so the user can fill the gaps:

   - which sources the answer came from the glossary, and which from a search just now
   - which sources have no entry and weren't searched, as the glossary had entries from others, and that they can ask for the term to be looked up there
   - which sources were searched and had nothing

   If the cheat sheet changed, end with a note naming each entry added or changed, and where the sheet is, so the user re-imports it into My CheatSheets. For example: "**Cheat sheet updated:** added XS [wikipedia]. Re-import `<file>` into My CheatSheets."

## Rules

- **Facts only.** Save only a meaning a source states. If the evidence only suggests it, such as a team name that probably matches, don't save it, or save it with the doubt stated in the synopsis ("No page spells out XS itself..."), and tell the user it's unconfirmed.
- **Don't save what you know from memory** as if a source said it. If no source has it, say so, and save nothing. If the user wants general knowledge recorded, that's a source of its own: suggest adding one, such as `general` with instructions to use well-known public facts.
- Keep synopses short: one or two sentences in everyday words. A source's own sentence is fine when it says it well, as the sheet is for personal use.
- Never show a credential, ask for one in the chat, or read one other than through the script.
- To search the glossary by meaning instead of by term: `search "<text>" [--source <name>]`. To see it all: `list [--source <name>]`.
- To correct an entry, `add` it again with the same `--stands-for`, which replaces it, or `remove "<term>" --source <name> [--stands-for "<expansion>"]`.

## Sources

Sources are configured in `data/config.json`, under names the user chooses. `sources/README.md` says how to configure one, how to keep its credential, and how to write a script for a new type of source.

There are two reference types:

- [`confluence`](sources/confluence.md): a Confluence site, with a token kept encrypted. Its setup says how to save the token with PowerShell.
- [`wikipedia`](sources/wikipedia.md): Wikipedia, or another MediaWiki site. No credential.

Any other source can be added with only `instructions`, saying in plain words how Claude should search it, such as a documentation site to read with the `web-fetch` agent or an MCP server's search. A script can be written for it later.

When the user asks to add a source:

1. Ask for its name, where it is (`root`), and, if it needs signing in, how they'd like the credential kept. Never ask for the secret itself.
2. Add it to `data/config.json`. If it needs a credential file, give the user the command from the source's notes, to run in their own terminal.
3. Run `sources`, which checks each source's config and reads its credential, without showing it.

Removing a source from the config doesn't remove its entries. They stay on the sheet, and `lookup` shows them as from a source that isn't configured. To remove them too, use `remove` for each.

## The cheat sheet

It's rebuilt whenever the glossary changes, or by hand with `cheatsheet`. Don't edit it by hand.

- **Entries:** one per term per source. The label is the term. The answer is what it stands for, a part per meaning, up to four, then the source's tag. The detail has each meaning's synopsis, context, and where in the source it's from.
- **Ids** are set when an entry is first saved and never change, as people's copies of the sheet are updated by matching them.
- **Sections:** one per first letter, unless the config lists `sections` (`{ "id", "title" }`), when each entry goes in the section saved with it, and entries with none go in `Other terms`. Move a term with `section "<term>" <id> [--source <name>]`.
- **Title, description and tags:** the config's `sheet`, or `config --title` and `--description`.

Before writing, it checks the sheet with the website's validator, from <https://my-cheatsheets.com/validate.mjs>, so it follows the format's current rules. If the validator refuses it, or can't be fetched the first time, the glossary is still saved, the last good sheet stays, and the exit code is 3: fix what it lists, then run `cheatsheet`. A refusal by the copy kept in `data/` is checked again with one fetched now, as the website's rules may have changed since. If it says it couldn't fetch the validator, the refusal may come from an old copy: run `cheatsheet` when online. It's the same if the sheet it writes over is there but can't be read, so its ID can't be kept: fix the file, or delete it to make a new sheet with a new ID, then run `cheatsheet`. It reports which entries were added, changed or removed.

## Files

| File | What it does |
|---|---|
| `scripts/glossary.mjs` | The commands |
| `scripts/store.mjs` | Looks terms up, saves meanings, and makes the sheet |
| `scripts/credential.mjs` | Reads a source's credential |
| `scripts/validator.mjs` | Fetches the website's validator and checks a sheet with it |
| `scripts/glossary.test.mjs` | Tests: `node --test "<skill>/scripts/*.test.mjs"`. One fetches the validator, or set `VALIDATOR` to a copy. |
| `sources/` | A script and notes for each type of source, and how to add one |
| `config.example.json` | Every config field, with examples |
