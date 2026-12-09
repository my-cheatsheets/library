---
name: festival-lineup-cheatsheet
description: Build or update a music festival lineup cheat sheet, as a My CheatSheets JSON file, with an entry for every act announced, giving its style, genres, lineup and similar bands. Use when asked to make a lineup sheet for a festival (such as Download, Glastonbury or Bloodstock), to update one after more acts are announced or day splits come out, or on /festival-lineup-cheatsheet.
---

# Festival lineup cheat sheet

Builds `<Festival> <year> Lineup.json`, one entry per act on the bill. It's for getting ready for a festival: who each act is, what they sound like, who's in them, and who else on the bill is like them. It's made once the first acts are announced, then updated as more are announced, and again when the days and stages come out.

**Where the sheet goes:** look for the folder in your memory. If there's none, ask, and save it to memory for next time. A path the user gives for this run wins.

## The sheet

- **Title, description and sheet tags:** in `lineup.json`'s `sheet`. Tags are broad words people search for, such as `music`, `festival`, `metal`.
- **Sections:** until any act has a day, `Headliners`, then the rest by first letter, ignoring accents, case and a leading "The": `0–9, A–C`, `D–G`, `H–L`, `M–P`, `Q–S`, `T–Z`. Once days are announced, one section per day, in `lineup.json`'s `days` order, then `Day to be announced`. Headliners come first in their section, then A–Z.
- **Entries:** **every act the festival names gets one, even when nothing can be found about it.** The label is the name as the festival spells it, such as `blink-182` or `Reclus.É`. The id is the name as a slug, such as `motley-crue`. Ids must never change, as people's copies are updated by id: if the festival changes an act's spelling, set the old id in the band's `id`. An accented name gets its plain spelling as an alternative name (`alt`), such as `Motley Crue`.
- **Answer:** up to five parts, each left out when nothing gives it:
  1. **Status,** text: `Headliner`, the day, the stage, or `Not on the official list yet`, joined with ` · `.
  2. **Where from,** text: `From <origin>, active since <year>`.
  3. **Sounds like,** text: similar artists not on the bill, from Deezer's related artists.
  4. **Also on the bill,** text: up to four acts on the bill like this one. They're acts related to it on Deezer, either way round. If there are none, they're the acts sharing two of its genres, or its only genre.
  5. **Genres,** tags: up to five, lower case, such as `pop punk` and `post-hardcore`. They're the only tags. Everything else is text.

  An act with none of these gets the text `Nothing found about this act yet`.
