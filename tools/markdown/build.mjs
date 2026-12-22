// Builds the Markdown sheets: sheets/markdown, and one sheet per flavour beside it,
// such as sheets/markdown-github.
//   node tools/markdown/build.mjs [path to validate.mjs]
// Edit the text here, not the JSON. Checks that every feature covers all ten flavours
// once, then validates each sheet if the validator is there (it defaults to validate.mjs
// in the library's folder).
import { randomUUID } from 'node:crypto';
import { existsSync, mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '..', '..');

const CM = 'CommonMark', GH = 'GitHub', GL = 'GitLab', PD = 'Pandoc', OB = 'Obsidian',
  DC = 'Discord', RD = 'Reddit', SL = 'Slack', TM = 'Microsoft Teams', JR = 'Jira';
const ALL = [CM, GH, GL, PD, OB, DC, RD, SL, TM, JR];
// Flavours that render whole documents, and the three that build on GitHub's tables and lists.
const DOCS = [CM, GH, GL, PD, OB];
const GFM = [GH, GL, OB];
const CHAT = [DC, SL, TM];
const but = (...not) => ALL.filter((t) => !not.includes(t));
const NONE = 'Not supported';
// Each variant's ID is its feature's ID plus the slug of its first flavour.
const SLUG = { [CM]: 'commonmark', [GH]: 'github', [GL]: 'gitlab', [PD]: 'pandoc', [OB]: 'obsidian',
  [DC]: 'discord', [RD]: 'reddit', [SL]: 'slack', [TM]: 'teams', [JR]: 'jira' };

// Examples: code blocks for a variant's explanation, given a line at a time.
const block = (language) => (...lines) => ({ code: { text: lines.join('\n'), ...(language && { language }) } });
const md = block('markdown'), html = block('html'), wiki = block();
// An example with a title, to tell it from another in the same entry.
const titled = (title, { code: { text, ...rest } }) => ({ code: { text, title, ...rest } });

// How to end a line with two spaces, as steps: in an example, nobody could see the spaces.
const twoSpaces = (intro) => [{ text: intro },
  { steps: ['Type the first line.', 'Press the space bar twice.', 'Press Enter.', 'Type the next line.'] }];
const backslash = titled('With a backslash', md('First line\\', 'Second line'));

const ids = new Set();
// The feature each variant belongs to, for the one-flavour sheets' IDs.
const featureOf = new WeakMap();
function entry(id, label, answer, tags, detail, alt) {
  if (!/^[a-z0-9][a-z0-9-]{0,39}$/.test(id)) throw new Error(`bad id: ${id}`);
  if (ids.has(id)) throw new Error(`repeated id: ${id}`);
  ids.add(id);
  const ans = [{ text: answer }];
  if (tags) ans.push({ tags: [...tags].sort((a, b) => ALL.indexOf(a) - ALL.indexOf(b)) });
  const en = { id, label };
  const alts = (alt ?? []).filter((a) => a.toLowerCase() !== label.toLowerCase());
  if (alts.length) en.alt = alts;
  en.answer = ans;
  if (detail) en.detail = Array.isArray(detail) ? detail : [{ text: detail }];
  return en;
}

// Joins text parts that are next to each other into one, as separate paragraphs.
const joinText = (parts) => parts.reduce((out, p) => {
  const last = out.at(-1);
  return p.text && last?.text ? [...out.slice(0, -1), { text: `${last.text}\n\n${p.text}` }] : [...out, p];
}, []);

// A feature: one entry per variant, each with the feature's label, names and explanation.
// A variant is [answer, tags, note, example]. The example is a code block, or a list of
// them, made with md(), html() or wiki() and shown between the explanation and the note. A note that applies to only some of the variant's
// flavours is a list of [flavours, text] pairs, with '*' for text they all share: the
// variant is then split, one entry for each different note, so no note talks about a
// flavour its entry isn't tagged with.
function f(id, label, alt, explain, ...variants) {
  variants = variants.flatMap(([answer, tags, note, example]) => {
    if (!Array.isArray(note)) return [[answer, tags, note, example]];
    for (const [ts] of note) for (const t of ts === '*' ? [] : ts)
      if (!tags.includes(t)) throw new Error(`${id}: a note for ${t}, which the variant doesn't have`);
    const groups = new Map();
    for (const tag of tags) {
      const text = note.filter(([ts]) => ts === '*' || ts.includes(tag)).map(([, x]) => x).join(' ');
      groups.set(text, [...(groups.get(text) ?? []), tag]);
    }
    return [...groups].map(([text, ts]) => [answer, ts, text || undefined, example]);
  });
  return variants.map(([answer, tags, note, example]) => {
    const first = ALL.find((t) => tags.includes(t));
    const en = entry(variants.length === 1 ? id : `${id}-${SLUG[first]}`, label, answer, tags,
      example ? joinText([{ text: explain }, ...[example].flat(), ...(note ? [{ text: note }] : [])])
        : [explain, note].filter(Boolean).join('\n\n'), alt);
    featureOf.set(en, id);
    return en;
  });
}

