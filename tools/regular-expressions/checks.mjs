// Syntax checks for the regex sheet, run by verify.mjs against real engines.
// Each check names the flavours it tests (see FLAVOURS), a pattern, a subject, and
// the expected first match: a string, null for no match, or ERR if the engine
// should refuse the pattern. Options: f (JavaScript flags), g (group number to
// return instead of the whole match; not for grep), r (replacement: want is then
// the subject with every match replaced), why (shown when a check fails).
//
// Only some flavours can be run here: PCRE2 (through grep -P), Perl, JavaScript,
// .NET, and GNU grep and sed for POSIX. Python, Java, Ruby, Go and Rust were
// checked against their documentation.
//
// grep -P isn't plain PCRE2: GNU grep sets DOLLAR_ENDONLY, turns on UCP but keeps
// \d to ASCII, and splits its input at NUL bytes with -z. Checks that depend on
// those use Perl instead. In Perl, \Q…\E is part of string interpolation, so it
// can't be checked with a pattern held in a variable.
export const ERR = Symbol('error');

const FLAVOURS = {
  P: ['pcre2', 'perl'], PC: ['pcre2'], PL: ['perl'], JS: ['js'], N: ['dotnet'],
  E: ['ere'], B: ['bre'], SE: ['sed-ere'], SB: ['sed-bre'],
};
const R = String.raw;
export const checks = [];
function t(codes, p, s, want, opts = {}) {
  const engines = codes.split(' ').flatMap((code) => {
    if (!FLAVOURS[code]) throw new Error(`no flavour ${code}`);
    return FLAVOURS[code];
  });
  checks.push({ engines, p, s, want, ...opts });
}
const MOD = 'P JS N';
const BS = '\\';

// Characters and escapes
t(`${MOD} E B`, R`c.t`, 'a c t', 'c t');
t('JS', R`a.b`, 'a\rb', null, { why: 'the dot skips \\r in JavaScript' });
t('N', R`a.b`, 'a\rb', 'a\rb');
t('SE', R`a.b`, 'a\nb', 'X', { r: 'X', why: 'sed -z: the dot matches a newline' });
t(`${MOD} E`, R`3\.14`, '3514 3.14', '3.14');
t(`${MOD} E`, R`\. \* \+ \? \( \[ \{ \| \\`, '. * + ? ( [ { | ' + BS, '. * + ? ( [ { | ' + BS);
t('B', R`\. \* \[ \\ ( ) { } + ? |`, '. * [ ' + BS + ' ( ) { } + ? |', '. * [ ' + BS + ' ( ) { } + ? |');
t(MOD, R`\n\r\t`, 'a\n\r\tb', '\n\r\t');
t('E', R`\t`, '\t', null, { why: 'grep has no \\t' });
t('SE', R`\t`, 'a\tb', 'a b', { r: ' ' });
t('N', R`\f\v\a\e\cJ`, '\f\v\x07\x1b\n', '\f\v\x07\x1b\n');
t('P', R`\f\a\e\cJ`, '\f\x07\x1b\n', '\f\x07\x1b\n');
t('P', R`\v`, '\n', '\n', { why: '\\v is vertical space in PCRE' });
t('JS', R`\f\v\cJ`, '\f\v\n', '\f\v\n');
t('JS', R`\a`, '\x07', ERR, { f: 'u' });
t('JS', R`\e`, '\x1b', ERR, { f: 'u' });
t('SE', R`\f\v\a\cJ`, 'x\f\v\x07\ny', 'xy', { r: '' });
t(MOD, R`\x41`, 'A', 'A');
t('SE', R`\x41`, 'A', 'b', { r: 'b' });
t('P', R`\x{263A}`, '☺', '☺');
t('P', R`\N{U+263A}`, '☺', '☺');
t('JS', BS + 'u263A' + BS + 'u{1F600}', '☺😀', '☺😀', { f: 'u' });
t('JS', BS + 'u{1F600}', '😀', '😀', { f: 'v' });
t('N', BS + 'u263A', '☺', '☺');
t('N', BS + 'uD83D' + BS + 'uDE00', '😀', '😀');
t('P', R`\101\o{101}`, 'AA', 'AA');
t('PL', R`\0`, 'a\0', '\0');
t('JS', R`\0`, '\0', '\0', { f: 'u' });
t('JS', R`\101`, 'A', 'A');
t('JS', R`\101`, 'A', ERR, { f: 'u' });
t('N', R`\101\0`, 'A\0', 'A\0');
t('SE', R`\o101\d065`, 'AA', 'b', { r: 'b' });
t('PL', R`\N{EM DASH}`, '—', '—');
t('PC', R`\N{EM DASH}`, '—', ERR);
t('JS', R`\N{EM DASH}`, '—', ERR, { f: 'u' });
t('N', R`\N{EM DASH}`, '—', ERR);
t('PC', R`\Q1+1=2\E`, '1+1=2', '1+1=2');
t('JS', R`\Q1+1\E`, '1+1', ERR, { f: 'u' });
t('N', R`\Q1+1\E`, '1+1', ERR);

