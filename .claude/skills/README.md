# Example skills

These [Claude Code](https://claude.com/claude-code) skills show how a personal cheat sheet can be made with Claude Code, then kept up to date now and then: when something changes, or a few times a year. They're examples to learn from and adapt, not part of the library. The sheets they build are their author's own, and aren't published here.

| Skill | What it builds | Where its facts come from | When it's updated |
|---|---|---|---|
| [ed-controls-cheatsheet](ed-controls-cheatsheet/SKILL.md) | An Elite Dangerous controls sheet, on Windows | The bindings the game is using, from its own files | When the bindings change |
| [pl-squad-numbers-cheatsheet](pl-squad-numbers-cheatsheet/SKILL.md) | Premier League squad numbers, with each player's position, country, date of birth and squad registration | premierleague.com and its Fantasy Premier League data, recorded for each player | Before each season, and after each transfer window |
| [festival-lineup-cheatsheet](festival-lineup-cheatsheet/SKILL.md) | A music festival's lineup: every act announced, with its style, genres, lineup, similar bands and top tracks | The festival's own site for the lineup, then Wikipedia, MusicBrainz and Deezer for each act, with a link to each | As more acts are announced, and when the days and stages come out |
| [glossary-cheatsheet](glossary-cheatsheet/SKILL.md) | A glossary of acronyms and terms, with one entry per term per source, tagged with the source | The sources you configure, such as a Confluence site or Wikipedia, recorded for each meaning | Each time a new term is looked up |

## What they show

- **Facts come from sources, never from memory.** Each skill reads its facts from the sources in the table above, and records where they came from, so they can be checked.
- **A script builds the sheet,** so the same data always gives the same sheet, and an update changes only what it should.
- **The website's validator checks the sheet before it's written.** The scripts fetch it from [my-cheatsheets.com/validate.mjs](https://my-cheatsheets.com/validate.mjs), so they always follow the format's current rules. If the sheet isn't valid, the last good one stays.
- **Decisions made by eye are kept,** such as which listed player a name matches, so the next update starts from them and doesn't ask again.
- **Each update reports what changed** since the last version of the sheet.

## Using them

Each skill is a plugin of its own, in this repository's Claude Code marketplace, so you can install just the one you want. In Claude Code:

```
/plugin marketplace add my-cheatsheets/library
/plugin install glossary-cheatsheet@my-cheatsheets
```

Then ask Claude Code for the sheet. Its `SKILL.md` says what it needs and what it does. The scripts need Node.js 24 or later, and the internet for the validator. The skills don't say where to write the sheet: Claude Code asks, and remembers the folder.

An installed skill keeps its data, such as your glossary, in the plugin's data folder, `~/.claude/plugins/data/<skill>-my-cheatsheets/`, as each update replaces the skill's own folder. Uninstalling it deletes the data too, unless you uninstall with `claude plugin uninstall <skill>@my-cheatsheets --keep-data`.

Claude Code doesn't update the skills from this marketplace by itself, unless you turn that on in `/plugin`, under Marketplaces. To update one yourself, run these, then restart Claude Code:

```
claude plugin marketplace update my-cheatsheets
claude plugin update glossary-cheatsheet@my-cheatsheets
```

### Changing a skill

Expect to change them. The controls sheet names the buttons of one set of controllers, VKB Gladiator NXT EVO grips and an Xbox controller, in `scripts/names.mjs`.

An update replaces an installed skill's folder, and your changes with it, so to change a skill, copy its folder instead, into `.claude/skills/` in your own project or into `~/.claude/skills/`. A copied skill keeps its data in its own `data/` folder.

## The data they come with

The skills come with only the data that's their own: the Premier League skill's overrides, the matches decided by eye, and the festival skill's lineup, notes and overrides for Download 2027. A skill fetches the rest from its sources the first time it runs, and git ignores it, so it stays on your computer:

- **The Premier League's squads and squad lists,** as premierleague.com's terms don't allow publishing them, and the players' dates of birth, which are personal data.
- **The festival research,** which holds Wikipedia's text, under Wikipedia's own licence, and Deezer's data.

## Adding or changing a skill here

Each skill needs an entry in [`.claude-plugin/marketplace.json`](../../.claude-plugin/marketplace.json), like the others. When you change a skill, raise its `version` there, as installed copies are only updated when it goes up: the last number for a fix, such as `1.0.1`, and the middle one for anything new, such as `1.1.0`. `node scripts/skills.mjs --since origin/main` checks both, and so do the checks on a pull request.

## Licence

The skills, their scripts and the data they come with are under the [MIT licence](../../LICENSES/MIT.txt), like everything else outside `sheets/`. The data a skill fetches isn't: it's under its sources' own terms.