const sections = [
  { id: 'reading', title: 'Reading this sheet', check: false, entries: [
    entry('flavour-tags', 'Flavour tags', 'Each entry is tagged with every flavour it works in', null,
      'Where flavours differ, there\'s one entry for each way of writing it, all with the same label. Between them they cover all ten flavours, so an entry saying "Not supported" tells you a flavour lacks the feature.'),
    entry('one-flavour', 'Only one flavour', 'Add its name to a search, as in "discord spoiler"', null,
      'The flavour\'s name on its own, such as "obsidian", lists every entry for it.'),
    entry('what-you-type', 'Answers', 'The answer is what you type', null,
      'Where it takes more than one line, such as a code block or a table, the answer says what goes on each line and the detail shows an example.'),
    entry('versions', 'Versions', 'CommonMark 0.31.2. The others as they were in December 2026', null,
      'GitHub follows its GitHub Flavored Markdown spec, which is CommonMark plus tables, task lists, strikethrough and links from bare addresses. Pandoc means its own markdown format, with the extensions it turns on by default.'),
  ] },
  { id: 'flavours', title: 'Which flavour?', check: false, entries: [
    entry('commonmark-apps', 'Stack Overflow, Discourse, markdown-it, commonmark.js', 'CommonMark', [CM],
      'Most of them add a few extras, such as tables. Stack Overflow has had tables since 2020.', ['Stack Overflow', 'Discourse', 'markdown-it']),
    entry('vs-code', 'VS Code\'s Markdown preview', 'CommonMark, plus tables and strikethrough', [CM], 'It uses markdown-it.', ['VS Code']),
    entry('github', 'GitHub: READMEs, issues, pull requests, wikis, gists', 'GitHub Flavored Markdown (GFM)', [GH],
      'Comments get extras that files don\'t, such as @mentions, issue links and a newline being a line break.', ['GFM', 'README']),
    entry('azure-bitbucket', 'Azure DevOps, Bitbucket, Gitea', 'Close to GitHub\'s, with their own extras', [GH],
      'Each differs in the extras, such as mentions, diagrams and maths.', ['Azure DevOps', 'Bitbucket', 'Gitea']),
    entry('gitlab', 'GitLab', 'GitLab Flavored Markdown (GLFM)', [GL], null, ['GLFM']),
    entry('pandoc', 'Pandoc, R Markdown, Quarto', 'Pandoc\'s Markdown', [PD],
      'Pandoc turns Markdown into HTML, Word, PDF and many other formats. R Markdown and Quarto use it underneath.', ['R Markdown', 'Quarto']),
    entry('obsidian', 'Obsidian', 'CommonMark and GitHub\'s extras, plus its own', [OB], null),
    entry('discord', 'Discord', 'Discord\'s own Markdown', [DC]),
    entry('reddit', 'Reddit', 'Reddit\'s own Markdown', [RD],
      'Use it in the Markdown editor. The default rich text editor shows the symbols as typed.'),
    entry('slack', 'Slack', 'Slack\'s own markup', [SL],
      'Type it with Format messages with markup turned on, in Preferences, Advanced. Otherwise use the toolbar. The formatting is applied when you send.'),
    entry('teams', 'Microsoft Teams', 'Teams\' own Markdown', [TM],
      'Formatting shows as you type, and Ctrl+Z undoes it. On a phone, you can see it but not type it.'),
    entry('jira', 'Jira, and Confluence\'s wiki markup', 'Jira wiki markup, which isn\'t Markdown', [JR],
      'Jira Cloud\'s editor turns typed Markdown, such as **bold**, into formatting instead. Where that differs, the Jira entry says so.', ['Confluence', 'Wiki markup']),
    entry('not-covered', 'Not covered', 'Notion, WhatsApp, MultiMarkdown, kramdown, AsciiDoc, reStructuredText'),
  ] },
  { id: 'text', title: 'Text', entries: [
    ...f('paragraph', 'Paragraph', ['New paragraph', 'Blank line'],
      'Starts a new block of text.',
      ['A blank line between paragraphs', [...DOCS, RD, JR]],
      ['Shift+Enter twice', CHAT, 'Enter sends the message.']),
    ...f('line-break', 'Line break inside a paragraph', ['Line break', 'Newline', 'New line', 'Hard line break'],
      'Starts a new line, without the gap that a new paragraph leaves.',
      ['End the line with a \\ or two spaces, then press Enter', [CM, GL, PD], null,
        [{ text: 'Pressing Enter alone isn\'t enough: the two lines are shown as one.' }, backslash,
          ...twoSpaces('Or with two spaces, which you can\'t see, and which some editors remove:')]],
      ['In a comment, press Enter. In a file, end the line with a \\ or two spaces first', [GH], null,
        [{ text: 'In a file, such as a README, pressing Enter alone isn\'t enough: the two lines are shown as one.' }, backslash,
          ...twoSpaces('Or with two spaces, which you can\'t see, and which some editors remove:')]],
      ['Press Enter', [OB], 'If Strict line breaks is turned on, in Settings, Editor, press the space bar twice before Enter.'],
      ['End the line with two spaces, then press Enter', [RD], null,
        twoSpaces('Pressing Enter alone isn\'t enough: the two lines are shown as one. Instead:')],
      ['Shift+Enter', CHAT],
      ['Press Enter, or type \\\\ to force one', [JR]]),
    ...f('bold', 'Bold', ['Strong', 'Strong emphasis', 'Heavy'],
      'Makes text bold.',
      ['**text** or __text__', [CM, GH, GL, PD, OB, RD], '__ only works at the edges of a word.'],
      ['**text**', [DC], '__text__ underlines instead.'],
      ['*text*', [SL, TM]],
      ['*text*', [JR], 'In Jira Cloud\'s editor, type **text**.']),
    ...f('italic', 'Italic', ['Emphasis', 'Italics', 'Slanted'],
      'Makes text italic.',
      ['*text* or _text_', [CM, GH, GL, PD, OB, RD], '_ only works at the edges of a word, so snake_case_name stays as it is.'],
      ['*text* or _text_', [DC]],
      ['_text_', [SL, TM]],
      ['_text_', [JR], 'Jira Cloud\'s editor also takes *text*, which is bold in wiki markup.']),
    ...f('bold-italic', 'Bold and italic', ['Bold italic', 'Strong emphasis'],
      'Both at once.',
      ['***text***', [CM, GH, GL, PD, OB, RD, DC]],
      ['*_text_*', [SL, JR]],
      ['Select the text, then Ctrl+B and Ctrl+I', [TM]]),
    ...f('strikethrough', 'Strikethrough', ['Strike', 'Strikeout', 'Crossed out', 'Deleted text', '~~'],
      'Draws a line through text.',
      ['~~text~~', [GH, GL, PD, OB, RD, DC], [[[GH], 'GitHub also takes ~text~.']]],
      [NONE, [CM], 'Use the HTML <del>text</del>, if the app lets HTML through.'],
      ['~text~', [SL, TM]],
      ['-text-', [JR], 'In Jira Cloud\'s editor, ~~text~~.']),
    ...f('underline', 'Underline', ['Underlined', 'Inserted text', '<ins>', '<u>'],
      'Underlines text. Most Markdown has no syntax for it, since underlined text looks like a link.',
      ['__text__', [DC]],
      ['[text]{.underline}', [PD]],
      ['<ins>text</ins> (HTML)', [GH, GL]],
      ['<u>text</u> (HTML)', [CM, OB], [[[CM], 'If the app lets HTML through.']]],
      ['+text+', [JR], 'In Jira Cloud\'s editor, Ctrl+U.'],
      [NONE, [RD]],
      ['Not in markup: the toolbar\'s Underline button', [SL]],
      ['Not in Markdown: Ctrl+U', [TM]]),
    ...f('highlight', 'Highlight', ['Highlighted', 'Mark', 'Marker pen', '=='],
      'Shows text with a coloured background, like a highlighter pen.',
      ['==text==', [OB]],
      ['[text]{.mark}', [PD]],
      ['<mark>text</mark> (HTML)', [CM, GH, GL], [[[CM], 'If the app lets HTML through.']]],
      [NONE, [DC, RD, SL, TM]],
      [NONE, [JR], 'Colour the text instead: see Colour.']),
    ...f('superscript', 'Superscript', ['Raised text', 'Power', 'Exponent', '^', '<sup>'],
      'Small raised text, as in x².',
      ['^text^', [PD, JR]],
      ['^word, or ^(several words)', [RD]],
      ['<sup>text</sup> (HTML)', [CM, GH, GL, OB], [[[CM], 'If the app lets HTML through.']]],
      [NONE, CHAT, 'Type the character itself, such as ², if there is one.']),
    ...f('subscript', 'Subscript', ['Lowered text', 'Chemical formula', '~', '<sub>'],
      'Small lowered text, as in H₂O.',
      ['~text~', [PD, JR]],
      ['<sub>text</sub> (HTML)', [CM, GH, GL, OB], [[[CM], 'If the app lets HTML through.']]],
      [NONE, [DC, RD, SL, TM], 'Type the character itself, such as ₂, if there is one.']),
    ...f('inline-code', 'Inline code', ['Code', 'Monospace', 'Monospaced', 'Backtick', 'Backticks', 'Code span'],
      'Shows text in a fixed-width font. Nothing inside is formatted.',
      ['`code`', but(JR)],
      ['{{code}}', [JR], 'In Jira Cloud\'s editor, `code`.']),
    ...f('code-backtick', 'Inline code with a backtick in it', ['Backtick', 'Escape backtick', 'Double backticks'],
      'Wrap it in more backticks than it contains. If the code starts or ends with a backtick, put a space inside each end.',
      ['`` a ` b ``', [CM, GH, GL, PD, OB, RD, DC]],
      [NONE, [SL, TM], 'Use a code block instead.'],
      ['{{a ` b}}', [JR], 'A backtick needs nothing special in wiki markup.']),
    ...f('spoiler', 'Spoiler', ['Hidden text', 'Spoiler tag', 'Reveal', '||', '>!'],
      'Hides text until it\'s clicked.',
      ['||text||', [DC], 'A spoiler around a link hides its preview too.'],
      ['>!text!<', [RD]],
      [NONE, [GH, GL], 'A collapsible section can hide it: see Collapsible section.'],
      [NONE, [CM, PD, OB, SL, TM, JR]]),
    ...f('subtext', 'Small text', ['Subtext', 'Small print', 'Fine print', '-#'],
      'Small grey text, for an aside.',
      ['-# text, at the start of a line', [DC], 'Subtext. Put a space after -#.'],
      [NONE, but(DC)]),
    ...f('colour', 'Colour', ['Color', 'Coloured text', 'Text colour', 'Red text'],
      'Text in a colour.',
      ['{color:red}text{color}', [JR], 'A hex code works too: {color:#ff0000}.',
        wiki('{color:red}text{color}')],
      ['[text]{style="color: red"}', [PD], 'In HTML output only.',
        md('[text]{style="color: red"}')],
      ['<span style="color: red">text</span> (HTML)', [CM, OB], [[[CM], 'If the app lets HTML through.']],
        html('<span style="color: red">text</span>')],
      [NONE, [GH, GL], [['*', 'Styles are removed. A colour in backticks, such as `#0969DA`, shows a swatch of it beside the code.'],
        [[GH], 'The swatch is in issues, pull requests and discussions only.']]],
      [NONE, [DC], 'An ```ansi code block can colour text with ANSI escape codes.'],
      [NONE, [RD, SL, TM]]),
  ] },
  { id: 'headings', title: 'Headings', entries: [
    ...f('heading', 'Heading', ['Headings', 'Header', 'Title', 'Hash', '#', 'h1'],
      'A title for a section. Level 1 is the biggest.',
      ['# Heading, ## Heading, and so on to ###### Heading', [CM, GH, GL, PD, OB, RD],
        [['*', 'Put a space after the #s.'], [[PD], 'Pandoc also needs a blank line before the heading.']],
        md('# Level 1', '', '## Level 2', '', '### Level 3', '', '#### Level 4', '', '##### Level 5', '', '###### Level 6')],
      ['# Heading, ## Heading or ### Heading', [DC], 'Three levels only. The space after the #s is needed.',
        md('# Level 1', '## Level 2', '### Level 3')],
      ['# Heading, ## Heading or ### Heading', [TM], 'Three levels only.',
        md('# Level 1', '## Level 2', '### Level 3')],
      [NONE, [SL], 'Bold text is the nearest. Canvases do have headings.'],
      ['h1. Heading, h2. Heading, and so on to h6. Heading', [JR], 'In Jira Cloud\'s editor, # Heading to ###### Heading.',
        wiki('h1. Level 1', 'h2. Level 2', 'h3. Level 3', 'h4. Level 4', 'h5. Level 5', 'h6. Level 6')]),
    ...f('heading-underline', 'Heading: the underline style', ['Setext heading', 'Underlined heading', '===', '---'],
      'Another way to write a level 1 or 2 heading.',
      ['The heading, then === on the next line for level 1, or --- for level 2', [CM, GH, GL, PD, OB, RD],
        'Any number of = or - works. A --- under text is read as this, not as a line: see Horizontal line.',
        md('Level 1 heading', '===', '', 'Level 2 heading', '---')],
      [NONE, [DC, SL, TM, JR]]),
    ...f('heading-id', 'Heading with an ID of your own', ['Anchor', 'Custom ID', 'Heading ID', 'Bookmark'],
      'Gives a heading an ID you choose, for links to it.',
      ['# Heading {#my-id}', [PD], 'Without one, Pandoc makes an ID from the heading\'s text.',
        md('# Heading {#my-id}', '', '[Link to it](#my-id)')],
      ['{anchor:my-id} in the heading\'s line', [JR], 'Link to it with [#my-id].',
        wiki('h1. Heading {anchor:my-id}', '', '[#my-id]')],
      [NONE, [GH, GL], 'Each heading gets an ID made from its text: see Link to a heading.'],
      [NONE, [OB], 'Link to the heading by its text: see Link to a heading.'],
      [NONE, [CM], 'CommonMark gives headings no IDs. Some apps make them from the text.'],
      [NONE, [DC, RD, SL, TM]]),
  ] },
  { id: 'lists', title: 'Lists', entries: [
    ...f('bulleted-list', 'Bulleted list', ['Bullet points', 'Bullets', 'Unordered list', 'List'],
      'A list with a bullet before each item. Each item starts a new line.',
      ['- item, * item or + item', [CM, GH, GL, PD, OB, RD], 'Put a space after the marker. Use one marker for the whole list: changing it starts a new list.',
        md('- First item', '- Second item', '- Third item')],
      ['- item or * item', [DC, TM],
        null, md('- First item', '- Second item', '- Third item')],
      ['* then a space starts the list', [SL]],
      ['* item or - item', [JR],
        null, wiki('* First item', '* Second item', '* Third item')]),
    ...f('numbered-list', 'Numbered list', ['Ordered list', 'Numbers', 'List'],
      'A list numbered 1, 2, 3.',
      ['1. item', [CM, GH, GL, PD, OB, RD], [['*', 'The numbers after the first don\'t matter: 1. 1. 1. counts 1, 2, 3.'], [[CM, GH, GL, OB], '1) item works too.']],
        md('1. First item', '2. Second item', '3. Third item')],
      ['1. item', [DC, TM],
        null, md('1. First item', '2. Second item', '3. Third item')],
      ['1. then a space starts the list', [SL]],
      ['# item', [JR], 'In Jira Cloud\'s editor, 1. item.',
        wiki('# First item', '# Second item', '# Third item')]),
    ...f('list-start', 'Numbered list starting at another number', ['Start number', 'Continue numbering'],
      'Starts the count somewhere other than 1.',
      ['Start it at that number: 5. item', [CM, GH, GL, PD, OB, RD], 'Only the first number counts. The rest follow on from it.',
        md('5. Fifth item', '6. Sixth item', '7. Seventh item')],
      [NONE, [DC, SL, TM]],
      [NONE, [JR], 'A # list always starts at 1.']),
    ...f('nested-list', 'List inside a list', ['Nested list', 'Sub-list', 'Sublist', 'Indent', 'Indented list'],
      'Items under an item, one level in.',
      ['Indent the inner item to line up with the outer item\'s text: 2 spaces under -, 3 under 1.', [CM, GH, GL, PD, OB, RD],
        'Four spaces works under either.',
        [titled('Under a bullet', md('- Outer item', '  - Inner item', '  - Inner item')),
          titled('Under a number', md('1. Outer item', '   - Inner item', '   - Inner item'))]],
      ['Indent the inner item with spaces', [DC],
        null, md('- Outer item', '  - Inner item', '  - Inner item')],
      ['Tab, in a list', [SL, TM], 'Shift+Tab goes back out.'],
      ['** item, or ## item', [JR], 'Mix them: #* is a bullet inside a numbered item. In Jira Cloud\'s editor, Tab indents and ** doesn\'t.',
        [titled('Under a bullet', wiki('* Outer item', '** Inner item', '** Inner item')),
          titled('Under a number', wiki('# Outer item', '## Inner item', '## Inner item')),
          titled('Mixed', wiki('# Outer item', '#* Inner item', '#* Inner item'))]]),
    ...f('task-list', 'Task list', ['Checklist', 'Checkbox', 'Check box', 'Tick box', 'To do', 'Todo', '- [ ]'],
      'A list with a tick box on each item.',
      ['- [ ] to do, and - [x] done', [GH, GL, PD, OB], [
        [[GH], 'Ticking a box in an issue or pull request edits the text for you.'],
        [[GL], '- [~] marks an item as not applicable.'],
        [[OB], 'Click a box to tick it.']],
        md('- [ ] To do', '- [x] Done')],
      ['Not in wiki markup. In Jira Cloud\'s editor, [] then a space', [JR]],
      [NONE, [CM, DC, RD, SL, TM]]),
    ...f('definition-list', 'Definition list', ['Glossary', 'Term and definition', '<dl>'],
      'A term, with its definition indented under it.',
      ['The term, then : and the definition on the next line', [PD], null, md('Markdown', ': A way to format plain text.')],
      ['<dl><dt>Term</dt><dd>Definition</dd></dl> (HTML)', [CM, GH, GL, OB], [[[CM], 'If the app lets HTML through.']],
        html('<dl>', '  <dt>Term</dt>', '  <dd>Definition</dd>', '</dl>')],
      [NONE, [DC, RD, SL, TM, JR]]),
  ] },
  { id: 'links', title: 'Links and images', entries: [
    ...f('link', 'Link', ['Hyperlink', 'URL', 'Masked link', 'Link text', 'Anchor'],
      'Text that opens a web address when clicked.',
      ['[text](https://example.com)', [CM, GH, GL, PD, OB, RD, TM]],
      ['[text](https://example.com)', [DC], 'A masked link. Discord asks before opening it.'],
      ['[text](https://example.com)', [SL], 'With markup turned on. Otherwise use the toolbar\'s link button.'],
      ['[text|https://example.com]', [JR], 'In Jira Cloud\'s editor, [text](https://example.com).']),
    ...f('link-title', 'Link with a hover title', ['Tooltip', 'Title attribute', 'Link title'],
      'Shows the title when the pointer rests on the link.',
      ['[text](https://example.com "The title")', [CM, GH, GL, PD, OB, RD],
        null, md('[text](https://example.com "The title")')],
      [NONE, [DC, SL, TM, JR]]),
    ...f('reference-link', 'Link with the address further down', ['Reference link', 'Reference-style link', 'Link reference'],
      'Keeps long addresses out of the text. The [ref] line isn\'t shown and can go anywhere.',
      ['[text][ref], then [ref]: https://example.com on a line of its own', [CM, GH, GL, PD, OB, RD],
        'The ref is any name and ignores case. [text][] or just [text] uses the text as the ref.',
        md('Read [the guide][ref] first.', '', '[ref]: https://example.com')],
      [NONE, [DC, SL, TM, JR]]),
    ...f('bare-url', 'Web address on its own', ['Autolink', 'Automatic link', 'Bare URL', 'Plain URL'],
      'A web address typed as plain text.',
      ['https://example.com becomes a link by itself', [GH, GL, OB, RD, SL, TM, JR],
        [[[GH, GL], 'So does www.example.com.'], [[GH], 'In comments, so do email addresses.']]],
      ['https://example.com becomes a link by itself', [DC], '<https://example.com> links it without a preview.'],
      ['<https://example.com>', [CM, PD], [['*', 'A bare address stays as plain text.'], [[PD], 'Unless the autolink_bare_uris extension is turned on.']]]),
    ...f('link-heading', 'Link to a heading', ['Anchor link', 'Jump link', 'Table of contents link', 'Section link', 'Fragment'],
      'Jumps to a heading on the same page.',
      ['[text](#heading-text)', [GH, GL, PD],
        'The ID is the heading in lower case, with spaces as - and most punctuation removed: "Set up, then run" becomes #set-up-then-run. If headings repeat, the second gets -1 on the end, the third -2, and so on.',
        md('[Link to it](#set-up-then-run)', '', '## Set up, then run')],
      ['[[#Heading text]], or [[Note name#Heading text]] in another note', [OB]],
      ['[#anchor-name], with {anchor:anchor-name} at the heading', [JR],
        null, wiki('[#anchor-name]', '', 'h2. Heading {anchor:anchor-name}')],
      [NONE, [CM], 'CommonMark gives headings no IDs. Some apps make them from the text.'],
      [NONE, [DC, RD, SL, TM]]),
    ...f('link-page', 'Link to another page or note', ['Internal link', 'Wikilink', 'Wiki link', 'Relative link', '[[ ]]', 'Backlink'],
      'Links to another file or page of the same site or notes.',
      ['[text](other-page.md)', [CM, GL, PD], 'A relative link: the path from this file.'],
      ['[text](other-page.md). In a wiki, [[Page name]] too', [GH], 'In a wiki, [[shown text|Page name]] shows other text.'],
      ['[[Note name]], or [[Note name|shown text]]', [OB], 'Renaming a note updates the links to it.'],
      [NONE, [DC, RD, SL, TM]],
      [NONE, [JR], 'Type an issue\'s key to link it: see Link to an issue, channel or community.']),
    ...f('image', 'Image', ['Picture', 'Photo', 'Screenshot', 'Embed image', '![]'],
      'Shows a picture. The text in brackets is read out by screen readers and shown if the image can\'t load.',
      ['![alt text](image.png)', DOCS, [
        [[GH, GL], 'Pasting or dragging an image into a comment uploads it and writes this for you.'],
        [[PD], 'An image on its own in a paragraph becomes a figure, with the alt text as its caption.'],
        [[OB], '![[image.png]] shows an image from the vault.']]],
      ['Not in Markdown: use the image button', [RD]],
      ['Not in Markdown: attach or paste the image', CHAT],
      ['!image.png!, or !https://example.com/image.png!', [JR], 'image.png is a file attached to the issue. In Jira Cloud\'s editor, ![alt](https://example.com/image.png).']),
    ...f('image-size', 'Image at a set size', ['Resize image', 'Image width', 'Image size', 'Width'],
      'Shows an image smaller or larger than it is.',
      ['![alt](image.png){width=50%}', [PD],
        null, md('![alt](image.png){width=50%}')],
      ['![alt](image.png){width=200}', [GL], 'Or the HTML <img src="image.png" width="200">.',
        [md('![alt](image.png){width=200}'), html('<img src="image.png" width="200">')]],
      ['![[image.png|200]], or ![alt|200](image.png)', [OB], '200 is the width in pixels. 200x100 sets both.',
        [md('![[image.png|200]]'), md('![alt|200](image.png)')]],
      ['<img src="image.png" width="200"> (HTML)', [CM, GH], [[[CM], 'If the app lets HTML through.']],
        html('<img src="image.png" width="200">')],
      ['!image.png|width=200!', [JR], '!image.png|thumbnail! shows a small version.',
        wiki('!image.png|width=200!')],
      [NONE, [DC, RD, SL, TM]]),
    ...f('image-link', 'Image that is a link', ['Clickable image', 'Linked image', 'Badge'],
      'An image that opens a web address when clicked. Badges in READMEs work this way.',
      ['[![alt](image.png)](https://example.com)', DOCS,
        null, md('[![alt](image.png)](https://example.com)')],
      ['[!image.png!|https://example.com]', [JR],
        null, wiki('[!image.png!|https://example.com]')],
      [NONE, [DC, RD, SL, TM]]),
  ] },
  { id: 'code', title: 'Code', entries: [
    ...f('code-block', 'Code block', ['Fenced code block', 'Code fence', 'Triple backticks', '```', 'Preformatted', 'Snippet'],
      'Several lines of code, shown exactly as typed in a fixed-width font.',
      ['``` on its own line, then the code, then ``` on its own line', [...DOCS, DC],
        [[[CM, GH, GL, PD, OB], '~~~ works too.']],
        md('```', 'let x = 1;', '```')],
      ['``` on its own line, then the code, then ``` on its own line', [RD],
        'Old Reddit doesn\'t show these: indent each line 4 spaces instead.',
        md('```', 'let x = 1;', '```')],
      ['```, then the code, then ```', [SL, TM], [[[TM], 'Type ```, then paste the code.']],
        md('```', 'let x = 1;', '```')],
      ['{code} on its own line, then the code, then {code}', [JR], '{noformat} … {noformat} shows it as plain text, not coloured. In Jira Cloud\'s editor, ```.',
        wiki('{code}', 'let x = 1;', '{code}')]),
    ...f('code-language', 'Code block coloured for a language', ['Syntax highlighting', 'Highlighting', 'Language', 'Code colours'],
      'Colours the code\'s keywords, strings and comments.',
      ['```python on the first line', [GH, GL, OB, DC],
        null, md('```python', 'print("hi")', '```')],
      ['```python on the first line', [CM], 'CommonMark only passes the language on: the app does the colouring.',
        md('```python', 'print("hi")', '```')],
      ['```python, or ``` {.python}', [PD],
        null, [md('```python', 'print("hi")', '```'), md('``` {.python}', 'print("hi")', '```')]],
      ['{code:python}, then the code, then {code}', [JR], 'Without a language, the code is coloured as Java.',
        wiki('{code:python}', 'print("hi")', '{code}')],
      ['Not by typing: insert a code snippet and pick the language', [TM]],
      [NONE, [RD, SL], 'The code isn\'t coloured.']),
    ...f('indented-code', 'Code block by indenting', ['Indented code block', 'Four spaces', 'Indent'],
      'The older way to write a code block.',
      ['Indent each line 4 spaces, with a blank line before it', [CM, GH, GL, PD, OB, RD],
        null, md('Some text.', '', '    let x = 1;', '    let y = 2;')],
      [NONE, [DC, SL, TM, JR]]),
    ...f('diagram', 'Diagram', ['Mermaid', 'Flowchart', 'Sequence diagram', 'PlantUML', 'Chart'],
      'Draws a diagram from text, such as a flowchart from A --> B.',
      ['A ```mermaid code block', [GH, OB], [[[GH], 'Also ```geojson and ```topojson for maps, and ```stl for 3D models.']],
        md('```mermaid', 'flowchart TD', '  A --> B', '```')],
      ['A ```mermaid code block', [GL], 'Also ```plantuml and ```kroki, if the server has them turned on.',
        md('```mermaid', 'flowchart TD', '  A --> B', '```')],
      [NONE, [PD], 'Filters such as mermaid-filter add it.'],
      [NONE, [JR], 'Marketplace apps add it.'],
      [NONE, [CM, DC, RD, SL, TM]]),
    ...f('math-inline', 'Maths in a line', ['Math', 'Maths', 'LaTeX', 'Equation', 'Formula', 'KaTeX', 'MathJax', '$'],
      'A formula in the text, written in LaTeX.',
      ['$x^2$, or $`x^2`$', [GH], 'The second form is safer when the formula has symbols Markdown uses.'],
      ['$`x^2`$, or $x^2$', [GL]],
      ['$x^2$', [PD, OB]],
      [NONE, [CM, DC, RD, SL, TM, JR]]),
    ...f('math-block', 'Maths on its own line', ['Math block', 'Display math', 'LaTeX', 'Equation', '$$'],
      'A formula shown on its own line, written in LaTeX.',
      ['$$ on lines before and after it, or a ```math code block', [GH, GL],
        null, [md('$$', 'x^2', '$$'), md('```math', 'x^2', '```')]],
      ['$$ before and after it', [PD, OB],
        null, md('$$', 'x^2', '$$')],
      [NONE, [CM, DC, RD, SL, TM, JR]]),
  ] },
  { id: 'quotes', title: 'Quotes, lines and boxes', entries: [
    ...f('quote', 'Quote', ['Blockquote', 'Block quote', 'Quotation', '>'],
      'Sets text apart as a quotation, usually with a bar down its left side.',
      ['> text', [CM, GH, GL, PD, OB, RD, SL, TM]],
      ['> text', [DC], 'It quotes one line: see Quote over several lines.'],
      ['bq. text', [JR], 'In Jira Cloud\'s editor, > text.']),
    ...f('quote-lines', 'Quote over several lines', ['Multi-line quote', 'Blockquote', '>>>'],
      'Quotes more than one line or paragraph.',
      ['> at the start of every line', [CM, GH, PD, OB, RD, SL, TM], [[[CM, GH, PD, OB, RD], 'A line on its own with just > keeps the quote going across a blank line.']],
        md('> First line.', '> Second line.')],
      ['> on every line, or >>> on lines before and after', [GL],
        null, [md('> First line.', '> Second line.'), md('>>>', 'First line.', 'Second line.', '>>>')]],
      ['>>> at the start: the rest of the message is quoted', [DC],
        null, md('>>> First line.', 'Second line.')],
      ['{quote} on lines before and after', [JR],
        null, wiki('{quote}', 'First line.', 'Second line.', '{quote}')]),
    ...f('nested-quote', 'Quote inside a quote', ['Nested quote', 'Reply quote', '>>'],
      'A quote within a quote, as in a reply to a reply.',
      ['>> text', [CM, GH, GL, PD, OB, RD],
        null, md('> Outer quote.', '>', '>> Inner quote.')],
      [NONE, [DC, SL, TM, JR]]),
    ...f('callout', 'Note or warning box', ['Alert', 'Callout', 'Admonition', 'Admonitions', 'Panel', '[!NOTE]', 'Warning box', 'Tip'],
      'A coloured box with an icon, for a note, a tip or a warning.',
      ['> [!NOTE] as the first line of a quote', [GH], 'Also [!TIP], [!IMPORTANT], [!WARNING] and [!CAUTION]. Each line of the box starts with >.',
        md('> [!NOTE]', '> The text of the note.')],
      ['> [!note] as the first line of a quote', [GL], 'Also [!tip], [!important], [!caution] and [!warning]. Each line of the box starts with >.',
        md('> [!note]', '> The text of the note.')],
      ['> [!note] as the first line of a quote', [OB],
        'There are many types, such as tip, warning and question. A title can follow, as in > [!tip] Try this. [!note]- starts folded, and [!note]+ open but foldable.',
        md('> [!note]', '> The text of the note.')],
      ['::: note on the line before, and ::: on the line after', [PD], 'A fenced div with the class note. How it looks depends on the output\'s styles.',
        md('::: note', 'The text of the note.', ':::')],
      ['{panel:title=Note} on the line before, and {panel} on the line after', [JR], 'In Jira Cloud\'s editor, add a panel from the / menu.',
        wiki('{panel:title=Note}', 'The text of the note.', '{panel}')],
      [NONE, [CM, DC, RD, SL, TM]]),
    ...f('rule', 'Horizontal line', ['Horizontal rule', 'Divider', 'Separator', 'Line', '---', '<hr>'],
      'A line across the page, between sections.',
      ['--- or *** on its own line', [CM, GH, GL, PD, OB, RD], 'Leave a blank line above ---, or it turns the text above into a heading.',
        md('Text above.', '', '---', '', 'Text below.')],
      ['----', [JR], 'In Jira Cloud\'s editor, ---.'],
      [NONE, [DC, SL, TM]]),
    ...f('collapsible', 'Collapsible section', ['Details', 'Summary', 'Expand', 'Fold', 'Accordion', 'Spoiler', '<details>'],
      'A section that stays folded until its title is clicked.',
      ['<details><summary>Title</summary> … </details> (HTML)', [GH, GL, CM, PD], [
        [[GH, GL], 'Leave a blank line after </summary>, or Markdown inside isn\'t formatted.'],
        [[CM], 'If the app lets HTML through.'],
        [[PD], 'In HTML output only.']],
        html('<details>', '<summary>Show more</summary>', '', 'The hidden text.', '</details>')],
      ['A folded box: > [!note]- Title', [OB], 'See Note or warning box.',
        md('> [!note]- Show more', '> The hidden text.')],
      [NONE, [DC, RD], 'A spoiler hides text until it\'s clicked: see Spoiler.'],
      [NONE, [SL, TM, JR]]),
  ] },
  { id: 'tables', title: 'Tables', entries: [
    ...f('table', 'Table', ['Tables', 'Grid', 'Columns', 'Pipe table', 'Rows'],
      'Rows and columns.',
      ['| A | B |, then | --- | --- |, then a line like | 1 | 2 | per row', [GH, GL, PD, OB, RD], [
        ['*', 'The pipes at each end can be left out, and the columns needn\'t line up.'],
        [[PD], 'Pandoc also has simple, multiline and grid tables.']],
        md('| Name | Age |', '| --- | --- |', '| Ann | 34 |')],
      [NONE, [CM], 'Use an HTML <table>, if the app lets HTML through.'],
      [NONE, [DC], 'Line columns up with spaces in a code block.'],
      ['Not in Markdown: insert one from the format options', [TM]],
      [NONE, [SL], 'Canvases do have tables.'],
      ['||A||B|| for the header, then |1|2| per row', [JR], 'In Jira Cloud\'s editor, insert one from the / menu.',
        wiki('||Name||Age||', '|Ann|34|')]),
    ...f('table-align', 'Table: align a column', ['Alignment', 'Right align', 'Centre', 'Center', 'Left align'],
      'Sets each column to the left, the centre or the right.',
      ['Colons in the line under the header: :--- left, :---: centre, ---: right', [GH, GL, PD, OB, RD],
        null, md('| Left | Centre | Right |', '| :--- | :---: | ---: |', '| a | b | c |')],
      [NONE, [CM, DC, SL, TM, JR]]),
    ...f('table-pipe', 'Table: a | in a cell', ['Pipe', 'Vertical bar', 'Escape pipe'],
      'Shows a | inside a cell, instead of starting a new column.',
      ['\\|', [GH, GL, PD, OB, RD, JR], [[[GH, GL], 'Inside `code` in a cell too.'], [[OB], 'Also in a link in a cell: [[Note\\|shown text]].']]],
      [NONE, [CM, DC, SL, TM]]),
    ...f('table-newline', 'Table: a line break in a cell', ['Multi-line cell', 'Newline in table', '<br>'],
      'Puts more than one line in a cell. Each row of a pipe table has to be on one line.',
      ['<br>', [GH, GL, OB],
        null, md('| Name | Notes |', '| --- | --- |', '| Ann | Line one<br>Line two |')],
      ['Use a grid table, which allows several lines in a cell', [PD],
        null,
        md('+------+-----------+', '| Name | Notes     |', '+======+===========+', '| Ann  | Line one\\ |', '|      | Line two  |', '+------+-----------+')],
      ['\\\\', [JR],
        null, wiki('||Name||Notes||', '|Ann|Line one\\\\Line two|')],
      [NONE, [CM, DC, RD, SL, TM]]),
  ] },
  { id: 'mentions', title: 'Mentions, emoji and notes', entries: [
    ...f('mention', 'Mention someone', ['@mention', 'Mention', 'Tag someone', 'Notify', 'Ping', '@'],
      'Names someone and notifies them.',
      ['@username', [GH, GL], [[[GH], '@org/team mentions a team. It only notifies people who can see the repository and, if an organization owns it, are members.'], [[GL], '@group mentions a group.']]],
      ['@name, picked from the list', [DC, SL, TM]],
      ['u/username', [RD]],
      ['[~username]', [JR], 'In Jira Cloud\'s editor, @name.'],
      [NONE, [CM, PD, OB]]),
    ...f('issue-link', 'Link to an issue, channel or community', ['Issue link', 'Reference', 'Cross-reference', 'Channel link', 'Subreddit'],
      'A short code that becomes a link by itself.',
      ['#123 for an issue or pull request, or owner/repo#123 in another repository', [GH], 'A commit\'s SHA links too. Only in issues, pull requests, discussions and comments, not in files or wikis.'],
      ['#123 for an issue, !123 for a merge request', [GL], 'Also ~label, %milestone and &epic.'],
      ['ABC-123: the issue\'s key on its own', [JR]],
      ['#channel', [DC, SL]],
      ['r/name for a community', [RD]],
      ['@ then the channel\'s name', [TM]],
      [NONE, [CM, PD, OB]]),
    ...f('emoji', 'Emoji by name', ['Emoji', 'Emoji shortcode', 'Smiley', 'Emoticon', ':smile:'],
      'Types an emoji by its name between colons.',
      [':smile:', [GH, GL, DC, SL]],
      [': then a name, picked from the list', [TM]],
      [':) or (y)', [JR], 'Emoticons. In Jira Cloud\'s editor, : then a name.'],
      [NONE, [CM, OB, RD], 'Type or paste the emoji itself.'],
      [NONE, [PD], 'Type the emoji itself. The emoji extension adds :smile:.']),
    ...f('footnote', 'Footnote', ['Footnotes', 'Endnote', 'Note', '[^1]', 'Reference'],
      'A numbered note, shown at the bottom of the page.',
      ['Text[^1], then [^1]: The note. on a line of its own', [GH, GL],
        [[[GH], 'Not in GitHub wikis.']], md('Text[^1]', '', '[^1]: The note.')],
      ['Text[^1], then [^1]: The note. on a line of its own', [PD, OB],
        [['*', 'A short one can go inline, as in the second example.'], [[OB], 'That only works in Reading view, not in Live Preview.']],
        [md('Text[^1]', '', '[^1]: The note.'), titled('Inline', md('Text^[The note.]'))]],
      [NONE, [CM, DC, RD, SL, TM, JR]]),
    ...f('tag', 'Tag', ['Tags', 'Hashtag', 'Label', '#tag'],
      'Labels something, so it can be found by topic.',
      ['#tag, anywhere in a note', [OB], 'Also tags: in the properties at the top.'],
      ['/label ~name, on a line of its own', [GL], 'Puts a label the project already has on an issue or merge request. ~name without /label only links to the label.'],
      [NONE, [CM, GH, PD, DC, RD, SL, TM, JR]]),
    ...f('comment', 'Hidden comment', ['Comment', 'Hidden text', 'Note to self', '<!-- -->'],
      'Text that is kept in the source but not shown.',
      ['<!-- hidden -->', [CM, GH, GL, PD], [[[CM], 'If the app lets HTML through.']]],
      ['%% hidden %%', [OB], '<!-- hidden --> works too.'],
      [NONE, [DC, RD, SL, TM, JR]]),
    ...f('toc', 'Table of contents', ['TOC', 'Contents', 'Outline'],
      'A list of the page\'s headings, linked to each one.',
      ['[[_TOC_]] or [TOC] on a line of its own', [GL]],
      ['pandoc -s --toc, when converting', [PD], '-s makes a complete document, and --toc does nothing without it. PDF and Word files are always complete, so they don\'t need it.'],
      [NONE, [GH], 'The Outline button above a .md file lists its headings.'],
      [NONE, [OB], 'The Outline view lists a note\'s headings.'],
      [NONE, [CM, DC, RD, SL, TM, JR]]),
  ] },
  { id: 'escaping', title: 'Escaping and HTML', entries: [
    ...f('escape', 'Show a symbol as itself', ['Escape', 'Escaping', 'Backslash', 'Literal', 'Asterisk'],
      'Stops a symbol such as * from formatting, so it shows as typed.',
      ['\\ before it: \\* \\_ \\# \\[ \\`', [CM, GH, GL, PD, OB, RD, DC, JR], [
        [[CM, GH, GL, PD, OB], 'Works before any ASCII punctuation, so not before £ or curly quotes. In `code`, nothing needs escaping.'],
        [[JR], 'In wiki markup, \\ also escapes { and |.']]],
      ['Press Ctrl+Z straight after it formats', [TM]],
      [NONE, [SL], 'Put the text in `code` to show it as typed.']),
    ...f('html-codes', 'HTML character codes', ['HTML entities', 'Character entities', 'Special characters'],
      'Types a character by its code: & then a name or a number, then ;. Use it for a character that isn\'t on your keyboard, or to show a symbol such as < as itself.',
      ['&name; or &#number; such as &copy; or &#169; for ©', [CM, GH, GL, PD, OB, RD, JR], [
        ['*', '&lt; is <, &gt; is >, &amp; is &, &mdash; is — and &nbsp; is a space that a line won\'t break at.'],
        [[CM, GH, GL, PD, OB, RD], 'Inside `code` they\'re shown as typed.'],
        [[OB], 'Live Preview may show them as typed: Reading view shows the characters.'],
        [[JR], 'In Jira Cloud\'s editor, type or paste the character itself.']]],
      [NONE, CHAT, 'The code is shown as typed. Type or paste the character itself.']),
    ...f('html', 'HTML', ['Raw HTML', 'Inline HTML', 'HTML tags'],
      'HTML tags typed into the text.',
      ['Allowed', [CM], 'Apps often filter it or turn it off.'],
      ['Some tags: <details>, <sup>, <sub>, <kbd>, <br>, <img> and others', [GH, GL], 'Scripts, styles and most attributes are removed.'],
      ['Allowed, and kept in HTML output', [PD], 'Raw LaTeX is allowed too, and kept in LaTeX output, and in PDFs made with LaTeX, as they are by default.'],
      ['Allowed, but scripts and some tags are removed', [OB]],
      [NONE, [DC, RD, SL, TM], 'Tags are shown as typed.'],
      [NONE, [JR]]),
    ...f('kbd', 'Keyboard key', ['Key', 'Keyboard shortcut', 'Keycap', '<kbd>'],
      'Shows a key, as in Ctrl+C, drawn like a key on a keyboard.',
      ['<kbd>Ctrl</kbd>+<kbd>C</kbd> (HTML)', [CM, GH, GL, PD, OB], [[[CM], 'If the app lets HTML through.'], [[PD], 'In HTML output only.']],
        html('<kbd>Ctrl</kbd>+<kbd>C</kbd>')],
      [NONE, [DC, RD, SL, TM, JR], 'Use `Ctrl+C` instead.']),
  ] },
];