// Character classes
t(`${MOD} E B`, R`gr[ae]y`, 'grey', 'grey');
t(`${MOD} E B`, R`[.*]`, 'a*', '*');
t(`${MOD} E B`, R`[^,]*`, 'ab,c', 'ab');
t(`${MOD} E`, R`[a-z-]+`, 'ab-c!', 'ab-c');
t(`${MOD} E B`, R`[A-z]`, '_', '_');
t(MOD, R`[\]\\^-]+`, ']' + BS + '^-', ']' + BS + '^-');
t('E', R`[]^-]+`, ']^-', ']^-');
t('B', R`[]^-]*`, ']^-', ']^-');
t('E B', R`[\]`, BS, BS, { why: '\\ is literal in POSIX brackets' });
t('JS', R`[a-d[m-p]]`, 'n', 'n', { f: 'v' });
t('P', R`(?[ [a-d] + [m-p] ])`, 'xn', 'n');
t('N', R`[a-d[m-p]]`, 'n', null, { why: 'not a union in .NET' });
t('JS', R`[[a-z]&&[def]]`, 'abe', 'e', { f: 'v' });
t('JS', R`[a-z&&[def]]`, 'abe', ERR, { f: 'v' });
t('P', R`(?[ [a-z] & [def] ])`, 'abe', 'e');
t('N', R`[a-z-[^def]]`, 'abe', 'e');
t('JS', R`[[a-z]--[aeiou]]`, 'ab', 'b', { f: 'v' });
t('JS', R`[a-z--[aeiou]]`, 'ab', ERR, { f: 'v' });
t('N', R`[a-z-[aeiou]]`, 'ab', 'b');
t('P', R`(?[ [a-z] - [aeiou] ])`, 'ab', 'b');
t(MOD, R`(?![aeiou])[a-z]`, 'ab', 'b');
t('P', R`(?[ [a-g] ^ [b-h] ])`, 'cdh', 'h');
t('JS', R`[\q{abc|d}x]`, 'zabc', 'abc', { f: 'v' });
t(MOD, R`[\b]`, 'a\bb', '\b');
t(MOD, R`\x08`, '\b', '\b');
t('E B', R`[[.-.]]`, '-', '-');
t('P', R`[[.-.]]`, '-', ERR);
t('E B', R`[[=e=]]`, 'e', 'e');
t('P', R`[[=e=]]`, 'e', ERR);

