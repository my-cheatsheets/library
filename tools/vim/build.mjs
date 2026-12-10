// Builds the Vim sheet: sheets/vim/sheet.json and about.json.
//   node tools/vim/build.mjs [path to validate.mjs]
// Edit the text here, not the JSON. It validates the sheet if the validator is there (it
// defaults to validate.mjs in the library's folder), and lists the entries whose detail has a
// code block.
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '..', '..');
const SHEET_DIR = join(ROOT, 'sheets', 'vim');

// Keys, written as Vim's own notation would read them: keys pressed in turn are separated by
// spaces, and keys pressed together by +, as in 'Ctrl+w v'. Each becomes a keycap, with "then"
// between keys pressed in turn.
function combos(seq) {
  return seq.split(' ').map((tok) => (tok.length > 1 && tok.includes('+') && tok !== '++'
    ? tok.split('+') : [tok]));
}
function k(seq) {
  const keys = combos(seq).flatMap((c, i) => (i ? ['then', ...c] : c));
  if (keys.length > 8) throw new Error(`too many keys: ${seq}`);
  return { keys };
}
// How the keys are usually written in text, such as dd, ci" or Ctrl-w v: an alt name, so search
// finds them.
function typed(seq) {
  const parts = combos(seq).map((c) => c.join('-'));
  let out = '';
  parts.forEach((p, i) => {
    const prev = parts[i - 1];
    out += i && (p.length > 1 && /^[A-Z]/.test(p) || prev.length > 1 && /^[A-Z]/.test(prev)) ? ` ${p}` : p;
  });
  return out;
}

// A code block: a whole Ex command or a few lines of a vimrc, to copy and paste. In a detail only.
// extra: a title or caption, if it needs one.
const code = (text, extra = {}) => ({ code: { text, language: 'vim', ...extra } });

const ids = new Set();
// answer: a key sequence (string starting with '!' is text), or a list of parts.
function e(id, label, answer, detail = [], alt = []) {
  if (!/^[a-z0-9][a-z0-9-]{0,39}$/.test(id)) throw new Error(`bad id: ${id}`);
  if (ids.has(id)) throw new Error(`repeated id: ${id}`);
  ids.add(id);
  const parts = typeof answer === 'string' ? [answer.startsWith('!') ? { text: answer.slice(1) } : k(answer)] : answer;
  const alts = [...alt];
  for (const p of parts) {
    if (!p.keys) continue;
    const seq = p.seq;
    delete p.seq;
    if (seq) {
      const c = combos(seq);
      const t = typed(seq);
      if ((c.length > 1 || c[0].length > 1) && !alts.includes(t)) alts.unshift(t);
    }
  }
  const en = { id, label };
  const shown = alts.filter((a) => a !== label);
  if (shown.length) en.alt = shown;
  en.answer = parts;
  const det = detail.map((d) => (typeof d === 'string' ? { text: d } : d));
  if (det.length) en.detail = det;
  return en;
}
// A keys part that also gives the typed form as an alt name.
const ks = (seq) => ({ ...k(seq), seq });
// Shorthand: an entry whose answer is one key sequence.
const E = (id, label, seq, detail, alt) => e(id, label, [ks(seq)], detail, alt);
const T = (text) => ({ text });

