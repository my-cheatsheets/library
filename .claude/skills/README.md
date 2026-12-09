# Example skills

These [Claude Code](https://claude.com/claude-code) skills show how a personal cheat sheet can be made with Claude Code, then kept up to date now and then: when something changes, or a few times a year. They're examples to learn from and adapt, not part of the library. The sheets they build are their author's own, and aren't published here.

| Skill | What it builds | When it's updated |
|---|---|---|
| [ed-controls-cheatsheet](ed-controls-cheatsheet/SKILL.md) | An Elite Dangerous controls sheet, from the bindings the game is using, on Windows | When the bindings change |
| [pl-squad-numbers-cheatsheet](pl-squad-numbers-cheatsheet/SKILL.md) | Premier League squad numbers, with each player's position, country, date of birth and squad registration | Before each season, and after each transfer window |
| [festival-lineup-cheatsheet](festival-lineup-cheatsheet/SKILL.md) | A music festival's lineup: every act announced, with its style, genres, lineup, similar bands and top tracks | As more acts are announced, and when the days and stages come out |
| [glossary-cheatsheet](glossary-cheatsheet/SKILL.md) | A glossary of acronyms and terms, looked up in the sources you configure, such as a Confluence site or Wikipedia, with one entry per term per source, tagged with the source | Each time a new term is looked up |

## What they show

- **Facts come from sources, never from memory.** The controls come from the game's own files. The football data comes from premierleague.com and its Fantasy Premier League data, and each player records where his came from. The festival lineup comes from the festival's own site, and each act's details from Wikipedia, MusicBrainz and Deezer, with a link to each.
- **A script builds the sheet,** so the same data always gives the same sheet, and an update changes only what it should.
- **The website's validator checks the sheet before it's written.** The scripts fetch it from [my-cheatsheets.com/validate.mjs](https://my-cheatsheets.com/validate.mjs), so they always follow the format's current rules. If the sheet isn't valid, the last good one stays.
- **Decisions made by eye are kept,** such as which listed player a name matches, so the next update starts from them and doesn't ask again.
- **Each update reports what changed** since the last version of the sheet.

## Using them

Copy a skill's folder into `.claude/skills/` in your own project, or into `~/.claude/skills/`, then ask Claude Code for the sheet. Its `SKILL.md` says what it needs and what it does. The scripts need Node.js 24 or later, and the internet for the validator.

Expect to change them. The controls sheet names the buttons of one set of controllers, VKB Gladiator NXT EVO grips and an Xbox controller, in `scripts/names.mjs`. The skills don't say where to write the sheet: Claude Code asks, and remembers the folder.

## The football data

The Premier League skill includes the 2026-27 data it was built from, in `data/`: squad numbers, positions, countries, dates of birth and registration. It was read from premierleague.com and Fantasy Premier League between 3 and 7 December 2026, so it goes out of date with each transfer. You're welcome to use it.

## Licence

The skills, their scripts and their data are under the [MIT licence](../../LICENSES/MIT.txt), like everything else outside `sheets/`.