// Shorthand classes
t(MOD, R`\d{3}`, 'ab1234', '123');
t('E', R`\d`, '5', null, { why: 'GNU grep has no \\d' });
t('E', R`[[:digit:]]+`, 'a42', '42');
t('B', R`[[:digit:]]\{1,\}`, 'a42', '42');
t(MOD, R`\D+`, '12ab3', 'ab');
t(MOD, R`\w+`, '-ab_1-', 'ab_1');
t('JS', R`\w`, 'é', null, { f: 'u' });
t('N PL', R`\w`, 'é', 'é');
t('E', R`\w+`, '-ab_1-', 'ab_1');
t('B', R`\w\+`, '-ab_1-', 'ab_1');
t(MOD, R`\W`, 'ab_1-', '-');
t('E B', R`\W`, 'ab_1-', '-');
t(MOD, R`\s+`, 'a \t\n\r\f\vb', ' \t\n\r\f\v');
t('JS N PL', R`\s`, 'a ', ' ');
t('E B', R`\s`, 'a b', ' ');
t(MOD, R`\S+`, '  ab, ', 'ab,');
t('E', R`\S+`, '  ab, ', 'ab,');
t('B', R`\S\+`, '  ab, ', 'ab,');
t('P', R`\h+`, 'a \t b', ' \t ');
t('P', R`\H`, ' a', 'a');
t('JS N', R`[^\S\r\n]+`, 'a \t\nb', ' \t');
t('JS', R`\h`, 'a', ERR, { f: 'u' });
t('N', R`\h`, 'a', ERR);
t('E', R`[[:blank:]]+`, 'a \tb', ' \t');
t('B', R`[[:blank:]]\{1,\}`, 'a \tb', ' \t');
t('P', R`\v+`, 'a\n\r\f\x0Bb', '\n\r\f\x0B');
t('P', R`\V`, '\na', 'a');
t('JS N', R`\v`, '\n\x0B', '\x0B', { why: '\\v is only a vertical tab' });
t('P E', R`[[:xdigit:]]+`, 'xA0fg', 'A0f');
t('B', R`[[:xdigit:]]*f`, 'xA0fg', 'A0f');
t('P', R`\N+`, 'ab\ncd', 'ab');
t('P', R`(?s)\N+`, 'ab\ncd', 'ab');
t('JS N', R`[^\n]+`, 'ab\ncd', 'ab');
t('P', R`\X`, 'éx', 'é');
t('JS', R`\X`, 'a', ERR, { f: 'u' });
t('N', R`\X`, 'a', ERR);
t('PC', R`\C`, 'a', 'a');
t('PL', R`\C`, 'a', ERR);
t('JS', R`\C`, 'a', ERR, { f: 'u' });
t('JS', R`\d`, '٣', null, { f: 'u' });
t('N', R`\d`, '٣', '٣');
t('PL', R`\d`, '٣', '٣', { why: 'Perl\'s \\d is Unicode' });

// POSIX classes
for (const [name, yes, no] of [['alpha', 'b', '1'], ['alnum', '7', '-'], ['digit', '7', 'a'], ['upper', 'B', 'b'],
  ['lower', 'b', 'B'], ['space', '\t', 'a'], ['blank', '\t', '\n'], ['punct', '~', 'a'], ['graph', '!', ' '],
  ['print', ' ', '\x07'], ['cntrl', '\x07', 'a'], ['xdigit', 'f', 'g']]) {
  t('P E B', `[[:${name}:]]`, no + yes, yes);
  t('JS N', `[[:${name}:]]`, yes, null, { why: 'accepted, but read as an ordinary class' });
}
t('JS N', '[!-/:-@\\[-`{-~]+', 'a!/:@[`{~b', '!/:@[`{~');
t('JS N', R`[!-~]+`, ' a!~ ', 'a!~');
t('JS N', R`[ -~]+`, '\x07a b\x07', 'a b');
t('P', R`[[:word:]]+`, '-ab_1-', 'ab_1');
t('E B', R`[[:word:]]`, 'a', ERR);
t('P', R`[[:ascii:]]`, 'éa', 'a');
t('P', R`[[:^ascii:]]`, 'aé', 'é');
t('E B', R`[[:ascii:]]`, 'a', ERR);
t('P', R`[[:^alpha:]]`, 'ab1', '1');
t('E B', R`[^[:alpha:]]`, 'ab1', '1');

// Unicode
t('P N', R`\p{L}+`, '1éж', 'éж');
t('JS', R`\p{L}+`, '1éж', 'éж', { f: 'u' });
t('JS', R`\p{L}`, 'a', null, { why: 'without u, \\p is just p' });
t('P', R`\pL`, '1a', 'a');
t('N', R`\pL`, 'a', ERR);
t('P N', R`\P{L}`, 'a1', '1');
t('P', R`\p{Greek}`, 'aα', 'α');
t('JS', R`\p{Script=Greek}`, 'aα', 'α', { f: 'u' });
t('JS', R`\p{sc=Greek}`, 'aα', 'α', { f: 'u' });
t('JS', R`\p{Greek}`, 'aα', ERR, { f: 'u' });
t('N', R`\p{IsGreek}`, 'aα', 'α');
t('N', R`\p{Greek}`, 'aα', ERR);
t('PL', R`a\b{gcb}`, 'ab', 'a');

