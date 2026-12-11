# Markdown: build tools

`build.mjs` makes [`sheets/markdown`](../../sheets/markdown), and the ten one-flavour sheets beside it, such as [`sheets/markdown-github`](../../sheets/markdown-github). Edit it, not the sheets' JSON, so a rebuild doesn't lose your change.

## Changing the text

Needs Node 20 or later.

```bash
node tools/markdown/build.mjs
node scripts/check.mjs
```

`build.mjs` validates each sheet itself if `validate.mjs` is at the root of the repo. It stops if, in any section after the first two, a feature doesn't give exactly one answer for each of the ten flavours.

- **Flavours:** CommonMark, GitHub, GitLab, Pandoc, Obsidian, Discord, Reddit, Slack, Microsoft Teams and Jira. Each feature has one entry for each different way of writing it, tagged with the flavours that use it. Write a variant with `f()` and its ID gets the flavour's short name added, such as `bold-discord`. Don't change a published ID.
- **Answers:** an answer is what you type, on one line. Where it takes several lines, such as a table, the answer says what goes on each line and the explanation gives an example, in a code block to copy. A one-line answer worth copying gets one too. Give it as the variant's fourth item, made from its lines with `md()`, `html()`, or `wiki()` for Jira, with `titled()` around it to add a title, or as a list of them. It has to be right for every flavour the variant is tagged with.
- **Jira:** Jira's entries give its wiki markup, which isn't Markdown. Where Jira Cloud's editor takes something else as you type, the note says so.
- **One-flavour sheets:** each keeps its flavour's entry for every feature, "Not supported" included, without the tags. Its IDs are the feature's ID, such as `bold`. The first two sections are written for each sheet: `FLAVOURS` holds each one's name, versions, description and tags.
- **Notes:** a note only talks about the flavours its entry is tagged with. When part of a note applies to only some of a variant's flavours, give the note as `[[flavours, text], …]`, with `'*'` for text they share, and the variant is split into one entry per different note.
- **Not supported:** a flavour without a feature gets an answer of "Not supported", with a note on the nearest thing it has.

## Sources

- **CommonMark:** [the spec](https://spec.commonmark.org/0.31.2/).
- **GitHub:** [GitHub Flavored Markdown](https://github.github.com/gfm/) and [writing on GitHub](https://docs.github.com/en/get-started/writing-on-github).
- **GitLab:** [GitLab Flavored Markdown](https://docs.gitlab.com/user/markdown/).
- **Pandoc:** [Pandoc's Markdown](https://pandoc.org/MANUAL.html#pandocs-markdown).
- **Obsidian:** [Obsidian Flavored Markdown](https://help.obsidian.md/obsidian-flavored-markdown).
- **Slack:** [formatting with markup](https://slack.com/help/articles/360039953113-Format-your-messages-in-Slack-with-markup).
- **Microsoft Teams:** [Markdown in Teams](https://support.microsoft.com/en-us/office/use-markdown-formatting-in-microsoft-teams-4d10bd65-55e2-4b2d-a1f3-2bebdcd2c772).
- **Jira Cloud's editor:** [Markdown and keyboard shortcuts](https://support.atlassian.com/jira-software-cloud/docs/markdown-and-keyboard-shortcuts/).
- **Discord, Reddit and Jira wiki markup:** their help pages couldn't be read automatically, so these entries need checking against [Discord's Markdown Text 101](https://support.discord.com/hc/en-us/articles/210298617), [Reddit's formatting guide](https://support.reddithelp.com/hc/en-us/articles/360043033952) and [Jira's text formatting notation](https://jira.atlassian.com/secure/WikiRendererHelpAction.jspa?section=all).
