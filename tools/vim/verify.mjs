// Runs the sheet's examples in the Vim on this computer, and checks what they do.
//   node tools/vim/verify.mjs [vim]
// Each check starts Vim with no vimrc (vim --clean -es), puts some lines in a buffer, puts the
// cursor on a line and column, runs keys with :normal! or an Ex command, then compares the lines
// and the cursor with what the sheet says. Keys are in Vim's own notation, as in :help expr-quote:
// \<C-d> for Ctrl + d, \<Esc> for Esc.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const VIM = process.argv[2] ?? 'vim';

const P = ['one two three', 'four five six', '', 'seven eight', 'nine ten'];
// [sheet entry, description, lines, [line, col], { keys | ex | script }, expected lines or null, expected [line, col] or null]
const checks = [
  ['quit-without-saving', ':q! quits with changes', ['a'], [1, 1], { keys: 'x', script2: 'q!\ncall writefile(["not quit"], g:out)\nqa!' }, 'quit', null],
  ['quit', ':q refuses with changes (E37)', ['a'], [1, 1], { keys: 'x', script2: 'try | q | catch | call writefile([matchstr(v:exception, "E37")], g:out) | endtry\nqa!' }, 'E37', null],
  ['quit-error', ':cq quits with an error code', ['a'], [1, 1], { script: 'cq' }, 'exit1', null],
  ['save-and-quit-zz', 'ZZ with no changes quits', ['a'], [1, 1], { script: 'set nomodified', keys: 'ZZ', script2: 'call writefile(["not quit"], g:out)\nqa!' }, 'quit', null],
  ['word-forward', 'w stops at punctuation', ['foo.bar(x) next'], [1, 1], { keys: 'w' }, null, [1, 4]],
  ['word-forward', 'W skips to the next WORD', ['foo.bar(x) next'], [1, 1], { keys: 'W' }, null, [1, 12]],
  ['word-back', 'b', ['one two'], [1, 6], { keys: 'b' }, null, [1, 5]],
  ['word-end', 'e', ['one two'], [1, 1], { keys: 'e' }, null, [1, 3]],
  ['word-end', 'ge', ['one two'], [1, 6], { keys: 'ge' }, null, [1, 3]],
  ['line-start', '0', ['   indented'], [1, 8], { keys: '0' }, null, [1, 1]],
  ['line-first-char', '^', ['   indented'], [1, 8], { keys: '^' }, null, [1, 4]],
  ['line-end', '2$', ['ab', 'cdef'], [1, 1], { keys: '2$' }, null, [2, 4]],
  ['first-line', 'gg', P, [4, 3], { keys: 'gg' }, null, [1, 1]],
  ['first-line', '4gg', P, [1, 1], { keys: '4gg' }, null, [4, 1]],
  ['last-line', 'G', P, [1, 1], { keys: 'G' }, null, [5, 1]],
  ['go-to-line', ':4', P, [1, 1], { ex: '4' }, null, [4, 1]],
  ['matching-bracket', '% on a bracket', ['f(a, (b)) end'], [1, 2], { keys: '%' }, null, [1, 9]],
  ['matching-bracket', '% looks right for a bracket', ['f(a, (b)) end'], [1, 1], { keys: '%' }, null, [1, 9]],
  ['matching-bracket', '50% goes halfway', ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10'], [1, 1], { keys: '50%' }, null, [5, 1]],
  ['find-char', 'fx', ['abcxdefx'], [1, 1], { keys: 'fx' }, null, [1, 4]],
  ['find-char', '; repeats', ['abcxdefx'], [1, 1], { keys: 'fx;' }, null, [1, 8]],
  ['find-char', ', goes back', ['abcxdefx'], [1, 1], { keys: 'fx;,' }, null, [1, 4]],
  ['till-char', 'dt) keeps the bracket', ['f(abc) x'], [1, 3], { keys: 'dt)' }, ['f() x'], null],
  ['delete-till', 'df, takes the comma', ['a, b, c'], [1, 1], { keys: 'df,' }, [' b, c'], null],
  ['paragraph', '} goes to the blank line', P, [1, 1], { keys: '}' }, null, [3, 1]],
  ['set-mark', 'ma then `a', P, [2, 6], { keys: 'maG`a' }, null, [2, 6]],
  ['go-to-mark', "'a goes to the line start", ['x', '  four'], [2, 5], { keys: "maG'a" }, null, [2, 3]],
  ['jump-back', '`` goes back after G', P, [2, 6], { keys: 'G``' }, null, [2, 6]],
  ['jump-list-back', 'Ctrl-o goes back', P, [2, 6], { keys: 'G\\<C-o>' }, null, [2, 6]],
  ['last-change', '`. goes to the last change', P, [2, 6], { keys: 'xgg`.' }, null, [2, 6]],
  ['append', 'a inserts after', ['ab'], [1, 2], { keys: 'aX\\<Esc>' }, ['abX'], null],
  ['insert-line-start', 'I skips the indent', ['  ab'], [1, 4], { keys: 'IX\\<Esc>' }, ['  Xab'], null],
  ['insert-line-start', 'gI uses column 1', ['  ab'], [1, 4], { keys: 'gIX\\<Esc>' }, ['X  ab'], null],
  ['append-line-end', 'A', ['ab'], [1, 1], { keys: 'AX\\<Esc>' }, ['abX'], null],
  ['open-below', 'o', ['a', 'b'], [1, 1], { keys: 'oX\\<Esc>' }, ['a', 'X', 'b'], null],
  ['open-above', 'O', ['a', 'b'], [2, 1], { keys: 'OX\\<Esc>' }, ['a', 'X', 'b'], null],
  ['insert-last-place', 'gi', ['abc', 'def'], [1, 2], { keys: 'iX\\<Esc>jgiY\\<Esc>' }, ['aXYbc', 'def'], null],
  ['replace-mode', 'R types over', ['abcd'], [1, 1], { keys: 'RXY\\<Esc>' }, ['XYcd'], null],
  ['insert-delete-word', 'Ctrl-w deletes a word', ['one two'], [1, 7], { keys: 'a\\<C-w>X\\<Esc>' }, ['one X'], null],
  ['insert-delete-word', 'Ctrl-u deletes to the line start', ['one two'], [1, 7], { keys: 'a\\<C-u>X\\<Esc>' }, ['X'], null],
  ['insert-register', 'Ctrl-r " pastes the last yank', ['word', ''], [1, 1], { keys: 'yiwjA\\<C-r>"\\<Esc>' }, ['word', 'word'], null],
  ['complete-word', 'Ctrl-n completes', ['something', ''], [2, 1], { keys: 'isom\\<C-n>\\<Esc>' }, ['something', 'something'], null],
  ['insert-one-command', 'Ctrl-o runs one command', ['abc'], [1, 1], { keys: 'i\\<C-o>$X\\<Esc>' }, ['abcX'], null],
  ['delete-char', 'x', ['abc'], [1, 1], { keys: 'x' }, ['bc'], null],
  ['delete-char', 'X', ['abc'], [1, 2], { keys: 'X' }, ['bc'], null],
  ['delete-char', '5x', ['abcdefg'], [1, 1], { keys: '5x' }, ['fg'], null],
  ['replace-char', 'rx', ['abc'], [1, 1], { keys: 'rx' }, ['xbc'], [1, 1]],
  ['delete-line', 'dd then p swaps lines', ['a', 'b', 'c'], [1, 1], { keys: 'ddp' }, ['b', 'a', 'c'], null],
  ['delete-to-end', 'D', ['abcdef'], [1, 3], { keys: 'D' }, ['ab'], null],
  ['copy-line', 'yy then p', ['a', 'b'], [1, 1], { keys: 'yyp' }, ['a', 'a', 'b'], null],
  ['copy-line', 'Y copies the line in Vim', ['abc', 'x'], [1, 2], { keys: 'Yjp' }, ['abc', 'x', 'abc'], null],
  ['paste-after', '3p', ['a'], [1, 1], { keys: 'yy3p' }, ['a', 'a', 'a', 'a'], null],
  ['paste-after', 'part of a line goes after the cursor', ['ab'], [1, 1], { keys: 'ylp' }, ['aab'], null],
  ['paste-before', 'P puts a line above', ['a', 'b'], [2, 1], { keys: 'yykP' }, ['b', 'a', 'b'], null],
  ['undo', 'u', ['abc'], [1, 1], { keys: 'xxu' }, ['bc'], null],
  ['undo', 'U undoes the line', ['abc'], [1, 1], { keys: 'xxU' }, ['abc'], null],
  ['redo', 'Ctrl-r', ['abc'], [1, 1], { keys: 'xu\\<C-r>' }, ['bc'], null],
  ['repeat', '. repeats ciw', ['one two'], [1, 1], { keys: 'ciwnew\\<Esc>w.' }, ['new new'], null],
  ['join-lines', 'J adds a space, drops the indent', ['a', '    b'], [1, 1], { keys: 'J' }, ['a b'], null],
  ['join-lines', 'gJ joins as is', ['a', '    b'], [1, 1], { keys: 'gJ' }, ['a    b'], null],
  ['switch-case', '~~~', ['abcd'], [1, 1], { keys: '~~~' }, ['ABCd'], null],
  ['switch-case', 'g~w', ['abc Def'], [1, 1], { keys: 'g~w' }, ['ABC Def'], null],
  ['switch-case', 'gUw', ['abc def'], [1, 1], { keys: 'gUw' }, ['ABC def'], null],
  ['switch-case', 'guw', ['ABC DEF'], [1, 1], { keys: 'guw' }, ['abc DEF'], null],
  ['change-line', 'cc', ['  abc', 'x'], [1, 3], { keys: 'ccX\\<Esc>' }, ['X', 'x'], null],
  ['change-line', 'cc keeps the indent with autoindent', ['  abc', 'x'], [1, 3], { script: 'set autoindent', keys: 'ccX\\<Esc>' }, ['  X', 'x'], null],
  ['change-line', 'S', ['abc', 'x'], [1, 2], { keys: 'SX\\<Esc>' }, ['X', 'x'], null],
  ['change-to-end', 'C', ['abcdef'], [1, 3], { keys: 'CX\\<Esc>' }, ['abX'], null],
  ['substitute-char', 's', ['abc'], [1, 1], { keys: 'sX\\<Esc>' }, ['Xbc'], null],
  ['swap-chars', 'xp', ['teh'], [1, 2], { keys: 'xp' }, ['the'], null],
  ['indent-line', '>> and <<', ['a'], [1, 1], { script: 'set shiftwidth=4', keys: '>>' }, ['    a'], null],
  ['indent-line', '3>>', ['a', 'b', 'c'], [1, 1], { script: 'set shiftwidth=2', keys: '3>>' }, ['  a', '  b', '  c'], null],
  ['reindent', 'gg=G re-indents C', ['int f() {', 'return 1;', '}'], [1, 1], { script: 'set cindent shiftwidth=4 expandtab', keys: 'gg=G' }, ['int f() {', '    return 1;', '}'], null],
  ['operator-motion', 'c$', ['abcdef'], [1, 3], { keys: 'c$X\\<Esc>' }, ['abX'], null],
  ['copy-paragraph', 'y} then P', P, [1, 1], { keys: 'y}P' }, ['one two three', 'four five six', 'one two three', 'four five six', '', 'seven eight', 'nine ten'], null],
  ['delete-word', 'dw', ['one two three'], [1, 1], { keys: 'dw' }, ['two three'], null],
  ['delete-to-file-end', 'dG', P, [2, 1], { keys: 'dG' }, ['one two three'], null],
  ['delete-to-file-end', 'dgg', P, [2, 1], { keys: 'dgg' }, ['', 'seven eight', 'nine ten'], null],
  ['count', '3dd', P, [1, 1], { keys: '3dd' }, ['seven eight', 'nine ten'], null],
  ['count', 'd3w', ['a b c d e'], [1, 1], { keys: 'd3w' }, ['d e'], null],
  ['count', '3dw', ['a b c d e'], [1, 1], { keys: '3dw' }, ['d e'], null],
  ['inner-word', 'ciw from the middle', ['say hello now'], [1, 7], { keys: 'ciwbye\\<Esc>' }, ['say bye now'], null],
  ['a-word', 'daw closes up', ['say hello now'], [1, 7], { keys: 'daw' }, ['say now'], null],
  ['a-word', 'daW takes a WORD', ['say a.b(c) now'], [1, 6], { keys: 'daW' }, ['say now'], null],
  ['a-paragraph', 'dap takes the blank line', P, [1, 1], { keys: 'dap' }, ['seven eight', 'nine ten'], null],
  ['a-paragraph', 'yip leaves it', P, [1, 1], { keys: 'yipGp' }, [...P, 'one two three', 'four five six'], null],
  ['inner-quotes', 'ci" inside', ['x = "abc" + 1'], [1, 7], { keys: 'ci"new\\<Esc>' }, ['x = "new" + 1'], null],
  ['inner-quotes', 'ci" from before the quotes', ['x = "abc" + 1'], [1, 1], { keys: 'ci"new\\<Esc>' }, ['x = "new" + 1'], null],
  ['inner-quotes', "ci' and ci`", ["a 'b' `c`"], [1, 1], { keys: "ci'X\\<Esc>ci`Y\\<Esc>" }, ["a 'X' `Y`"], null],
  ['a-quotes', 'da" takes the space after', ['x = "abc" + 1'], [1, 6], { keys: 'da"' }, ['x = + 1'], null],
  ['inner-brackets', 'ci( from inside nested brackets', ['f(a, (b), c)'], [1, 4], { keys: 'ci(X\\<Esc>' }, ['f(X)'], null],
  ['inner-brackets', 'ci( picks the nearest pair', ['f(a, (b), c)'], [1, 7], { keys: 'ci(X\\<Esc>' }, ['f(a, (X), c)'], null],
  ['inner-brackets', 'ib', ['f(abc)'], [1, 3], { keys: 'cibX\\<Esc>' }, ['f(X)'], null],
  ['a-brackets', 'da(', ['f(a, b) x'], [1, 3], { keys: 'da(' }, ['f x'], null],
  ['inner-braces', 'ci{', ['if {a} [b] <c>'], [1, 5], { keys: 'ci{X\\<Esc>' }, ['if {X} [b] <c>'], null],
  ['inner-braces', 'ci[ and ci<', ['if {a} [b] <c>'], [1, 9], { keys: 'ci[X\\<Esc>f<ci<Y\\<Esc>' }, ['if {a} [X] <Y>'], null],
  ['inner-tag', 'cit', ['<p>Hi <b>there</b></p>'], [1, 11], { keys: 'citX\\<Esc>' }, ['<p>Hi <b>X</b></p>'], null],
  ['inner-tag', 'dat', ['<p>Hi <b>there</b></p>'], [1, 11], { keys: 'dat' }, ['<p>Hi </p>'], null],
  ['search-forward', '/ with \\.', ['axb a.b'], [1, 1], { keys: '/a\\\\.b\\<CR>' }, null, [1, 5]],
  ['next-match', 'n wraps to the top', ['cat', 'dog', 'cat'], [3, 1], { keys: '/cat\\<CR>' }, null, [1, 1]],
  ['next-match', 'N goes back', ['cat', 'cat', 'cat'], [2, 1], { keys: '/cat\\<CR>N' }, null, [2, 1]],
  ['search-word', '* finds whole words', ['cat category cat'], [1, 1], { keys: '*' }, null, [1, 14]],
  ['search-word', 'g* finds it in longer words', ['cat category cat'], [1, 1], { keys: 'g*' }, null, [1, 5]],
  ['search-word', '# searches backward', ['cat x cat y cat'], [1, 13], { keys: '#' }, null, [1, 7]],
  ['whole-word', '/\\<cat\\>', ['category cat'], [1, 1], { keys: '/\\\\<cat\\\\>\\<CR>' }, null, [1, 10]],
  ['search-case', '\\c ignores case', ['x Word'], [1, 1], { keys: '/word\\\\c\\<CR>' }, null, [1, 3]],
  ['replace-line', ':s/old/new/', ['old old', 'old'], [1, 1], { ex: 's/old/new/' }, ['new old', 'old'], null],
  ['replace-line', ':s/old/new/g', ['old old', 'old'], [1, 1], { ex: 's/old/new/g' }, ['new new', 'old'], null],
  ['replace-file', ':%s/old/new/g', ['old old', 'old'], [1, 1], { ex: '%s/old/new/g' }, ['new new', 'new'], null],
  ['replace-file', ':%s without g', ['old old', 'old old'], [1, 1], { ex: '%s/old/new/' }, ['new old', 'new old'], null],
  ['replace-confirm', 'c flag with y n a', ['a a a a'], [1, 1], { keys: ':%s/a/b/gc\\<CR>yna', typed: true }, ['b a b b'], null],
  ['replace-confirm', 'c flag with l', ['a a a a'], [1, 1], { keys: ':%s/a/b/gc\\<CR>nl', typed: true }, ['a b a a'], null],
  ['replace-confirm', 'c flag with q', ['a a a a'], [1, 1], { keys: ':%s/a/b/gc\\<CR>yq', typed: true }, ['b a a a'], null],
  ['replace-range', ':2,3s', ['a', 'a', 'a', 'a'], [1, 1], { ex: '2,3s/a/b/g' }, ['a', 'b', 'b', 'a'], null],
  ['replace-range', "visual : gives '<,'>", ['a', 'a', 'a'], [1, 1], { keys: "Vj:s/a/b/\\<CR>" }, ['b', 'b', 'a'], null],
  ['replace-last-search', ':%s//new/g', ['cat dog cat'], [1, 1], { script: 'let @/ = "cat"', ex: '%s//bird/g' }, ['bird dog bird'], null],
  ['replace-match', ':%s/cat/&s/g', ['cat and cat'], [1, 1], { ex: '%s/cat/&s/g' }, ['cats and cats'], null],
  ['replace-match', '\\1', ['john smith'], [1, 1], { ex: '%s/\\(\\w\\+\\) \\(\\w\\+\\)/\\2 \\1/' }, ['smith john'], null],
  ['replace-slashes', ':%s#/usr/local#/opt#g', ['/usr/local/bin'], [1, 1], { ex: '%s#/usr/local#/opt#g' }, ['/opt/bin'], null],
  ['repeat-replace', '& forgets g in Vim', ['a a', 'a a'], [1, 1], { keys: ':s/a/b/g\\<CR>j&' }, ['b b', 'b a'], null],
  ['repeat-replace', ':&& keeps g', ['a a', 'a a'], [1, 1], { keys: ':s/a/b/g\\<CR>j:&&\\<CR>' }, ['b b', 'b b'], null],
  ['repeat-replace', 'g& on every line', ['a a', 'a a', 'a'], [1, 1], { keys: ':s/a/b/\\<CR>g&' }, ['b b', 'b a', 'b'], null],
  ['delete-matching-lines', ':g/pattern/d', ['TODO a', 'b', 'TODO c'], [1, 1], { ex: 'g/TODO/d' }, ['b'], null],
  ['delete-matching-lines', ':v/pattern/d', ['TODO a', 'b', 'TODO c'], [1, 1], { ex: 'v/TODO/d' }, ['TODO a', 'TODO c'], null],
  ['visual-chars', 'v then d', ['abcdef'], [1, 2], { keys: 'vlld' }, ['aef'], null],
  ['visual-lines', 'V then d', ['a', 'b', 'c'], [1, 1], { keys: 'Vjd' }, ['c'], null],
  ['visual-block', 'Ctrl-v then d', ['abc', 'def'], [1, 1], { keys: '\\<C-v>jd' }, ['bc', 'ef'], null],
  ['visual-block', 'Ctrl-q does the same', ['abc', 'def'], [1, 1], { keys: '\\<C-q>jd' }, ['bc', 'ef'], null],
  ['visual-other-end', 'o', ['abcdef'], [1, 3], { keys: 'vlohd' }, ['aef'], null],
  ['visual-reselect', 'gv', ['abcdef'], [1, 1], { keys: 'vl\\<Esc>$gvd' }, ['cdef'], null],
  ['visual-indent', '> then .', ['a', 'b'], [1, 1], { script: 'set shiftwidth=2', keys: 'Vj>.' }, ['    a', '    b'], null],
  ['visual-case', 'U and u', ['abc def'], [1, 1], { keys: 'veUwve~' }, ['ABC DEF'], null],
  ['visual-comment', 'Ctrl-v I // Esc', ['a', 'b', 'c'], [1, 1], { keys: '\\<C-v>jjI// \\<Esc>' }, ['// a', '// b', '// c'], null],
  ['visual-comment', 'uncomment with Ctrl-v and d', ['// a', '// b'], [1, 1], { keys: '\\<C-v>jlld' }, ['a', 'b'], null],
  ['visual-comment', 'gcc and gc with the comment package', ['a', 'b', 'c'], [1, 1], { script: 'packadd comment\nset commentstring=//\\ %s', keys: 'gccjVjgc', typed: true }, ['// a', '// b', '// c'], null],
  ['visual-append-block', 'Ctrl-v $ A', ['a', 'bbb'], [1, 1], { keys: '\\<C-v>j$A;\\<Esc>' }, ['a;', 'bbb;'], null],
  ['sort', ':sort', ['b', 'a', 'c'], [1, 1], { ex: 'sort' }, ['a', 'b', 'c'], null],
  ['sort', ':sort u', ['b', 'a', 'b'], [1, 1], { ex: 'sort u' }, ['a', 'b'], null],
  ['sort', ':sort n', ['10', '9', '100'], [1, 1], { ex: 'sort n' }, ['9', '10', '100'], null],
  ['sort', 'V then :sort', ['c', 'b', 'a'], [1, 1], { keys: 'Vj:sort\\<CR>' }, ['b', 'c', 'a'], null],
  ['shell-command', ':%!sort', ['b', 'a'], [1, 1], { ex: '%!sort' }, ['a', 'b'], null],
  ['insert-file', ':r !echo', ['a'], [1, 1], { ex: 'r !echo hi' }, ['a', 'hi'], null],
  ['register-copy', '"ayy then "ap', ['a', 'b'], [1, 1], { keys: '"ayyj"ap' }, ['a', 'b', 'a'], null],
  ['register-copy', '"Ayy adds', ['a', 'b'], [1, 1], { keys: '"ayyj"AyyG"ap' }, ['a', 'b', 'a', 'b'], null],
  ['paste-last-copy', '"0p after a delete', ['keep', 'gone', ''], [1, 1], { keys: 'yyjddj"0p' }, ['keep', '', 'keep'], null],
  ['black-hole', '"_dd keeps the last copy', ['keep', 'gone'], [1, 1], { keys: 'yyj"_ddp' }, ['keep', 'keep'], null],
  ['record-macro', 'qa ... q, then @a and 2@a', ['1', '1', '1', '1'], [1, 1], { keys: 'qaA!\\<Esc>jq@a2@a' }, ['1!', '1!', '1!', '1!'], null],
  ['replay-macro', '@@', ['1', '1', '1'], [1, 1], { keys: 'qaA!\\<Esc>jq@a@@' }, ['1!', '1!', '1!'], null],
  ['repeat-colon', '@:', ['a', 'a'], [1, 1], { keys: ':s/a/b/\\<CR>j@:' }, ['b', 'b'], null],
  ['spaces-for-tabs', 'expandtab', ['a'], [1, 1], { script: 'set expandtab tabstop=4 shiftwidth=4', keys: 'i\\<Tab>\\<Esc>' }, ['    a'], null],
  ['quit-zq', 'ZQ quits with changes', ['a'], [1, 1], { keys: 'xZQ', script2: 'call writefile(["not quit"], g:out)\nqa!' }, 'quit', null],
  ['help', 'the help topics exist', [''], [1, 1], { script: 'let g:r = []\nfor t in ["dd", ":wq", "\'number\'", ":Tutor", "package-comment"] | try | exe "help " .. t | call add(g:r, "ok") | catch | call add(g:r, t) | endtry | endfor\nhelpclose\ncall setline(1, g:r)' }, ['ok', 'ok', 'ok', 'ok', 'ok'], null],
  ['number', ':set number! switches', [''], [1, 1], { script: 'set number!\ncall setline(1, string(&number))\nset number!\ncall setline(2, string(&number))' }, ['1', '0'], null],
  ['starter-vimrc', 'the starter vimrc loads', [''], [1, 1], { script: `call writefile(${JSON.stringify(['set number', 'set ignorecase smartcase', 'set hlsearch', 'set expandtab tabstop=4 shiftwidth=4'])}, g:out .. '.vim')\nexe 'source ' .. g:out .. '.vim'\ncall setline(1, string([&nu, &ic, &scs, &hls, &et, &ts, &sw]))` }, ['[1, 1, 1, 1, 1, 4, 4]'], null],
  ['vimrc-defaults', 'the two lines load defaults.vim', [''], [1, 1], { script: 'set noincsearch\nlet skip_defaults_vim = 1\nunlet! skip_defaults_vim\nsource $VIMRUNTIME/defaults.vim\ncall setline(1, string(&incsearch))' }, ['1'], null],
  ['split', ':sp, :vsp, Ctrl-w q and Ctrl-w o', [''], [1, 1], { script: 'let g:r = []\nsp\nvsp\ncall add(g:r, winnr("$"))\nexe "normal! \\<C-w>q"\ncall add(g:r, winnr("$"))\nsp\nsp\nexe "normal! \\<C-w>o"\ncall add(g:r, winnr("$"))\ncall setline(1, string(g:r))' }, ['[3, 2, 1]'], null],
  ['tab-next', 'gt, gT, 3gt and :tabo', [''], [1, 1], { script: 'set hidden\nlet g:r = []\ntabnew\ntabnew\nexe "normal! gt"\ncall add(g:r, tabpagenr())\nexe "normal! gT"\ncall add(g:r, tabpagenr())\nexe "normal! 3gt"\ncall add(g:r, tabpagenr())\ntabo\ncall add(g:r, tabpagenr("$"))\ncall setline(1, string(g:r))' }, ['[1, 3, 3, 1]'], null],
  ['next-buffer', ':bn refuses with unsaved changes, unless hidden', ['x'], [1, 1], { script: 'let g:r = []\nbadd other\ntry | bn | call add(g:r, "moved") | catch | call add(g:r, matchstr(v:exception, "E37")) | endtry\nset hidden\nbn\ncall add(g:r, bufname())\nb #\ncall setline(1, string(g:r))' }, ["['E37', 'other']"], null],
  ['switch-buffer', ':b with part of a name', [''], [1, 1], { script: 'set hidden\nbadd longname.txt\nb longn\nlet g:n = bufname()\nb #\ncall setline(1, g:n)' }, ['longname.txt'], null],
  ['spaces-for-tabs', ':retab', ['\ta'], [1, 1], { script: 'set expandtab tabstop=4', ex: 'retab' }, ['    a'], null],
];

const dir = mkdtempSync(join(tmpdir(), 'vim-checks-'));
// A " in keys is escaped for Vim's double-quoted string, unless it already is.
const esc = (keys) => keys.replace(/(?<!\\)"/g, '\\"');
let failed = 0;
for (const [id, what, lines, [line, col], run, want, cursor] of checks) {
  const out = join(dir, 'out.json');
  rmSync(out, { force: true });
  const report = `call writefile([json_encode({'lines': getline(1, '$'), 'cursor': [line('.'), col('.')]})], g:out)`;
  const script = [
    `let g:out = ${JSON.stringify(out)}`,
    `call setline(1, ${JSON.stringify(lines)})`,
    `call cursor(${line}, ${col})`,
    run.script ?? '',
  ];
  if (run.typed) {
    // Typed into Vim in a terminal, after it starts: some keys need that, such as the answers
    // to :s///c, and the comment package's mappings.
    script.push(`func Done()\n  ${report}\n  qa!\nendfunc`,
      `call feedkeys("${esc(run.keys)}:\\<C-u>call Done()\\<CR>", "t")`);
  } else {
    script.push(run.keys ? `call feedkeys("${esc(run.keys)}", "${run.remap ? '' : 'n'}tx")` : '',
      run.ex ?? '', run.script2 ?? '', report, 'qa!');
  }
  writeFileSync(join(dir, 'check.vim'), script.join('\n'));
  const vimArgs = ['--clean', '-N', ...(run.typed ? [] : ['-es']), '-S', join(dir, 'check.vim')];
  // script(1) gives Vim a terminal. Its arguments differ on macOS and Linux.
  const [cmd, args] = !run.typed ? [VIM, vimArgs]
    : process.platform === 'darwin' ? ['script', ['-q', '/dev/null', VIM, ...vimArgs]]
      : ['script', ['-qec', [VIM, ...vimArgs].join(' '), '/dev/null']];
  let status = 0;
  try {
    execFileSync(cmd, args, { stdio: 'ignore', timeout: 10000 });
  } catch (err) {
    status = err.status ?? -1;
  }
  let got;
  try { got = readFileSync(out, 'utf8').trim(); } catch { got = null; }
  let ok;
  if (want === 'quit') ok = got === null && status === 0;
  else if (want === 'exit1') ok = status === 1;
  else if (want === 'E37') ok = got === 'E37';
  else {
    const res = got && JSON.parse(got);
    ok = !!res && (!want || JSON.stringify(res.lines) === JSON.stringify(want))
      && (!cursor || JSON.stringify(res.cursor) === JSON.stringify(cursor));
  }
  if (!ok) {
    failed++;
    console.log(`FAIL ${id}: ${what}\n  got ${got} (exit ${status})\n  want ${JSON.stringify(want)} ${JSON.stringify(cursor)}`);
  }
}
rmSync(dir, { recursive: true, force: true });
console.log(`${checks.length - failed} of ${checks.length} checks pass, with ${execFileSync(VIM, ['--version']).toString().split('\n')[0]}.`);
if (failed) process.exitCode = 1;