// Anchors
t('P N', R`\Acat`, 'cat cat', 'cat');
t('JS', R`\Acat`, 'cat', ERR, { f: 'u', why: 'JavaScript has no \\A' });
t('E B', R`^cat`, 'cat', 'cat');
t('P N', R`a\z`, 'a\n', null);
t('PL N', R`a\Z`, 'a\n', 'a');
t('PL N', R`a$`, 'a\n', 'a');
t('JS', R`a$`, 'a\n', null);
t('JS', R`a\n?$`, 'a\n', 'a\n');
t('P N', R`(?m)^#.*`, 'x\n# y', '# y');
t('JS', R`^#.*`, 'x\n# y', '# y', { f: 'm' });
t('P N', R`(?m)\s+$`, 'a  \nb', '  ');
t('JS', R`\s+$`, 'a  \nb', '  ', { f: 'm' });
t(`${MOD} E B`, R`\bcat\b`, 'concatenate cat', 'cat');
t(`${MOD} E B`, R`\Bcat\B`, 'cat concatenate', 'cat');
t('E B', R`\<cat\>`, 'concatenate cat', 'cat');
t('PC', R`[[:<:]]cat[[:>:]]`, 'concatenate cat', 'cat');
t(MOD, R`\b(?=\w)cat\b(?<=\w)`, 'concatenate cat', 'cat');
t('P N', R`\G\d`, '12a3', '1');
t('JS', R`\d`, 'a1', null, { f: 'y' });
t('JS', R`\G`, 'a', ERR, { f: 'u' });

// Repeats
t(`${MOD} E B`, R`ab*c`, 'xac', 'ac');
t(MOD, R`\d+`, 'a2026', '2026');
t('E', R`[0-9]+`, 'a2026', '2026');
t('B', R`[0-9]\+`, 'a2026', '2026');
t('B', R`[0-9]\{1,\}`, 'a2026', '2026');
t(`${MOD} E`, R`colou?r`, 'color', 'color');
t('B', R`colou\?r`, 'color', 'color');
t('B', R`colou\{0,1\}r`, 'colour', 'colour');
t(`${MOD} E`, R`[0-9]{4}`, '12345', '1234');
t('B', R`[0-9]\{4\}`, '12345', '1234');
t(`${MOD} E`, R`[0-9]{2,}`, '7 10', '10');
t('B', R`[0-9]\{2,\}`, '7 10', '10');
t(`${MOD} E`, R`[0-9]{2,5}`, '1234567', '12345');
t('B', R`[0-9]\{2,5\}`, '1234567', '12345');
t('P', R`[0-9]{ 2 , 5 }`, '1234567', '12345');
t('P E', R`a{,3}b`, 'aaaab', 'aaab');
t('B', R`a\{,3\}b`, 'aaaab', 'aaab');
t('JS N', R`a{,3}`, 'a{,3}', 'a{,3}', { why: 'plain text' });
t(MOD, R`<.+>`, '<b>bold</b>', '<b>bold</b>');
t(MOD, R`<.+?>`, '<b>bold</b>', '<b>');
t('E', R`<.+?>`, '<b>bold</b>', '<b>bold</b>', { why: 'GNU grep is still greedy' });
t('E', R`<[^>]+>`, '<b>bold</b>', '<b>');
t('B', R`<[^>]*>`, '<b>bold</b>', '<b>');
t('P', R`a*+a`, 'aaa', null);
t('P', R`a{1,3}+a`, 'aaa', null);
t('JS', R`a*+`, 'aaa', ERR);
t('N', R`a*+`, 'aaa', ERR);
t('N', R`(?>a*)a`, 'aaa', null);

