---
name: pl-squad-numbers-cheatsheet
description: Build or update a Premier League squad numbers cheat sheet, as a My CheatSheets JSON file. Use when asked to rebuild the Premier League sheet for a new season, update it after a transfer window or a transfer, retag players' squad registration, or on /pl-squad-numbers-cheatsheet.
---

# Premier League squad numbers cheat sheet

Builds `Premier League Squad Numbers.json`. It's for watching Premier League games, so it has only the players who can play in one: those registered in their club's named squad or under-21 list, with a squad number. It has no academy players who aren't registered. It's rebuilt before each season and updated after each transfer window.

**Where the sheet goes:** the build needs an output folder. Look for it in your memory. If there's none, ask where to put the sheet, and save the folder to memory for next time.

## The sheet

- **Sheet tags:** `football`, in lower case, in `SHEET_TAGS` in `scripts/sheet.mjs`.
- **Sections:** one per club, in A–Z order ignoring a leading "AFC ", as the Premier League lists them. The id is the club's name as a slug, with `&` as `and`, such as `brighton-and-hove-albion`.
- **Entries:** in number order. The id is `<club id>-<number>` and the label is `"<number>. <name>"`, such as `1. David Raya`. The name is the one the player is known by, not his legal name.
- **Answer:** up to three parts, in this order. A part is left out when no source gives it.
  1. **Country:** text, the country he plays for, as his club page gives it, such as `England`, `Spain` or `Cote d'Ivoire`.
  2. **Date of birth:** text, `Born` then the date as d MMMM yyyy, with the month in full, such as `Born 15 September 1995`.
  3. **Tags,** in this order:
     1. the club's name, such as `Arsenal`
     2. the position: `goalkeeper`, `defender`, `midfielder` or `forward`. A registered player whose club page doesn't list him has no position in the sources, so this tag is left out.
     3. the registration: `PL Squad` if named in his club's squad list of up to 25, or `PL U21` if on its under-21 list. No player is on both lists. Once the lists are published, a player on neither list is left out of the sheet. Before then, every player is in it, with no registration tag.
- **Alternative names** (`alt`) only for a short name people search for, such as "Ben Doak" for Ben Gannon-Doak.

## The data

All in a data folder, `data/` below:

| File | What it holds |
|---|---|
| `<season>/players.json` | `{ season, clubs: { "<club>": { source, players: [{ number, name, position, country, born, source? }] } } }`. `born` is the date of birth as `YYYY-MM-DD`. `position`, `country` and `born` are `null` when no source gives one. The club's `source` is the default for its players. A player found elsewhere has his own `source`. |
| `<season>/lists.json` | The Premier League's squad lists: `{ source, date, notes, clubs: { "<club>": { squad: [...], under21: [...] } } }`, with names as listed, such as `"Raya Martin, David"`. Leave it out until the lists are published. |
| `overrides.json` | Kept from season to season. `match`: `{ "<club>\|<name>": "<listed name>" }`, for matches checked by eye. `noMatch`: `["<club>\|<name>"]`, for players whose only candidate is someone else. `alt`: `{ "<name>": ["<other name>"] }`. `bornMatch`: `{ "<club>|<name>": "<FPL first and second name>" }` and `bornNoMatch`: `["<club>|<name>"]`, the same for dates of birth. |

The club names must be the same in both files, and the same as the Premier League's, such as "Brighton & Hove Albion" and "AFC Bournemouth".

Git ignores the season folders, so they stay on the computer they were made on: premierleague.com's terms don't allow publishing what's read from it, and the dates of birth are personal data. Only `overrides.json` is committed.

**Where the data folder is:** `${CLAUDE_PLUGIN_DATA}`

- If that's a path, the skill is installed as a plugin. Each update replaces the skill's own folder, so the data is kept in that one instead. Before anything else, run `node <skill>/scripts/data.mjs "<that folder>"`, which copies in the data the skill comes with, leaving any file already there as it is. Add `--data "<that folder>"` to `born.mjs` and `build.mjs`.
- If it's still a variable's name, the skill was copied in, and the data is in its own `data/` folder.

## Sources

**Never fill in a name, number, position, country, date of birth or list from memory.** Every player needs a source, so anyone can check where each one came from.

**Use only the Premier League's own pages,** on premierleague.com, and its Fantasy Premier League data for dates of birth. Read each page with the `web-fetch` agent, and ask for the page's own text, not a summary. Clubs' own websites mostly build their squad pages with JavaScript, so the agent gets nothing from them, and they aren't needed.