const sections = [
  {
    id: 'reading',
    title: 'Reading this sheet',
    entries: [
      E('keys-in-turn', 'Keys pressed in turn', 'd w', [
        'Press d, then w. Vim\'s keys are case-sensitive, and a capital letter, such as G, means Shift and that letter.',
      ]),
      e('keys-together', 'Keys pressed together', [k('Ctrl+d')], [
        'Hold Ctrl and press d. Case doesn\'t matter with Ctrl: Ctrl + d and Ctrl + D are the same.',
      ], ['Ctrl-d', 'control']),
      e('placeholders', 'Words in braces', [T('{char} means a character of your choice')], [
        '{motion} means any key that moves the cursor, from the Moving section, such as w or $.',
        'Registers and marks are shown as a, but can be any letter from a to z.',
      ], ['{char}', '{motion}']),
      e('colon-commands', 'Commands starting with a colon', [T('Type them, then press Enter')], [
        'In normal mode, : opens a command line at the bottom of the screen. Esc cancels a half-typed command, and ↑ and ↓ step through earlier ones. Tab completes command and file names.',
      ], ['ex commands', 'command line']),
      e('versions', 'Versions', [T('Vim 9.2 and Neovim 0.12')], [
        'Nearly everything here works the same in both, and in older versions. Where Neovim differs, the entry says so.',
        'Everything is built in: no plugins needed.',
      ], ['nvim', 'neovim']),
      e('help', 'Built-in help', [T(':help')], [
        'Add a topic to jump to it: a key, a command or a setting, in quotes.',
        code(':help dd'),
        code(':help :wq'),
        code(":help 'number'"),
        ':q closes the help. For a 30-minute lesson, run vimtutor in a terminal, or :Tutor in Vim 9.2 or Neovim.',
      ], ['vimtutor', 'tutorial', ':Tutor']),
    ],
  },
  {
    id: 'getting-out',
    title: 'Getting out (and started)',
    entries: [
      e('quit-without-saving', 'Quit without saving', [T(':q!')], [
        'Throws away every change since the file was last saved. If the letters appear in the text instead, press Esc first.',
        'With several files open, :qa! quits them all.',
      ], ['exit', 'abandon', 'how to quit vim', 'stuck']),
      e('save-and-quit', 'Save and quit', [T(':wq')], [
        ':x does the same, but saves only if something changed, so the file\'s date stays the same otherwise.',
      ], ['write and quit', 'exit', ':x']),
      E('save-and-quit-zz', 'Save and quit, without a colon', 'Z Z', [
        'The same as :x: it saves if there are changes, then quits.',
      ]),
      E('quit-zq', 'Quit without saving, without a colon', 'Z Q', [
        'The same as :q!.',
      ]),
      E('escape', 'Back to normal mode', 'Esc', [
        'Press it whenever you\'re not sure which mode you\'re in. Pressing it again does no harm.',
        'Ctrl + [ does the same, which helps on keyboards without an Esc key.',
      ], ['escape', 'Ctrl-[', 'stop typing']),
      e('save', 'Save', [T(':w')], [
        ':w and a file name saves a copy under that name and keeps editing this one, unless the file has no name yet, when it takes that one.',
        ':saveas and a name saves it under the new name and carries on editing that.',
      ], ['write', ':saveas']),
      e('quit', 'Quit', [T(':q')], [
        'It refuses if there are unsaved changes, with "E37: No write since last change". Then save with :w, or quit without saving with :q!.',
        'With the window split, it closes only the current window.',
      ], ['exit', 'close']),
      e('quit-all', 'Save everything and quit', [T(':wqa')], [
        ':qa quits every file and window, and refuses if any has unsaved changes.',
      ], [':qa', ':xa', 'quit all']),
      e('git-commit', 'Write a Git commit message', [{ steps: ['Press i and type the message', 'Press Esc', 'Type :wq and press Enter'] }], [
        'Git ignores the lines that start with #.',
        'To cancel the commit, quit with :cq instead. Saving a message with no lines left in it also cancels it.',
      ], ['git', 'commit message', 'COMMIT_EDITMSG']),
      e('quit-error', 'Quit and cancel what opened Vim', [T(':cq')], [
        'Quits without saving and tells the program that opened Vim that something went wrong, so Git cancels the commit it was waiting for.',
      ], ['cancel commit', 'abort']),
      e('mode-normal', 'Normal mode', [T('Where Vim starts: keys are commands')], [
        'Every key moves the cursor or changes the text, so typing words here does strange things. Undo them with u.',
        'The bottom line is blank in normal mode. It shows -- INSERT -- or -- VISUAL -- in those modes.',
      ], ['command mode', 'modes']),
      E('mode-insert', 'Insert mode', 'i', [
        'Keys type text, as in any other editor, until you press Esc. The arrow keys and Backspace work as usual.',
      ], ['typing', 'edit mode', 'modes']),
      E('mode-visual', 'Visual mode', 'v', [
        'Select text by moving the cursor, then act on it with a key such as d to delete or y to copy.',
      ], ['select', 'modes']),
      E('mode-command-line', 'Command-line mode', ':', [
        'Type a command at the bottom of the screen, such as :w, and press Enter. / and ? open it for a search.',
      ], ['modes']),
      e('ctrl-c', 'Ctrl + c doesn\'t quit', [T('Type :qa! and press Enter')], [
        'In normal mode, Ctrl + c only shows a reminder of how to quit. Elsewhere it cancels what you were doing, like Esc.',
      ], ['Ctrl-c', 'interrupt']),
      e('ctrl-z', 'Vim vanished after Ctrl + z', [T('Type fg in the terminal')], [
        'On Linux and macOS, Ctrl + z puts Vim in the background, with your changes safe. fg brings it back.',
      ], ['Ctrl-z', 'suspend', 'background']),
      e('recording', '"recording @a" at the bottom', [k('q')], [
        'You pressed q and a letter, which records a macro. Press q again to stop. Nothing is lost.',
      ], ['macro', 'recording']),
      e('command-window', 'A window of old commands', [T(':q')], [
        'That\'s the command-line window, which q: opens, often when :q was meant. :q closes it.',
      ], ['q:', 'cmdwin', 'command-line window']),
      e('ex-mode', '"Entering Ex mode"', [T('Type visual and press Enter')], [
        'Q, or gQ, opens Ex mode, which runs one command after another with no screen of text. visual goes back to normal mode.',
        'Vim\'s defaults and Neovim\'s change Q to do something else, so this is rare.',
      ], ['Q', 'gQ', 'ex mode']),
      e('swap-file', '"Found a swap file"', [T('Press o to open it read-only, or q to quit')], [
        'Vim keeps unsaved changes in a .swp file beside the file. Finding one means the file is open somewhere else, or Vim closed without saving.',
        'If it\'s open in another terminal, go back to that one. After a crash, r recovers the unsaved changes: check them and save, then reopen the file and press d to delete the old .swp file.',
        'Neovim skips the question, and edits the file anyway, when the swap file belongs to a Neovim that\'s still running.',
      ], ['.swp', 'ATTENTION', 'recover', 'E325']),
    ],
  },
  {
    id: 'moving',
    title: 'Moving',
    entries: [
      E('left', 'Left', 'h', ['The arrow keys work too. h, j, k and l keep your fingers on the home row. 5h moves five characters.'], ['arrow', 'cursor']),
      E('down', 'Down', 'j', ['5j moves down five lines.'], ['arrow', 'cursor']),
      E('up', 'Up', 'k', ['5k moves up five lines.'], ['arrow', 'cursor']),
      E('right', 'Right', 'l', ['5l moves five characters.'], ['arrow', 'cursor']),
      E('word-forward', 'Next word', 'w', [
        'Punctuation counts as a word of its own. W moves to the next WORD instead: anything between spaces, so W skips foo.bar(x) in one go.',
      ], ['W', 'WORD']),
      E('word-back', 'Back a word', 'b', ['B goes back a WORD, between spaces.'], ['B', 'previous word']),
      E('word-end', 'End of the word', 'e', ['E goes to the end of the WORD, between spaces. ge goes back to the end of the previous word.'], ['E', 'ge']),
      E('line-start', 'Start of the line', '0', ['The very first column, spaces and all.'], ['zero', 'home', 'beginning of line']),
      E('line-first-char', 'First character on the line', '^', ['Skips the spaces or tabs at the start of the line.'], ['caret', 'indent']),
      E('line-end', 'End of the line', '$', ['2$ goes to the end of the next line.'], ['dollar', 'end']),
      E('first-line', 'First line', 'g g', ['With a count, it goes to that line: 42gg goes to line 42.'], ['top', 'start of file', 'beginning of file']),
      E('last-line', 'Last line', 'G', ['With a count, it goes to that line: 42G goes to line 42.'], ['bottom', 'end of file']),
      e('go-to-line', 'Go to a line', [T(':42')], [
        'Goes to line 42. Ctrl + g shows the file\'s name, how many lines it has and how far through it the cursor is.',
      ], ['line number', 'goto', 'Ctrl-g']),
      E('matching-bracket', 'Matching bracket', '%', [
        'On a (, [ or {, jumps to its partner, and back again. Elsewhere on a line, it jumps from the next bracket to the right.',
        'Neovim\'s % also jumps between pairs of words such as if and end in many languages. Vim does this after packadd! matchit in the vimrc.',
        'With a count, it goes that far through the file: 50% goes halfway.',
      ], ['brace', 'parenthesis', 'matchit']),
      E('find-char', 'Next {char} on the line', 'f {char}', [
        'fx moves onto the next x on the line. F looks to the left instead.',
        '; repeats the last f, F, t or T, and , repeats it in the other direction.',
      ], ['F', 'find', ';', ',']),
      E('till-char', 'Up to {char} on the line', 't {char}', [
        'Stops just before the character, so dt) deletes up to a closing bracket but keeps it. T looks to the left.',
      ], ['T', 'till']),
      E('half-page-down', 'Down half a screen', 'Ctrl+d', [], ['scroll', 'page down']),
      E('half-page-up', 'Up half a screen', 'Ctrl+u', [], ['scroll', 'page up']),
      E('page-down', 'Down a whole screen', 'Ctrl+f', ['Ctrl + b goes up a whole screen.'], ['page down', 'Ctrl-b', 'scroll']),
      E('centre-line', 'Scroll this line to the middle', 'z z', [
        'zt scrolls it to the top of the window, and zb to the bottom. The cursor stays on the same text.',
      ], ['center', 'zt', 'zb']),
      E('screen-top', 'Top of the screen', 'H', ['M goes to the middle line of the window and L to the bottom.'], ['M', 'L', 'high', 'middle', 'low']),
      E('paragraph', 'Next paragraph', '}', ['Jumps to the next blank line. { jumps back.'], ['{', 'blank line']),
      E('set-mark', 'Set a mark', 'm a', [
        'ma marks the cursor\'s place as a. Each file has its own a to z. Capital marks, such as mA, are shared, so \'A jumps back to that file from anywhere.',
      ], ['bookmark', 'marks']),
      E('go-to-mark', 'Jump to a mark', '` a', [
        '`a goes to the exact place, and \'a to the start of that line. :marks lists them.',
      ], ['backtick', 'marks', ':marks']),
      E('jump-back', 'Back to before the jump', '` `', [
        'After a jump, such as G, % or a search, goes back to where you were. \'\' goes back to that line.',
      ], ['previous position']),
      E('jump-list-back', 'Back through earlier jumps', 'Ctrl+o', [
        'Steps back through the places you jumped from, even in other files. Ctrl + i steps forward again.',
      ], ['jumplist', 'Ctrl-i']),
      E('last-change', 'Where you last changed the text', '` .', [
        'g; steps back through earlier changes, and g, forward again.',
      ], ['g;', 'changelist']),
    ],
  },
  {
    id: 'inserting',
    title: 'Inserting',
    entries: [
      E('insert', 'Insert before the cursor', 'i', ['Esc goes back to normal mode.'], ['insert mode']),
      E('append', 'Insert after the cursor', 'a', ['Handy at the end of a line, where i would land before the last character.'], ['append']),
      E('insert-line-start', 'Insert at the start of the line', 'I', [
        'Starts before the first character that isn\'t a space. gI starts in the very first column.',
      ], ['gI']),
      E('append-line-end', 'Insert at the end of the line', 'A', [], ['append']),
      E('open-below', 'New line below', 'o', ['Opens a line below the cursor\'s and starts insert mode there.'], ['open line']),
      E('open-above', 'New line above', 'O', [], ['open line']),
      E('insert-last-place', 'Insert where you last stopped', 'g i', ['Goes back to where insert mode last ended, and starts it again.'], []),
      E('replace-mode', 'Type over the text', 'R', [
        'Each character typed replaces the one under the cursor, until Esc. Backspace brings the old ones back.',
      ], ['overwrite', 'replace mode']),
      E('insert-delete-word', 'Delete the word before the cursor while typing', 'Ctrl+w', [
        'In insert mode. Ctrl + u deletes back to the start of the line.',
      ], ['Ctrl-u', 'backspace word']),
      E('insert-one-command', 'One normal command while typing', 'Ctrl+o', [
        'Runs one command, such as Ctrl + o then zz to scroll, then goes back to insert mode.',
      ], []),
      E('complete-word', 'Complete a word', 'Ctrl+n', [
        'In insert mode, offers words from this file and other open ones that start with what you\'ve typed. Ctrl + n and Ctrl + p move down and up the list.',
      ], ['autocomplete', 'Ctrl-p', 'completion']),
      E('insert-register', 'Paste while typing', 'Ctrl+r "', [
        'In insert mode, Ctrl + r and a register name pastes it: " is the last copy or delete, + the system clipboard, and a to z your own registers.',
      ], ['paste', 'register']),
    ],
  },
  {
    id: 'editing',
    title: 'Editing',
    entries: [
      E('delete-char', 'Delete a character', 'x', ['X deletes the character before the cursor. 5x deletes five.'], ['X', 'delete']),
      E('replace-char', 'Replace a character', 'r {char}', ['rx turns the character under the cursor into an x, without leaving normal mode.'], []),
      E('delete-line', 'Delete a line', 'd d', [
        'The line goes into a register, so p puts it back somewhere else. dd then p swaps it with the line below.',
      ], ['cut line', 'ddp']),
      E('delete-to-end', 'Delete to the end of the line', 'D', ['The same as d$.'], ['d$']),
      E('copy-line', 'Copy a line', 'y y', [
        'Vim calls copying "yanking". In Vim, Y does the same. In Neovim, Y copies to the end of the line instead, as y$ does.',
      ], ['yank', 'Y', 'copy']),
      E('paste-after', 'Paste after the cursor', 'p', [
        'A whole line goes below the current line, and part of a line goes after the cursor. 3p pastes three times.',
      ], ['put', 'paste']),
      E('paste-before', 'Paste before the cursor', 'P', ['A whole line goes above the current line.'], ['put', 'paste']),
      E('undo', 'Undo', 'u', [
        'Keep pressing to go further back. U undoes all the latest changes to one line at once.',
      ], ['U']),
      E('redo', 'Redo', 'Ctrl+r', ['Puts back what u undid.'], []),
      E('repeat', 'Repeat the last change', '.', [
        'Does the last edit again where the cursor is now. After ciw and typing a word, move to another word and press . to change that one too.',
      ], ['dot', 'period']),
      E('join-lines', 'Join the next line onto this one', 'J', [
        'Puts a space between them and removes the next line\'s indent. gJ joins them exactly as they are.',
      ], ['gJ', 'join']),
      E('switch-case', 'Switch the case of a character', '~', [
        'Then moves on, so ~~~ switches three. g~w switches a word, gUw makes it upper case and guw lower case.',
      ], ['tilde', 'uppercase', 'lowercase', 'gU', 'gu']),
      E('change-line', 'Change a whole line', 'c c', [
        'Deletes the line\'s text and starts insert mode. Neovim keeps the indent, and so does Vim after :set autoindent. S does the same.',
      ], ['S', 'substitute line']),
      E('change-to-end', 'Change to the end of the line', 'C', ['The same as c$.'], ['c$']),
      E('substitute-char', 'Change a character', 's', ['Deletes the character under the cursor and starts insert mode.'], []),
      E('swap-chars', 'Swap two characters', 'x p', ['Swaps the character under the cursor with the next one, to fix a typo like "teh".'], ['transpose']),
      E('indent-line', 'Indent a line', '> >', [
        '<< takes it out again. 3>> indents three lines. Each step is shiftwidth: see Settings.',
      ], ['<<', 'shift', 'outdent']),
      E('reindent', 'Fix the indent', '= =', [
        'Re-indents the line using the rules for the file\'s type. gg=G re-indents the whole file.',
      ], ['format', 'gg=G', 'auto indent']),
      e('operator-motion', 'Operator, then motion', [T('An action key, then a key that moves')], [
        'The action works on the text the move would cross: d deletes, c changes (deletes then starts insert mode), y copies, > and < indent, gu and gU change the case, and = re-indents.',
        'So dw deletes to the next word, c$ changes to the end of the line, and y} copies to the end of the paragraph. Typing the action twice, as in dd or >>, works on the whole line.',
      ], ['operator', 'grammar', '{motion}']),
      E('delete-word', 'Delete to the next word', 'd w', [
        'Deletes from the cursor up to the start of the next word. To delete all of the word the cursor is in, use daw.',
      ], []),
      E('copy-paragraph', 'Copy to the end of the paragraph', 'y }', [], []),
      E('delete-till', 'Delete up to a character', 'd t {char}', ['dt, deletes up to the next comma, and keeps it. df, deletes the comma too.'], ['df']),
      E('delete-to-file-end', 'Delete to the end of the file', 'd G', ['dgg deletes to the start of the file.'], ['dgg']),
      E('count', 'Do it more than once', '3 d d', [
        'A number before a command repeats it: 3dd deletes three lines, 5j moves down five, and d3w and 3dw both delete three words.',
      ], ['count', 'repeat', 'number']),
    ],
  },
  {
    id: 'text-objects',
    title: 'Text objects',
    entries: [
      e('text-objects', 'How text objects work', [T('An action, then i or a, then the object')], [
        'i is inside, and a is around: a takes the space after a word, or the quotes or brackets too.',
        'They follow an action such as d, c or y, or select in visual mode. The cursor can be anywhere in the object.',
      ], ['inner', 'around', 'text object']),
      E('inner-word', 'A word', 'c i w', [
        'ciw changes the whole word the cursor is in, wherever it is in the word. diw deletes it, and yiw copies it.',
      ], ['iw']),
      E('a-word', 'A word and its space', 'd a w', [
        'daw deletes the word and the space after it, so the sentence closes up. iW and aW work on a WORD, between spaces.',
      ], ['aw', 'iW', 'aW']),
      E('a-paragraph', 'A paragraph', 'd a p', [
        'dap deletes the paragraph and the blank line after it. yip copies the paragraph without it.',
      ], ['ap', 'ip']),
      E('inner-quotes', 'Inside quotes', 'c i "', [
        'ci" changes the text between double quotes. If the cursor is before them, it uses the first pair on the line. i\' and i` work with single quotes and backticks.',
      ], ['i"', 'quotes', 'string']),
      E('a-quotes', 'Quotes and all', 'd a "', [
        'da" deletes the quotes, the text between them, and the spaces after them.',
      ], ['a"']),
      E('inner-brackets', 'Inside round brackets', 'c i (', [
        'ci( changes what\'s between ( and ). The cursor can be anywhere inside, and inside nested brackets it picks the nearest pair around it. ib does the same.',
      ], ['i(', 'parentheses', 'ib', 'i)']),
      E('a-brackets', 'Round brackets and all', 'd a (', [
        'da( deletes the brackets and everything between them. ab does the same.',
      ], ['a(', 'ab']),
      E('inner-braces', 'Inside curly brackets', 'c i {', [
        'i[ works inside square brackets, and i< inside angle brackets. iB is the same as i{.',
      ], ['i{', 'braces', 'iB', 'i[', 'i<', 'square brackets']),
      E('inner-tag', 'Inside an HTML or XML tag', 'c i t', [
        'cit changes the text between a tag such as <b> and its </b>. at takes the tags too.',
      ], ['it', 'at', 'html', 'xml']),
    ],
  },
  {
    id: 'search',
    title: 'Searching and replacing',
    entries: [
      E('search-forward', 'Search forward', '/', [
        'Type what to find and press Enter. Neovim, and Vim with its defaults, show the match as you type. The pattern is a regular expression, so . and * are special: \\. finds a real full stop.',
      ], ['find']),
      E('search-backward', 'Search backward', '?', [], ['find']),
      E('next-match', 'Next match', 'n', ['N goes to the one before. At the end of the file, the search carries on from the top.'], ['N', 'previous match']),
      E('search-word', 'Search for the word under the cursor', '*', [
        '# searches backward. They find the whole word only: g* and g# find it inside longer words too.',
      ], ['#', 'star', 'g*']),
      e('whole-word', 'Search for a whole word', [T('/\\<word\\>')], [
        '\\< matches the start of a word and \\> its end.',
      ], ['word boundary']),
      e('search-case', 'Ignore case in one search', [T('/word\\c')], [
        '\\c anywhere in the pattern ignores case for that search, and \\C makes it match case. To always ignore case, see ignorecase in Settings.',
      ], ['case insensitive', '\\c']),
      e('replace-line', 'Replace on this line', [T(':s/old/new/')], [
        code(':s/old/new/'),
        'Replaces the first old on the line. Add g to replace every one on the line:',
        code(':s/old/new/g'),
      ], ['substitute', 'find and replace']),
      e('replace-file', 'Replace in the whole file', [T(':%s/old/new/g')], [
        code(':%s/old/new/g'),
        '% means every line. Without g, it replaces only the first on each line.',
      ], ['substitute', 'find and replace', 'replace all']),
      e('replace-confirm', 'Replace, asking each time', [T(':%s/old/new/gc')], [
        code(':%s/old/new/gc'),
        'Answer y to replace this one, n to skip it, a to replace this and all the rest, l to replace this one and stop, or q to stop.',
      ], ['confirm', 'substitute']),
      e('replace-range', 'Replace in some lines', [T(':10,20s/old/new/g')], [
        code(':10,20s/old/new/g'),
        'Replaces on lines 10 to 20. Or select the lines in visual mode, then type : and Vim fills in \'<,\'>, which means the selection.',
      ], ['range', 'substitute']),
      e('replace-last-search', 'Replace what you last searched for', [T(':%s//new/g')], [
        code(':%s//new/g'),
        'An empty pattern uses the last search, so you can check the matches with / first.',
      ], ['substitute']),
      e('replace-match', 'Use the match in the replacement', [T(':%s/cat/&s/g')], [
        code(':%s/cat/&s/g'),
        '& is the whole match, so this turns every cat into cats. \\1 is the text matched by the first \\( \\) group.',
      ], ['&', 'backreference', 'group']),
      e('replace-slashes', 'Replace text with slashes in it', [T(':%s#/usr/local#/opt#g')], [
        code(':%s#/usr/local#/opt#g'),
        'Any punctuation mark can stand in for the /, apart from \\, " and |.',
      ], ['delimiter', 'path']),
      E('repeat-replace', 'Repeat the last replace', '&', [
        'Repeats the last :s on the current line. In Vim, it forgets flags such as g, and :&& keeps them. Neovim\'s & keeps them. g& repeats it on every line.',
      ], ['g&', ':&&']),
      e('no-highlight', 'Hide the search highlighting', [T(':noh')], [
        'It comes back with the next search. Vim highlights matches only after :set hlsearch, which Neovim turns on. In Neovim, Ctrl + l also hides it.',
      ], [':nohlsearch', 'highlight', 'hlsearch']),
      e('delete-matching-lines', 'Delete every line that matches', [T(':g/pattern/d')], [
        code(':g/pattern/d'),
        ':v/pattern/d deletes every line that doesn\'t match. :g works with other commands too, such as :g/TODO/p to list the matching lines.',
      ], [':g', 'global', ':v']),
    ],
  },
  {
    id: 'visual',
    title: 'Visual mode',
    entries: [
      E('visual-chars', 'Select characters', 'v', [
        'Move the cursor to stretch the selection, then press an action such as d, y or c. Esc cancels it.',
      ], ['select', 'highlight']),
      E('visual-lines', 'Select whole lines', 'V', [], ['select', 'line']),
      E('visual-block', 'Select a block', 'Ctrl+v', [
        'Selects a rectangle, for working on columns. Where Ctrl + v pastes, as in some Windows terminals, Ctrl + q does the same.',
      ], ['column', 'rectangle', 'Ctrl-q']),
      E('visual-other-end', 'Move the other end of the selection', 'o', [], []),
      E('visual-reselect', 'Select the last selection again', 'g v', [], []),
      E('visual-indent', 'Indent the selection', '>', [
        '< takes it out again. . indents it once more.',
      ], ['<', 'shift']),
      E('visual-case', 'Upper case the selection', 'U', ['u makes it lower case, and ~ switches each letter\'s case.'], ['uppercase', 'lowercase']),
      e('visual-comment', 'Comment out lines', [{ steps: ['Ctrl + v, and move down to select the lines', 'I, then type the comment, such as //', 'Esc'] }], [
        'The text appears on every line when you press Esc. To uncomment, select the // and the space after it with Ctrl + v, and press d.',
        'Neovim has gcc to comment or uncomment a line, and gc on a selection, using the right comment for the file\'s type. Vim 9.2 has them after packadd! comment in the vimrc.',
      ], ['comment', 'uncomment', 'gc', 'gcc', 'block insert']),
      e('visual-append-block', 'Add to the end of several lines', [{ steps: ['Ctrl + v, and move down to select the lines', '$, then A, and type the text', 'Esc'] }], [
        'The $ stretches the block to the end of each line, however long.',
      ], ['append', 'block']),
      E('visual-command', 'Run a command on the selection', ':', [
        'Vim fills in :\'<,\'>, so a command such as s/old/new/g works only on the selected lines.',
      ], []),
      e('sort', 'Sort lines', [T(':sort')], [
        'Sorts the whole file, or just the lines selected with V. :sort u also removes repeated lines, and :sort n sorts by number.',
      ], ['order', 'unique']),
    ],
  },
  {
    id: 'files-windows',
    title: 'Files, buffers, windows and tabs',
    entries: [
      e('open-file', 'Open a file', [T(':e file')], [
        'Tab completes the name. Each open file is a buffer, and stays open when you switch to another.',
      ], [':edit', 'buffer']),
      e('revert', 'Go back to the saved file', [T(':e!')], ['Throws away the changes since the last save.'], ['revert', 'reload', 'discard']),
      e('list-buffers', 'List open files', [T(':ls')], [
        'Each has a number. % marks the one in this window, and # the one before. + means unsaved changes.',
      ], [':buffers', 'buffers']),
      e('next-buffer', 'Next open file', [T(':bn')], [
        ':bp goes to the previous one. In Vim, a file with unsaved changes stops you leaving it, unless you :set hidden first. Neovim has hidden on.',
      ], [':bp', ':bnext', 'hidden']),
      e('switch-buffer', 'Switch to an open file', [T(':b 2')], [
        'Use its number from :ls, or part of its name, with Tab to complete it. Ctrl + 6 (Ctrl + ^) swaps back to the file you were on.',
      ], [':buffer', 'Ctrl-^', 'Ctrl-6']),
      e('close-buffer', 'Close a file', [T(':bd')], ['Closes the buffer, and its window if there are others.'], [':bdelete']),
      e('insert-file', 'Insert another file', [T(':r file')], [
        'Puts the file\'s text below the cursor. :r !date inserts a command\'s output.',
      ], [':read']),
      e('shell-command', 'Run a shell command', [T(':!ls')], [
        'Shows its output; Enter goes back to Vim. :%!sort sends the whole file through a command and replaces it with the output.',
      ], ['shell', 'terminal', 'filter']),
      e('split', 'Split the window, one above the other', [T(':sp')], [
        ':sp and a file name opens that file in the new window. Ctrl + w then s splits too.',
      ], [':split', 'horizontal split', 'Ctrl-w s']),
      e('vsplit', 'Split the window side by side', [T(':vsp')], [
        ':vsp and a file name opens that file in the new window. Ctrl + w then v splits too.',
      ], [':vsplit', 'vertical split', 'Ctrl-w v']),
      E('window-next', 'Next window', 'Ctrl+w w', [
        'Ctrl + w, then h, j, k or l, moves to the window on the left, below, above or on the right.',
      ], ['Ctrl-w h', 'Ctrl-w j', 'Ctrl-w k', 'Ctrl-w l', 'switch window']),
      E('window-close', 'Close the window', 'Ctrl+w q', [
        ':q does the same. Ctrl + w then o, or :only, closes all the others.',
      ], ['Ctrl-w o', ':only', ':close']),
      E('window-equal', 'Make the windows the same size', 'Ctrl+w =', [], ['resize']),
      e('tab-new', 'New tab', [T(':tabnew')], [
        ':tabnew and a file name opens that file in it. Each tab can hold its own split windows.',
      ], [':tabe', 'tab page']),
      E('tab-next', 'Next tab', 'g t', ['gT goes to the previous tab, and 3gt to the third.'], ['gT', ':tabn']),
      e('tab-close', 'Close the tab', [T(':tabc')], [':tabo closes all the other tabs.'], [':tabclose', ':tabonly']),
    ],
  },
  {
    id: 'registers-macros',
    title: 'Registers and macros',
    entries: [
      E('register-copy', 'Copy a line into a register', '" a y y', [
        '" and a letter name a register for the next delete, copy or paste, so you can keep 26 things. "ap pastes it. A capital, as in "Ayy, adds to the register instead of replacing it.',
      ], ['register', 'named register']),
      E('clipboard-copy', 'Copy a line to the system clipboard', '" + y y', [
        'Then paste it into another app. "+p pastes from the clipboard. On Linux, "* is the text you last selected, which the middle button pastes. Elsewhere it\'s the clipboard too.',
        'Vim needs to be built with clipboard support: :echo has(\'clipboard\') shows 1 if it is. Neovim uses a tool such as pbcopy on macOS, or wl-copy or xclip on Linux, and :checkhealth shows if it found one.',
      ], ['clipboard', '"*', 'copy paste', 'system']),
      e('show-registers', 'See the registers', [T(':reg')], [
        'Lists what each one holds. :reg a shows just a.',
      ], [':registers', ':display']),
      E('paste-last-copy', 'Paste the last copy, not the last delete', '" 0 p', [
        'A delete replaces what p pastes, but "0 keeps the last thing you copied with y.',
      ], ['yank register', 'register 0']),
      E('black-hole', 'Delete without keeping it', '" _ d d', [
        '"_ is the black hole register: whatever goes in is gone, and what p pastes stays the same.',
      ], ['black hole', '"_']),
      E('record-macro', 'Record a macro', 'q a', [
        'qa records your keys into register a. Do the edits, then press q to stop. End where the next run should start, such as at the start of the next line.',
      ], ['macro', 'record']),
      E('play-macro', 'Play a macro', '@ a', ['5@a plays it five times.'], ['macro', 'run', 'replay']),
      E('replay-macro', 'Play the last macro again', '@ @', [
        'In Neovim, Q plays the last macro you recorded.',
      ], ['macro', 'Q']),
      E('repeat-colon', 'Repeat the last colon command', '@ :', ['Then @@ repeats it again.'], ['repeat command']),
    ],
  },
  {
    id: 'settings',
    title: 'Settings',
    entries: [
      e('number', 'Line numbers', [T(':set number')], [
        ':set nonumber turns them off, and :set number! switches. Every on-or-off setting works this way. :set nu is short for it.',
      ], ['nu', 'line numbers']),
      e('relative-number', 'Line numbers counted from the cursor', [T(':set relativenumber')], [
        'Numbers each line by how far it is from the cursor, to show the count for 5j or 3dd at a glance. With number on too, the cursor\'s line shows its real number.',
      ], ['rnu', 'relative']),
      e('ignore-case', 'Ignore case when searching', [T(':set ignorecase')], [], ['ic', 'case insensitive']),
      e('smart-case', 'Match case only for capitals', [T(':set smartcase')], [
        'With ignorecase on, a search with a capital letter in it matches case: /word finds Word, but /Word finds only Word. It isn\'t used by * and #.',
      ], ['scs', 'smartcase']),
      e('highlight-search', 'Highlight every match', [T(':set hlsearch')], [
        'Neovim does this already. :noh hides the highlighting until the next search.',
      ], ['hls', 'highlight']),
      e('paste', 'Paste without auto-indenting', [T(':set paste')], [
        'For pasting into Vim in a terminal that doesn\'t tell Vim it\'s a paste, so each line gets indented further. Most terminals now tell Vim, so it\'s rarely needed. :set nopaste turns it off again.',
        'Neovim always knows a paste, and doesn\'t need it.',
      ], ['nopaste', 'indent staircase']),
      e('spaces-for-tabs', 'Spaces instead of tabs', [T(':set expandtab')], [
        'Tab then types spaces. To make each indent four spaces:',
        code(':set expandtab tabstop=4 shiftwidth=4'),
        ':retab changes the tabs already in the file.',
      ], ['et', 'tabs', 'shiftwidth', 'tabstop', 'indent']),
      e('no-wrap', 'Stop long lines wrapping', [T(':set nowrap')], [':set wrap wraps them again.'], ['wrap']),
      e('show-whitespace', 'Show tabs and trailing spaces', [T(':set list')], [], ['whitespace', 'invisible']),
      e('show-setting', 'See a setting', [T(':set shiftwidth?')], [
        'A ? shows the setting\'s value. :set on its own lists the ones that aren\'t at their default.',
      ], []),
      e('vimrc', 'Where Vim\'s settings live', [T('~/.vimrc')], [
        'On Windows, _vimrc in your user folder. Vim 9.2 also reads ~/.config/vim/vimrc on Linux and macOS, if there\'s no ~/.vimrc or ~/.vim/vimrc.',
        'Write each setting on a line of its own, without the colon. :e $MYVIMRC opens the file in use.',
      ], ['.vimrc', '_vimrc', 'config', 'configuration', '$MYVIMRC']),
      e('vimrc-defaults', 'Keep Vim\'s defaults in a vimrc', [T('Start the vimrc with two lines')], [
        'Without a vimrc, Vim loads defaults.vim, which turns on syntax colours, shows matches while searching and more. Once you have a vimrc, it doesn\'t, unless the vimrc starts with:',
        code('unlet! skip_defaults_vim\nsource $VIMRUNTIME/defaults.vim'),
        'Neovim has those defaults built in.',
      ], ['defaults.vim']),
      e('neovim-config', 'Where Neovim\'s settings live', [T('~/.config/nvim/init.vim')], [
        'Or init.lua, written in Lua. On Windows, ~/AppData/Local/nvim/init.vim. :e $MYVIMRC opens it.',
      ], ['init.vim', 'init.lua', 'nvim', 'config']),
      e('starter-vimrc', 'A starter vimrc', [T('A few lines worth having')], [
        code('set number\nset ignorecase smartcase\nset hlsearch\nset expandtab tabstop=4 shiftwidth=4', { title: '~/.vimrc' }),
        'Works as an init.vim for Neovim too. :source $MYVIMRC loads it again after a change.',
      ], ['vimrc', 'init.vim', ':source']),
    ],
  },
];