// Check: in checked sections, each label's entries cover every flavour exactly once.
const problems = [];
for (const s of sections) {
  if (s.check !== false) {
    const byLabel = new Map();
    for (const en of s.entries) {
      const tags = en.answer.find((p) => p.tags)?.tags ?? [];
      byLabel.set(en.label, [...(byLabel.get(en.label) ?? []), ...tags]);
    }
    for (const [label, seen] of byLabel) {
      const missing = ALL.filter((t) => !seen.includes(t));
      const dup = seen.filter((t, i) => seen.indexOf(t) !== i);
      if (missing.length || dup.length) problems.push(`${s.title} / ${label}: missing [${missing}], twice [${dup}]`);
    }
  }
  delete s.check;
}
if (problems.length) {
  console.error('Coverage problems:\n' + problems.map((p) => `- ${p}`).join('\n'));
  process.exit(1);
}

const sheet = {
  schemaVersion: 1,
  title: 'Markdown',
  description: 'Markdown in ten flavours: CommonMark, GitHub, GitLab, Pandoc, Obsidian, Discord, Reddit, Slack, Microsoft Teams and Jira. Each entry gives what you type, tagged with the flavours it works in.',
  tags: ['markdown', 'formatting', 'github', 'writing', 'readme', 'documentation', 'notes', 'commonmark', 'chat'],
  sections,
};
const about = { group: 'Computing', licence: 'CC-BY-4.0', credits: [] };