// Groups
t(MOD, R`(ha)+`, 'hahaha!', 'hahaha');
t('E', R`(ha)+`, 'hahaha!', 'hahaha');
t('B', R`\(ha\)*`, 'hahaha!', 'hahaha');
t('PL JS N', R`(?:ha)+(x)`, 'hahax', 'x', { g: 1 });
t('E', R`(?:ha)`, 'ha', null);
t(`${MOD} E`, R`^(cat|dog)$`, 'dog', 'dog');
t('B', R`^\(cat\|dog\)$`, 'dog', 'dog');
t(MOD, R`(?<year>\d{4})`, 'in 2026', '2026');
t('P N', R`(?'year'\d{4})`, 'in 2026', '2026');
t('P', R`(?P<year>\d{4})`, 'in 2026', '2026');
t('JS N', R`(?P<year>\d{4})`, '2026', ERR);
t('N', R`(?<x>a)|(?<x>b)`, 'b', 'b');
t('JS', R`(?<x>a)|(?<x>b)`, 'b', 'b');
t('JS', R`(?<x>a)(?<x>b)`, 'ab', ERR);
t('PC', R`(?J)(?<x>a)|(?<x>b)`, 'b', 'b');
t('PL', R`(?<x>a)|(?<x>b)`, 'b', 'b');
t('PL', R`(?|(\d+)|(\w+))`, '-ab', 'ab', { g: 1 });
t('PC', R`(?|(\d+)|(\w+))`, '-ab', 'ab');
t('JS N', R`(?|a)`, 'a', ERR);
t('P N', R`(?>a|ab)c`, 'abc', null);
t('PC', R`(*atomic:a|ab)c`, 'abc', null);
t('JS', R`(?>a)`, 'a', ERR);
t('P N', R`a(?#note)b`, 'ab', 'ab');
t('JS', R`a(?#note)b`, 'ab', ERR);
t(MOD, R`/\*(?:(?!\*/).)*\*/`, 'x /* c */ y', '/* c */');

// Backreferences
t(MOD, R`(\w)\1`, 'hello', 'll');
t(MOD, R`\b(\w+) \1\b`, 'it is is so', 'is is');
t('E', R`(\w)\1`, 'hello', 'll');
t('B', R`\(.\)\1`, 'hello', 'll');
t('P', R`(\w)\g{-1}`, 'hello', 'll');
t('P', R`(\w)\g1\g{1}`, 'xaaa', 'aaa');
t('N', R`(\w)\g{-1}`, 'hello', ERR);
t('JS', R`(\w)\g{-1}`, 'hello', ERR, { f: 'u' });
t(MOD, R`(?<c>\w)\k<c>`, 'hello', 'll');
t('P N', R`(?<c>\w)\k'c'`, 'hello', 'll');
t('P', R`(?<c>\w)\k{c}\g{c}(?P=c)`, 'xllll', 'llll');

// Lookaround
t(MOD, R`\d+(?= kg)`, 'x 5 kg', '5');
t(MOD, R`^(?=.*\d)(?=.*[a-z]).{8,}$`, 'abcdefg1', 'abcdefg1');
t(MOD, R`^(?=.*\d)(?=.*[a-z]).{8,}$`, 'abcdefgh', null);
t('P', R`\d+(*pla: kg)`, 'x 5 kg', '5');
t(MOD, R`q(?!u)`, 'queen Iraq', 'q');
t(MOD, R`\d+(?!%)`, '50%', '5');
t(MOD, R`\b\d+\b(?!%)`, '50% 7', '7');
t('P', R`q(*nla:u)`, 'queen Iraq', 'q');
t(MOD, R`(?<=£)\d+`, '£20', '20');
t('P', R`(?<=a|bc)d`, 'bcd', 'd');
t('P', R`(?<=a{1,3})d`, 'aad', 'd');
t('P', R`(?<=a+)d`, 'aad', ERR);
t('JS N', R`(?<=a+)d`, 'aad', 'd');
t('P', R`(*plb:£)\d+`, '£20', '20');
t(MOD, R`(?<!\$)\b\d+`, '$20 30', '30');
t('P', R`(*nlb:\$)\b\d+`, '$20 30', '30');
t('P', R`\w+=\K.*`, 'key=value', 'value');
t('PC', R`(?<=\Ka)b`, 'ab', ERR);
t('N', R`a\Kb`, 'ab', ERR);
t('JS', R`a\Kb`, 'ab', ERR, { f: 'u' });
t('PC', R`(?*a+)\w`, 'ab', 'a');
t('PC', R`(*napla:a+)\w`, 'ab', 'a');
t('PL', R`(?*a)`, 'a', ERR);
t('PC', R`\b(\w+)(*scs:(1).*rh)`, 'the myrrh', 'myrrh');
t('P', R`^(*sr:\w+)$`, 'paypаl', null, { why: 'the а is Cyrillic' });
t('P', R`^(*sr:\w+)$`, 'paypal', 'paypal');