1. **Squad numbers and names:** the article "All 20 Premier League clubs' squad numbers for <season>". Find it with WebSearch. It's long, so four agents can read five clubs each. It gives no positions.
2. **Positions, countries, and more numbered players:** each club's squad page, `https://www.premierleague.com/en/clubs/<id>/<slug>/squad`. Fetch them **one at a time**, as the site refuses many at once (HTTP 429). Check that each page's heading names the club: a wrong id loads another club's page. Where the page and the article give a player different numbers, use the page, which is kept up to date, and say so in his `source`. Add the page's numbered players that the article leaves out. Each player's country is the name beside his flag, such as "Spain". Match it to the player by club and number, and check the name. A player in the article but not on his club's page has no position or country (`null`). The ids found in 2026:

   | Club | Id | Club | Id |
   |---|---|---|---|
   | AFC Bournemouth | 91 | Hull City | 88 |
   | Arsenal | 3 | Ipswich Town | 40 |
   | Aston Villa | 7 | Leeds United | 2 |
   | Brentford | 94 | Liverpool | 14 |
   | Brighton & Hove Albion | 36 | Manchester City | 43 |
   | Chelsea | 8 | Manchester United | 1 |
   | Coventry City | 9 | Newcastle United | 4 |
   | Crystal Palace | 31 | Nottingham Forest | 17 |
   | Everton | 11 | Sunderland | 56 |
   | Fulham | 54 | Tottenham Hotspur | 6 |

   For a newly promoted club, search for "premierleague.com <club> Squad Information".
3. **Registration:** the article "See all the <season> Premier League squad lists". It comes out after each window closes: early September, and early February for the rest of the season. It's long, so four agents can read five clubs each. Take the names from the page's text, not the fetch agent's summary: in 2026, the summary was wrong about which clubs the page listed. Leave out home-grown markers such as `*`. Where "(Loan)" follows a name:
   - in a named squad, he's on loan **to** the club. Remove "(Loan)" and keep him.
   - in an under-21 list, he's out on loan **from** the club, so he won't play for it. Leave him out of `lists.json`.
4. **Dates of birth:** Fantasy Premier League's data, <https://fantasy.premierleague.com/api/bootstrap-static/>, public JSON with every player in one request. Its players' `code` is their id on premierleague.com. Add the dates with `scripts/born.mjs`, once `players.json` has the season's players:

   ```bash
   node <skill>/scripts/born.mjs --season 2026-27
   ```

   It fetches the data, matches players by club and name, as its `squad_number` was empty in 2026, and writes `born` into `players.json`. `--fpl <file>` reads a copy already fetched. Its exit code says what happened:

   | Code | Meaning |
   |---|---|
   | 0 | The dates are written, and every match is sure or settled in the overrides. |
   | 1 | Nothing is written. Usually a club has no Fantasy Premier League team: add its FPL short name, such as "Wolves", to `FPL_CLUBS` in `born.mjs`. |
   | 2 | The dates are written, but some matches need checking. |

   A match is sure when every word of the name, without accents, is in one of its names. A surname and first initial, such as Ben White for Benjamin White, is a weak match: taken, but listed. Check each by eye, then add it to `overrides.bornMatch` if right, or `overrides.bornNoMatch` if not, and run it again until it exits 0. Players it doesn't have, mostly academy players, get no date (`null`). The player pages on premierleague.com show dates of birth too, but they load them with JavaScript, so the fetch agent can't read them.
5. **Names and countries:** use the article's spelling, without accents, as the sheet always has. Countries too: "Cote d'Ivoire", with a straight apostrophe. For a player only on a club's page, remove the accents from the page's spelling.

## Steps: a new season

Do this before the season starts, once the squad numbers are out, or whenever there's no `players.json` for the season yet, such as on a new computer.