// The one-flavour sheets, made from the same sections: each keeps its flavour's variant of
// every feature, "Not supported" included, without the tags.
const FLAVOURS = [
  { tag: CM, id: 'commonmark', name: 'CommonMark', versions: 'CommonMark 0.31.2',
    long: 'CommonMark, the Markdown standard used by Stack Overflow, Discourse, markdown-it and many other apps',
    tags: ['markdown', 'formatting', 'writing', 'documentation', 'notes', 'stack overflow', 'markdown-it'] },
  { tag: GH, id: 'github', name: 'GitHub', versions: 'GitHub.com in December 2026',
    long: 'GitHub Flavored Markdown, for READMEs, issues, pull requests, wikis and gists',
    tags: ['markdown', 'gfm', 'formatting', 'readme', 'documentation', 'pull requests', 'issues', 'git'] },
  { tag: GL, id: 'gitlab', name: 'GitLab', versions: 'GitLab in December 2026',
    long: 'GitLab Flavored Markdown, for READMEs, issues, merge requests and wikis',
    tags: ['markdown', 'glfm', 'formatting', 'readme', 'documentation', 'merge requests', 'issues', 'git'] },
  { tag: PD, id: 'pandoc', name: 'Pandoc', versions: 'Pandoc 3, with its default extensions',
    long: 'Pandoc\'s Markdown, as used by R Markdown and Quarto',
    tags: ['markdown', 'formatting', 'writing', 'documentation', 'r markdown', 'quarto', 'latex', 'academic'] },
  { tag: OB, id: 'obsidian', name: 'Obsidian', versions: 'Obsidian in December 2026',
    long: 'Obsidian notes, with wikilinks, callouts, embeds and tags',
    tags: ['markdown', 'formatting', 'notes', 'note taking', 'wikilinks', 'writing', 'knowledge base'] },
  { tag: DC, id: 'discord', name: 'Discord', versions: 'Discord in December 2026',
    long: 'Discord messages, with spoilers, subtext and masked links',
    tags: ['markdown', 'formatting', 'chat', 'messages', 'gaming', 'spoiler'] },
  { tag: RD, id: 'reddit', name: 'Reddit', versions: 'Reddit\'s Markdown editor in December 2026',
    long: 'Reddit posts and comments, with spoilers, superscript and tables',
    tags: ['markdown', 'formatting', 'comments', 'posts', 'forum', 'spoiler'] },
  { tag: SL, id: 'slack', name: 'Slack', versions: 'Slack in December 2026',
    long: 'Slack messages, typed with markup turned on',
    tags: ['markdown', 'mrkdwn', 'formatting', 'chat', 'messages', 'work'] },
  { tag: TM, id: 'teams', name: 'Microsoft Teams', versions: 'Microsoft Teams in December 2026',
    long: 'Microsoft Teams chats and channel posts',
    tags: ['markdown', 'formatting', 'chat', 'messages', 'microsoft', 'work'] },
  { tag: JR, id: 'jira', name: 'Jira', versions: 'Jira wiki markup, and Jira Cloud\'s editor, in December 2026',
    long: 'Jira, which uses its own wiki markup, with notes on the Markdown Jira Cloud\'s editor accepts',
    tags: ['markdown', 'wiki markup', 'formatting', 'atlassian', 'confluence', 'issues', 'work'] },
];