const sheet = {
  schemaVersion: 1,
  title: 'Vim',
  description: 'How to get out, then modes, moving, editing, text objects, searching and replacing, windows, registers, macros and settings. For Vim 9.2, with notes where Neovim 0.12 differs.',
  tags: ['neovim', 'text editor', 'keyboard shortcuts', 'linux', 'developer', 'terminal'],
  sections,
};

const text = JSON.stringify(sheet, null, 2) + '\n';
const validatorPath = resolve(process.argv[2] ?? join(ROOT, 'validate.mjs'));
if (existsSync(validatorPath)) {
  const { report } = await import(pathToFileURL(validatorPath).href);
  const { lines, code: status } = report(text);
  console.log(lines.join('\n'));
  if (status !== 0) process.exit(1);
} else {
  console.log(`Not validated: no validator at ${validatorPath}`);
}
// What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
const preview = [
  'quit-without-saving', 'save-and-quit', 'word-forward', 'matching-bracket', 'find-char', 'jump-back',
  'insert', 'open-below', 'delete-line', 'undo', 'repeat', 'change-to-end', 'inner-word', 'inner-quotes',
  'search-forward', 'replace-file', 'visual-block', 'vsplit', 'record-macro', 'relative-number',
];

mkdirSync(SHEET_DIR, { recursive: true });
writeFileSync(join(SHEET_DIR, 'sheet.json'), text);
writeFileSync(join(SHEET_DIR, 'about.json'), JSON.stringify({ group: 'Computing', licence: 'CC-BY-4.0', credits: [], preview }, null, 2) + '\n');
const count = sections.reduce((n, s) => n + s.entries.length, 0);
console.log(`Wrote ${count} entries in ${sections.length} sections.`);
const withCode = sections.flatMap((s) => s.entries).filter((en) => en.detail?.some((p) => p.code));
console.log(`Code blocks in: ${withCode.map((en) => en.id).join(', ')}`);