// Recursion and conditionals
t('P', R`\((?:[^()]|(?R))*\)`, 'x((a)(b))', '((a)(b))');
t('P', R`\((?:[^()]|(?0))*\)`, 'x((a)(b))', '((a)(b))');
t('PC', R`\((?:[^()]|\g<0>)*\)`, 'x((a)(b))', '((a)(b))');
t('PL', R`\((?:[^()]|\g<0>)*\)`, 'x((a)(b))', ERR);
t('JS N', R`(?R)`, 'a', ERR);
t('P', R`(\d+)-(?1)`, '1-23', '1-23');
t('P', R`(\d+)-(?-1)`, '1-23', '1-23');
t('P', R`(?<n>\d+)-(?&n)-(?P>n)`, '1-23-4', '1-23-4');
t('PC', R`(\d+)-\g<1>`, '1-23', '1-23');
t(MOD, R`(\d+)-\1`, '1-23 1-1', '1-1');
t('N', R`^(?:[^()]|(?<o>\()|(?<-o>\)))*(?(o)(?!))$`, '(a(b))', '(a(b))');
t('N', R`^(?:[^()]|(?<o>\()|(?<-o>\)))*(?(o)(?!))$`, '(a(b)', null);
t('N', R`^(?:[^()]|(?<o>\()|(?<c-o>\)))*(?(o)(?!))$`, '(ab)', 'ab', { g: 2 });
t('P', R`^(?(DEFINE)(?<byte>25[0-5]|2[0-4]\d|1?\d?\d))(?&byte)(?:\.(?&byte)){3}$`, '192.168.0.255', '192.168.0.255');
t('P', R`^(?(DEFINE)(?<byte>25[0-5]|2[0-4]\d|1?\d?\d))(?&byte)(?:\.(?&byte)){3}$`, '192.168.0.256', null);
t('P N', R`^(<)?\w+(?(1)>)$`, '<word>', '<word>');
t('P N', R`^(<)?\w+(?(1)>)$`, '<word', null);
t('P', R`^(?<lt><)?\w+(?(<lt>)>)$`, '<word>', '<word>');
t('PC N', R`^(?<lt><)?\w+(?(lt)>)$`, '<word>', '<word>');
t('PL', R`^(?<lt><)?\w+(?(lt)>)$`, '<word>', ERR, { why: 'Perl needs (?(<lt>)…)' });
t('JS', R`(a)?(?(1)b)`, 'ab', ERR);
t('P N', R`^(?(?=\d)\d{3}|[a-z]{2})$`, '123', '123');
t('P N', R`^(?(?=\d)\d{3}|[a-z]{2})$`, 'ab', 'ab');
t('P N', R`^(?(?<=x)a|b)`, 'b', 'b');
t('N', R`^(?(\d)\d{3}|[a-z]{2})$`, '123', '123');
t('P', R`^(a(?(R1)b|c))$`, 'ac', 'ac');

// Backtracking control
t('P', R`a(*FAIL)|b`, 'ab', 'b');
t('P', R`a(*F)|b`, 'ab', 'b');
t(MOD, R`a(?!)|b`, 'ab', 'b');
t('P', R`a(*ACCEPT)b`, 'ac', 'a');
t('P', R`a+(*COMMIT)b`, 'aacab', null);
t('P', R`a+b`, 'aacab', 'ab');
t('P', R`a+(*PRUNE)b`, 'aacab', 'ab');
t('P', R`"[^"]*"(*SKIP)(*FAIL)|\w+`, '"ab" cd', 'cd');
t('P', R`(?:a+(*THEN)x|ab)`, 'ab', 'ab');
t('P', R`(*MARK:m)a|(*:n)b`, 'b', 'b');
t('JS N', R`(*FAIL)`, 'a', ERR);