function flavourSheet(fl) {
  const others = FLAVOURS.filter((o) => o !== fl).map((o) => o.name);
  const reading = { id: 'reading', title: 'Reading this sheet', entries: [
    entryPlain('flavour', 'Flavour', `${fl.name} only`,
      `Every entry gives what to type in ${fl.name}. Other flavours have their own sheets: ${others.slice(0, -1).join(', ')} and ${others.at(-1)}. Markdown compares all ten side by side.`),
    entryPlain('not-supported', 'Not supported', `An answer of "Not supported" means ${fl.name} lacks the feature`,
      'Those entries are kept so you can tell a missing feature from one the sheet leaves out. The note says the nearest thing that works.'),
    entryPlain('what-you-type', 'Answers', 'The answer is what you type',
      'Where it takes more than one line, such as a code block or a table, the answer says what goes on each line and the detail shows an example.'),
    entryPlain('versions', 'Versions', fl.versions,
      'Apps change their formatting from time to time. Where a feature is recent, its entry says so.'),
  ] };
  const rest = sections.filter((s) => s.id !== 'reading').map((s) => ({
    id: s.id,
    title: s.id === 'flavours' ? `Where ${fl.name} is used` : s.title,
    entries: s.entries
      .filter((en) => en.answer.find((p) => p.tags)?.tags.includes(fl.tag))
      .map((en) => ({ id: featureOf.get(en) ?? en.id, label: en.label, ...(en.alt && { alt: en.alt }),
        answer: en.answer.filter((p) => !p.tags), ...(en.detail && { detail: en.detail }) })),
  })).filter((s) => s.entries.length);
  return {
    schemaVersion: 1,
    title: `Markdown: ${fl.name}`,
    description: `Formatting in ${fl.long}. Text, headings, lists, links, images, code, quotes and tables, each with what you type. Features ${fl.name} lacks are listed as not supported.`,
    tags: fl.tags,
    sections: [reading, ...rest],
  };
}
// An entry for a one-flavour sheet: not counted in the main sheet's IDs.
function entryPlain(id, label, answer, detail) {
  return { id, label, answer: [{ text: answer }], detail: [{ text: detail }] };
}