- **Detail:**
  1. **Style:** a description of their sound and what they're known for, written from the sources. If none were found: `No source found that describes this act's style yet.`
  2. **Lineup:** `Lineup:` then one member a line, with their roles, such as `Mark Hoppus – vocals, bass`. A solo artist has `Solo artist`, or `Band:` and their band where a source gives one. If nothing gives one: `Lineup: not found in any source yet`.
  3. **Former members,** when known.
  4. **Top tracks on Deezer:** up to five, which are a good start for hearing them.
  5. **Sources:** when the act was added to the bill, then a link for each source used.

## The data

In a data folder, `data/` below, with a folder for each festival, such as `data/download-2027/`:

| File | What it holds | Written by |
|---|---|---|
| `lineup.json` | `festival`, `year`, `place`, `dates`, `sheet` (`title`, `file`, `description`, `tags`), `days` (`[]` until known), `sources` (`{ "<key>": { url, read, note } }`), and `bands`: `[{ name, headliner?, day?, stage?, official?, source, announced, searchAs?, id?, alt? }]` | you, from the festival's sources |
| `research.json` | For each band: `wikipedia` (title, url, genres, origin, formed, members with roles, past members, intro), `musicbrainz` (the same, for acts Wikipedia lacks), `deezer` (related artists, top tracks), each `null` when not found | `research.mjs` |
| `overrides.json` | `wikipedia`, `musicbrainz`, `deezer`: `{ "<band>": <page title, MusicBrainz id or Deezer id, or null for none> }`, for matches checked by eye | you |
| `notes.json` | For each band: `style` (required for every act with any source), and when the research is wrong or missing: `genres`, `origin`, `formed`, `members` (`[{ name, roles }]`), `pastMembers`, `similar`, `solo: true`, and `sources` (`["<what>: <url>"]`) for anything not from the research | you |

A note's field wins over the research. Keep the research as fetched, and correct it in `notes.json`, so a refresh doesn't lose the fix.

Git ignores `research.json`, so it stays on the computer it was made on, as it holds Wikipedia's text and Deezer's data, which aren't ours to publish. Where there's none, such as on a new computer, `research.mjs` looks up every act again.

**Where the data folder is:** `${CLAUDE_PLUGIN_DATA}`

- If that's a path, the skill is installed as a plugin. Each update replaces the skill's own folder, so the data is kept in that one instead. Before anything else, run `node <skill>/scripts/data.mjs "<that folder>"`, which copies in the data the skill comes with, leaving any file already there as it is. Add `--data "<that folder>"` to `research.mjs` and `build.mjs`.
- If it's still a variable's name, the skill was copied in, and the data is in its own `data/` folder.

## Sources

**Never take an act, a member, a genre or a fact from memory.** Everything on the sheet comes from a source recorded in the data.

1. **The lineup: the festival's own website** is the list that counts, usually an A–Z artist page. Read it with the `web-fetch` agent and ask for every name exactly as spelled, keeping case, accents and punctuation. The festival's news post names the headliners. Read one or two music news reports of the same announcement too, such as Louder or a festival guide site, to compare:
   - An act a report names but the official list doesn't still gets an entry, with `"official": false` and that report as its `source`. Check the official list again on the next update. When it appears there, set `official` to true and change `source`. Say each one in the report.
   - When a report misspells an act the official list has, keep the official spelling, and note the misspelling in that source's `note`.
   - Write each band's `announced` date, the date the festival announced it, so updates show what's new.
2. **Genres, origin, members and roles:** Wikipedia, through its API, with MusicBrainz for acts Wikipedia doesn't have. `research.mjs` does this.
3. **Similar artists and top tracks:** Deezer's public API, also through `research.mjs`.
4. **Acts with nothing, or too little, from those:** search the web, once or twice an act, for their own site, label, Bandcamp, Metal Archives, or an interview or review. Record what you use in their note's `sources`. An act that still has nothing stays on the sheet with what's known.
5. **Style:** write it in your own words, two to four sentences, from the Wikipedia intro, the genres and the other sources. Say what they sound like, what they're known for, and anything worth knowing before seeing them live, such as a famous album, a reunion or a first UK show. Don't copy sentences from a source, and don't add claims no source makes. Plain text, up to 1,000 characters.

## Steps: a new festival

1. Read the lineup, as in [Sources](#sources), and write `data/<festival id>/lineup.json`. Make the id from the festival and year, such as `download-2027`. Start `overrides.json` as `{ "wikipedia": {}, "musicbrainz": {}, "deezer": {} }`. Set `searchAs` for a name that won't be found as billed, such as `Body Count` for `Body Count ft. Ice-T`.
2. Run the research:

   ```bash
   node <skill>/scripts/research.mjs --festival download-2027
   ```

   It looks up only acts with no research yet. `--refresh` looks them all up again, and `--band "<name>"`, which can repeat, looks up just those. Wikipedia throttles bursts (HTTP 429), so the script spaces its requests out, waits as long as Wikipedia asks, and takes about 20 seconds an act. Run it in the background for a whole lineup. It saves as it goes, so a stopped run can be started again. A Wikipedia page is only found when its title is the act's name, so an act whose page has another title, such as `Grandson (musician)`, needs that title in `overrides.wikipedia`. Exit codes:

   | Code | Meaning |
   |---|---|
   | 0 | Done, and every match is sure or settled in `overrides.json`. |
   | 1 | Nothing more is written, such as for a missing `lineup.json` or an override that doesn't exist. |
   | 2 | Done, but some matches need checking. They're listed under TO CHECK. |

3. **Check the matches.** A Wikipedia page or MusicBrainz artist is taken only when its name is exactly the act's. With two candidates, neither is taken. Deezer takes the act with the most fans of that name, but lists it to check when another has a similar following. For each one listed, and for any act whose research looks wrong, such as genres that don't fit the festival or a Deezer act from the wrong country, decide by eye. Put the right one, or `null` for none, in `overrides.json`, then run it again with `--band` for those acts. Common names, such as `Nasty`, `SPEED`, `Down` or `Basement`, need this most.
4. **Fill the gaps** the research left, as in Sources 4, into `notes.json`.
5. **Write each act's style** into `notes.json`, from its research and notes. Mark solo artists with `"solo": true`.
6. Build, as in [Building](#building).

## Steps: an update

When the festival announces more acts, or the days and stages:

1. Copy the current sheet to your scratchpad, as the previous version.
2. Read the official list again, and compare it with `lineup.json`. Add each new act with its `announced` date. Settle acts marked `official: false`. An act the festival has dropped comes out of `lineup.json`, with its notes. Say so in the report, as the sheet will lose its entry.
3. When days or stages come out, write `days` in order, such as `"Friday 12 June"`, and each band's `day` and `stage`. The sheet then switches to sections by day. Entry ids don't change.
4. Run `research.mjs`, which looks up only the new acts. Check its matches and fill the gaps, then write the new acts' styles, as for a new festival.
5. Build with `--previous` set to the copy, and report the changes.

## Building

```bash
node <skill>/scripts/build.mjs --festival download-2027 --out "<folder>/<sheet.file>" --previous "<the previous sheet>"
```

- `--out <file>` is the sheet to write. Use the file name in `lineup.json`'s `sheet.file`.
- `--previous <sheet>` lists what changed since then: acts added, removed or moved section, and entries changed.
- `--validator <file>` uses a copy of `validate.mjs` already fetched. Otherwise it fetches <https://my-cheatsheets.com/validate.mjs> and checks the sheet with it before writing, so it always follows the format's current rules.

Exit codes: 0 written; 1 nothing written, as the data has a problem, which it names, such as an act with no research; 3 nothing written, as the validator refuses the sheet, listing why. The last good sheet stays.

It prints the count in each section and lists the gaps: acts with no style, genres, lineup or similar artists, those with nothing from any source, and those not on the official list. Fill what you can, then build again.

**Report:**

- the number of acts, and the sections
- what changed since the previous sheet: new acts first
- acts not on the official list, and the source that names them
- the gaps still left, and the matches you decided by eye
- where the sheet is

If `data/` is in a git repository, commit the festival's lineup, notes and overrides, so the next update starts from them. Git ignores `research.json`. Ask before pushing.

## Files

| File | What it does |
|---|---|
| `scripts/research.mjs` | Looks acts up on Wikipedia, MusicBrainz and Deezer, and writes `research.json` |
| `scripts/wiki.mjs` | Reads genres, origin, years and members with their roles from a Wikipedia page's wikitext |
| `scripts/sheet.mjs` | Makes the sections and entries, and finds similar acts on the bill |
| `scripts/build.mjs` | Checks the data, checks the sheet with the validator, and writes and reports the sheet |
| `scripts/diff.mjs` | Lists what changed between two versions of a sheet: `node diff.mjs <old.json> <new.json>` |
| `scripts/data.mjs` | Copies the data the skill comes with into a plugin's data folder |
| `scripts/validator.mjs` | Fetches the website's validator and checks a sheet with it |
| `scripts/*.test.mjs` | Tests: `node --test "<skill>/scripts/*.test.mjs"`. One fetches the validator, or set `VALIDATOR` to a copy. |

## History

**Download Festival 2027** (`data/download-2027/`) was first built on 7 December 2026, from the official A–Z list of 100 acts announced on 12 November 2026. Spiritbox and Wargasm are named by Rock News but weren't on the official list, so they're marked as not official. The overrides hold the matches settled by eye that day, such as Soil (the American band), SPEED (the Australian band), Dogma (the masked "nun" metal band) and Big Ass Truck I.E. (not the Memphis band Big Ass Truck).