// Flags
t('P N', R`(?i)cat`, 'CAT', 'CAT');
t('P N', R`a(?i:b)c`, 'aBC aBc', 'aBc');
t('JS', R`cat`, 'CAT', 'CAT', { f: 'i' });
t('JS', R`a(?i:b)c`, 'aBc', 'aBc');
t('JS', R`(?i)cat`, 'CAT', ERR);
t('P N', R`(?s)a.b`, 'a\nb', 'a\nb');
t('JS', R`a.b`, 'a\nb', 'a\nb', { f: 's' });
t('JS', R`(?s:a.b)`, 'a\nb', 'a\nb');
t('JS', R`a[\s\S]b`, 'a\nb', 'a\nb');
t('P N', R`(?m)^b`, 'a\nb', 'b');
t('JS', R`^b`, 'a\nb', 'b', { f: 'm' });
t('JS', R`(?m:^b)`, 'a\nb', 'b');
t('P N', R`(?x) a b # c`, 'ab', 'ab');
t('P', R`(?xx)[a b]+`, 'a b', 'a');
t('P', R`(?x)[a b]+`, 'a b', 'a b');
t('JS', R`(?x)a`, 'a', ERR);
t('P N', R`(?i)a(?-i)b`, 'AB Ab', 'Ab');
t('P N', R`(?i)a(?-i:b)c`, 'AbC', 'AbC');
t('JS', R`(?-i:a)b`, 'aB', 'aB', { f: 'i' });
t('JS', R`^.$`, '😀', '😀', { f: 'u' });
t('JS', R`^.$`, '😀', null);
t('N', R`^.$`, '😀', null);
t('N', R`^..$`, '😀', '😀');
t('PC', R`(*UTF)\x{1F600}`, '😀', '😀');
t('PL', R`(*UTF)a`, 'a', ERR);
t('PL', R`\w`, 'é', 'é');
t('P', R`(?a)\d`, '٣5', '5');
t('P', R`(?a)\w`, 'éa', 'a');
t('PC', R`(?U)a+`, 'aaa', 'a');
t('PC', R`(?U)a+?`, 'aaa', 'aaa');
t('PL', R`(?U)a`, 'a', ERR);
t('JS N', R`(?U)a`, 'a', ERR);
t('P N', R`(?n)(a)(?<x>b)\k<x>`, 'abb', 'abb');
t('P N', R`(?n)(a)\1`, 'aa', ERR);
t('PC', R`(*CRLF)(?m)a$`, 'a\r\nb', 'a');
t('PC', R`(*LF)(?m)a$`, 'a\r\nb', null);
t('PC', R`(*ANY)(?m)a$`, 'a\rb', 'a');
t('JS', R`a$`, 'a\rb', 'a', { f: 'm' });
t('N', R`(?m)a$`, 'a\rb', null);
t('PC', R`(*NOTEMPTY)a*`, 'ba', 'a');
t('PC', R`(*NOTEMPTY_ATSTART)a*`, 'ba', 'a');

// Replacement
t('JS N', R`(\w+) (\w+)`, 'one two', 'two, one', { r: '$2, $1' });
t('PL', R`(\w+) (\w+)`, 'one two', 'two, one', { r: '$2, $1' });
t('SE', R`(\w+) (\w+)`, 'one two', 'two, one', { r: R`\2, \1` });
t('SB', R`\(\w*\) \(\w*\)`, 'one two', 'two, one', { r: R`\2, \1` });
t('JS', R`\d+`, 'a 12', 'a [12]', { r: '[$&]' });
t('N', R`\d+`, 'a 12', 'a [12][12]', { r: '[$0][$&]' });
t('PL', R`\d+`, 'a 12', 'a [12]', { r: '[$&]' });
t('SE', R`[0-9]+`, 'a 12', 'a [12]', { r: '[&]' });
t('SE', R`b`, 'abc', 'a&c', { r: R`\&` });
t('JS', R`(?<x>\d+)`, 'a 12', 'a [12]', { r: '[$<x>]' });
t('N', R`(?<x>\d+)`, 'a 12', 'a [12]', { r: '[${x}]' });
t('PL', R`(?<x>\d+)`, 'a 12', 'a [12]', { r: '[$+{x}]' });
t('JS N', R`b`, 'abc', 'a$c', { r: '$$' });
t('PL', R`b`, 'abc', 'a$c', { r: R`\$` });
t('JS N', R`b`, 'abc', 'a[a]c', { r: '[$`]' });
t('JS N', R`b`, 'abc', 'a[c]c', { r: "[$']" });
t('PL', R`b`, 'abc', 'a[a|c]c', { r: "[$`|$']" });
t('N', R`(a)|(b)`, 'b', '[b]', { r: '[$+]' });
t('PL', R`(a)|(b)`, 'b', '[b]', { r: '[$+]' });
t('N', R`b`, 'abc', 'aabcc', { r: '$_' });
t('PL', R`(\w+)`, 'ab cd', 'AB CD', { r: R`\U$1\E` });
t('PL', R`(\w+)`, 'ab cd', 'Ab Cd', { r: R`\u$1` });
t('SE', R`(\w+)`, 'ab cd', 'AB CD', { r: R`\U\1` });
t('SE', R`(\w+)`, 'ab cd', 'Ab Cd', { r: R`\u\1` });
t('SB', R`\(c\)`, 'ab cd', 'ab Cd', { r: R`\u\1` });
t('SE', R`b`, 'abc', 'a\nc', { r: R`\n` });