const validatorPath = resolve(process.argv[2] ?? join(ROOT, 'validate.mjs'));
const validator = existsSync(validatorPath) ? (await import(pathToFileURL(validatorPath).href)).validate : null;
if (!validator) console.log(`Not validated: no validator at ${validatorPath}`);

function write(dir, data) {
  // The sheet's ID is made once, then kept, so a build never changes it (spec 75).
  const sheetPath = join(dir, 'sheet.json');
  const { id = randomUUID() } = existsSync(sheetPath) ? JSON.parse(readFileSync(sheetPath, 'utf8')) : {};
  const { schemaVersion, ...rest } = data;
  const text = JSON.stringify({ schemaVersion, id, ...rest }, null, 2) + '\n';
  mkdirSync(dir, { recursive: true });
  writeFileSync(sheetPath, text);
  // The preview is picked by hand, in about.json, so a build keeps it.
  const aboutPath = join(dir, 'about.json');
  const { preview } = existsSync(aboutPath) ? JSON.parse(readFileSync(aboutPath, 'utf8')) : {};
  writeFileSync(aboutPath, JSON.stringify({ ...about, preview }, null, 2) + '\n');
  const ids = data.sections.flatMap((s) => s.entries.map((en) => en.id));
  const dup = ids.filter((id, i) => ids.indexOf(id) !== i);
  if (dup.length) { console.error(`${dir}: repeated IDs ${dup}`); process.exitCode = 1; }
  let state = '';
  if (validator) {
    const result = validator(text);
    state = result.valid ? ' Valid.' : ` Not valid: ${JSON.stringify(result.errors ?? result).slice(0, 1500)}`;
    if (!result.valid) process.exitCode = 1;
  }
  console.log(`${data.title}: ${data.sections.reduce((n, s) => n + s.entries.length, 0)} entries in ${data.sections.length} sections, ${Buffer.byteLength(text)} bytes.${state}`);
}

const flavourSheets = FLAVOURS.map((fl) => [fl, flavourSheet(fl)]);
write(join(ROOT, 'sheets', 'markdown'), sheet);
for (const [fl, data] of flavourSheets) write(join(ROOT, 'sheets', `markdown-${fl.id}`), data);