1. Make `data/<season>/`, such as `data/2027-28/`, and write `players.json` from the sources above. Promoted and relegated clubs come with the sources.
2. Add the dates of birth with `born.mjs`, as in [Sources](#sources).
3. Build it, as in [Building](#building). Until the squad lists are published, there's no `lists.json` and no registration tags.
4. When the squad lists come out, in early September, write `lists.json` and build again with `--previous`.

## Steps: after a transfer window

Do this after each window closes, or when you're told of a transfer.

1. Back up the current sheet to your scratchpad.
2. For a window:
   - Write the new lists to `lists.json`, replacing the old ones. Record the new source and date.
   - Find the clubs that changed: compare the old and new lists, and read any transfer news you're pointed to. Fetch new squad numbers for those clubs.
3. For a single transfer you're told of, find a source, such as the club's announcement.
4. Edit `players.json`:
   - A player who joins from another Premier League club moves to his new club, with his new number.
   - A player who leaves the league is removed.
   - A loanee out stays at his club only if the sources still list him there.
   - Give each change its own `source`.
5. Run `born.mjs` again, for the new players' dates of birth.
6. Build with `--previous` set to the backed-up sheet, and report every change in its list.

## Building

1. Run the build, where `<skill>` is this skill's folder:

   ```bash
   node <skill>/scripts/build.mjs --season 2026-27 --out "<output folder>/Premier League Squad Numbers.json" --previous "<the current sheet>"
   ```

   - `--out <file>` is the sheet to write. To try a build out first, point it at your scratchpad.
   - `--previous <sheet>` keeps that sheet's alternative names and lists the changes from it. Point it at a copy, not at the file being written.
   - `--validator <file>` uses a copy of `validate.mjs` already fetched. See below.

   Before writing, it checks the sheet with the website's validator, fetched from <https://my-cheatsheets.com/validate.mjs>, so it always follows the format's current rules. It needs the internet for that.

   It prints each club's counts, any warnings, and what needs checking. Its exit code says what happened:

   | Code | Meaning |
   |---|---|
   | 0 | The sheet is written and valid, and every match is settled. |
   | 1 | Nothing is written. The data has a problem, such as two players with one number, an unknown position or a missing source. The message says what to fix. |
   | 2 | The sheet is written and valid, but some matches need checking. See step 2. |
   | 3 | Nothing is written, as the validator refuses the sheet, such as for a club name over 30 characters as a tag. It lists each problem. The last good sheet stays. Change the data, then build again. |

2. **Matches to check.** The lists give legal names, so the build matches names within each club. It's sure when the first name and surname are both there.
   - **Weak matches** are taken, but listed: one candidate with the surname alone, or a player known by one name. Check each by eye. If it's right, add it to `overrides.match` with the listed name. If it's another player with the same surname, add it to `overrides.noMatch`.
   - **More than one candidate** leaves the player untagged. Choose the right one in `overrides.match`.
   - **One listed player matched to two on the sheet:** fix one of them in the overrides.
   - **A player on neither list** is left out. Usually he's injured, out on loan or not registered, such as Richarlison in 2026. If he's there under another spelling, such as "Loureiro Da Costa, Joao Pedro" for Costinha, add him to `overrides.match`.

   Then build again, until it exits 0.

3. **Look at the warnings:**
   - a club with more than 25 PL Squad players, which can't be right
   - a club with fewer than 18 players, which probably has gaps
   - "Named in a PL squad but not on the sheet": usually a player with no number in the sources, such as a late signing. Look for his number on his club's squad page, but don't guess one.
   - "No position in the sources": registered players missing from their club's page, who are in the sheet without a position tag
   - "No country in the sources" and "No date of birth in the sources": players in the sheet without them
   - overrides not used, which you should tidy up, as they're for players who've gone

4. **Report:**
   - the counts: players, PL Squad, PL U21 and neither
   - the changes from the previous sheet
   - the gaps you filled, and from which sources
   - the matches you decided by eye
   - where the file is, and where the backup is

   Then, if `data/` is in a git repository, commit the overrides, so the next update starts from them. Git ignores the season's data. Ask before pushing.

To compare any two versions of the sheet: `node <skill>/scripts/diff.mjs <old.json> <new.json>`.

## Files

| File | What it does |
|---|---|
| `scripts/build.mjs` | Checks the data, matches the lists, checks the sheet with the validator, and writes and reports the sheet |
| `scripts/match.mjs` | Matches a club's players to its squad lists by name, with the overrides |
| `scripts/sheet.mjs` | Makes the sheet's sections, entries and tags, and reads a sheet back |
| `scripts/born.mjs` | Adds dates of birth to `players.json` from Fantasy Premier League |
| `scripts/diff.mjs` | Lists who joined, left, moved club, or changed number, position, country, date of birth or registration |
| `scripts/data.mjs` | Copies the data the skill comes with into a plugin's data folder |
| `scripts/validator.mjs` | Fetches the website's validator and checks a sheet with it |
| `scripts/*.test.mjs` | Tests: `node --test "<skill>/scripts/*.test.mjs"`. They fetch the validator, so they need the internet. |

## History

The first sheet, for 2026-27, was made in sessions that weren't kept, and had 1,094 players, including unregistered academy players. On 4 December 2026 it was rebuilt from the Premier League's pages alone, with only registered players: 606, of whom 455 are PL Squad and 151 PL U21. The overrides hold the matches checked by eye on 3 and 4 December 2026. Countries were added on 7 December 2026, from the club pages read that day: 607 players have one, and the 21 missing from their club's page have none. Dates of birth were added the same day, from Fantasy Premier League: 572 players have one. In it, "Charly Alcaraz" is Carlos Alcaraz Duran, and six matches needed the surname and first initial.