// Useful patterns
t(MOD, R`^[ \t]*$`, ' \t', ' \t');
t('E B', R`^[ \t]*$`, ' \t', null, { why: '\\t is not a tab inside POSIX brackets' });
t('E B', R`^[[:blank:]]*$`, ' \t', ' \t');
t('P N', R`(?m)[ \t]+$`, 'a \nb', ' ');
t('JS', R`[ \t]+$`, 'a \nb', ' ', { f: 'm' });
t('E', R`[[:blank:]]+$`, 'a \t', ' \t');
t('B', R`[[:blank:]][[:blank:]]*$`, 'a \t', ' \t');
t('B', R`[[:blank:]]+$`, 'a \t', null, { why: '+ is literal in BRE' });
t(MOD, R`\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])`, 'on 2026-12-09.', '2026-12-09');
t(MOD, R`\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])`, '2026-13-09', null);
t('E', R`[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])`, 'on 2026-12-09.', '2026-12-09');
t('B', R`[0-9]\{4\}-\(0[1-9]\|1[0-2]\)-\(0[1-9]\|[12][0-9]\|3[01]\)`, 'on 2026-12-31.', '2026-12-31');
for (const pc of ['SW1A 1AA', 'M1 1AE', 'B33 8TH', 'CR2 6XH', 'DN55 1PT', 'W1A 0AX', 'EC1A1BB']) {
  t(MOD, R`^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$`, pc, pc);
  t('E', R`^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$`, pc, pc);
  t('B', R`^[A-Z]\{1,2\}[0-9][A-Z0-9]\{0,1\} \{0,1\}[0-9][A-Z]\{2\}$`, pc, pc);
}
t(MOD, R`^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$`, 'GIR 0AA', null);
for (const [s, want] of [['#1a2b3c', '#1a2b3c'], ['#abc;', '#abc'], ['#abcd', null], ['#12345g', null]]) {
  t(MOD, R`#(?:[0-9A-Fa-f]{3}){1,2}\b`, s, want);
  t('E', R`#([0-9A-Fa-f]{3}){1,2}\b`, s, want);
  t('B', R`#\([0-9A-Fa-f]\{3\}\)\{1,2\}\b`, s, want);
}
t(MOD, R`[^@\s]+@[^@\s]+\.[^@\s]+`, 'to: a.b+c@example.co.uk now', 'a.b+c@example.co.uk');
t('E', R`[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+`, 'to: a@b.com now', 'a@b.com');
t('B', R`[^@[:space:]]\{1,\}@[^@[:space:]]\{1,\}\.[^@[:space:]]\{1,\}`, 'to: a@b.com now', 'a@b.com');
for (const [s, want] of [['42', '42'], ['-7', '-7'], ['3.14', '3.14'], ['+1.0', '+1.0']]) {
  t(MOD, R`^[-+]?\d+(?:\.\d+)?$`, s, want);
  t('E', R`^[-+]?[0-9]+(\.[0-9]+)?$`, s, want);
  t('B', R`^[-+]\{0,1\}[0-9]\{1,\}\(\.[0-9]\{1,\}\)\{0,1\}$`, s, want);
}
t(MOD, R`^[-+]?\d+(?:\.\d+)?$`, '1e6', null);
t('P N', R`(?m)^(?!.*cat).*$`, 'a cat\ndog', 'dog');
t('JS', R`^(?!.*cat).*$`, 'a cat\ndog', 'dog', { f: 'm' });

// Speed
t('PC', R`(*LIMIT_MATCH=10)(a+)+$`, 'aaaaaaaaaaaaaaaaaaaab', ERR, { why: 'grep -P reports the exceeded limit as an error' });
t('PC', R`(*NO_AUTO_POSSESS)(*NO_START_OPT)(*NO_DOTSTAR_ANCHOR)(*NO_JIT)a`, 'a', 'a');
