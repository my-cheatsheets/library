// Runs the syntax checks in checks.mjs against the regex engines on this computer.
//   node tools/regular-expressions/verify.mjs [engine ...]
// Engines: js (Node), pcre2 (grep -P), perl, dotnet (Windows PowerShell or pwsh),
// ere (grep -E), bre (grep), sed-ere (sed -E) and sed-bre (sed). An engine that
// isn't installed is skipped and reported. Exits with 1 if any check fails.
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { checks, ERR } from './checks.mjs';

const ENGINES = ['js', 'pcre2', 'perl', 'dotnet', 'ere', 'bre', 'sed-ere', 'sed-bre'];
const wanted = process.argv.slice(2).length ? process.argv.slice(2) : ENGINES;
// Stop Git Bash's tools rewriting arguments that look like paths, and match in UTF-8.
const env = { ...process.env, MSYS2_ARG_CONV_EXCL: '*', MSYS_NO_PATHCONV: '1', LC_ALL: 'en_US.UTF-8' };
const run = (cmd, args, input) => spawnSync(cmd, args, { input, env, encoding: 'utf8', windowsHide: true });
const has = (cmd, args) => { const r = run(cmd, args, ''); return !r.error && r.status !== 127; };

// Each check: { engines: [...], p: pattern, s: subject, want, f: JS flags, g: group, r: replacement }.
// want is the first match (or group g), null for no match, or ERR if the pattern is refused.
// With r, want is the subject with every match replaced.
const list = checks.flatMap((c) => c.engines.map((engine) => ({ ...c, engine })))
  .filter((c) => wanted.includes(c.engine));

function js(c) {
  let re;
  try { re = new RegExp(c.p, (c.f ?? '') + (c.r !== undefined && !(c.f ?? '').includes('g') ? 'g' : '')); } catch { return ERR; }
  if (c.r !== undefined) return c.s.replace(re, c.r);
  const m = c.s.match(re);
  return m ? (m[c.g ?? 0] ?? null) : null;
}

// grep and sed read the pattern and the text from files: on Windows, Git Bash's
// tools would otherwise expand braces and wildcards in their arguments, and could
// change line endings on the way in.
const work = mkdtempSync(join(tmpdir(), 'regex-verify-'));
process.on('exit', () => rmSync(work, { recursive: true, force: true }));
const file = (name, text) => { const path = join(work, name); writeFileSync(path, text); return path; };

function grep(c, mode) {
  if (c.g || c.r !== undefined) throw new Error(`grep can't check a group or a replacement: /${c.p}/`);
  const r = run('grep', [mode, '-U', '-zo', '-m1', '-f', file('pattern', c.p), file('subject', c.s)]);
  if (r.status === 2) return ERR;
  if (r.status === 1) return null;
  return r.stdout.split('\0')[0];
}

function sed(c, ere) {
  const r = run('sed', [...(ere ? ['-E'] : []), '-z', '-f', file('script', `s/${c.p}/${c.r}/g`), file('subject', c.s)]);
  if (r.status !== 0) return ERR;
  return r.stdout;
}

// Perl and .NET run every check in one process, reading them from a JSON file.
function batch(engine, items) {
  const dir = mkdtempSync(join(tmpdir(), 'regex-verify-'));
  try {
    const inFile = join(dir, 'in.json'), outFile = join(dir, 'out.json');
    writeFileSync(inFile, JSON.stringify(items.map(({ p, s, g, r }) => ({ p, s, g: g ?? 0, r: r ?? null }))));
    let r;
    if (engine === 'perl') {
      r = run('perl', ['-MJSON::PP', '-e', PERL, inFile, outFile]);
    } else {
      const ps = has('pwsh', ['-NoProfile', '-Command', 'exit 0']) ? 'pwsh' : 'powershell';
      r = run(ps, ['-NoProfile', '-NonInteractive', '-Command', DOTNET.replace('IN', inFile).replace('OUT', outFile)]);
    }
    if (r.status !== 0) throw new Error(`${engine} failed: ${r.stderr}`);
    return JSON.parse(readFileSync(outFile, 'utf8').replace(/^﻿/, '')).map((v) => (v === '\u0000ERR' ? ERR : v));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

const PERL = String.raw`
use strict; use warnings; no warnings 'experimental';
my ($in, $out) = @ARGV;
open my $fh, '<:raw', $in or die; local $/; my $items = JSON::PP->new->utf8->decode(<$fh>); close $fh;
my @res;
for my $c (@$items) {
  my $re = eval { local $SIG{__WARN__} = sub { die @_ }; qr/$c->{p}/ };
  if (!defined $re) { push @res, "\0ERR"; next }
  my $s = $c->{s};
  if (defined $c->{r}) {
    my $ok = eval "\$s =~ s/\$re/$c->{r}/g; 1";
    push @res, $ok ? $s : "\0ERR"; next;
  }
  if ($s =~ $re) {
    my $g = $c->{g};
    push @res, $g == 0 ? substr($s, $-[0], $+[0] - $-[0]) : (defined $-[$g] ? substr($s, $-[$g], $+[$g] - $-[$g]) : undef);
  } else { push @res, undef }
}
open my $o, '>:raw', $out or die; print $o JSON::PP->new->utf8->allow_nonref->encode(\@res); close $o;
`;

const DOTNET = `
$ErrorActionPreference = 'Stop'
$items = Get-Content -Raw -Encoding UTF8 'IN' | ConvertFrom-Json
$res = New-Object System.Collections.ArrayList
foreach ($c in $items) {
  try { $re = New-Object System.Text.RegularExpressions.Regex($c.p) } catch { [void]$res.Add([string][char]0 + 'ERR'); continue }
  if ($null -ne $c.r) { [void]$res.Add($re.Replace($c.s, $c.r)); continue }
  $m = $re.Match($c.s)
  if (-not $m.Success) { [void]$res.Add($null); continue }
  $grp = $m.Groups[[int]$c.g]
  if ($grp.Success) { [void]$res.Add($grp.Value) } else { [void]$res.Add($null) }
}
$json = ConvertTo-Json -InputObject @($res) -Compress
[System.IO.File]::WriteAllText('OUT', $json, (New-Object System.Text.UTF8Encoding($false)))
`;

const available = {
  js: true,
  pcre2: has('grep', ['-P', 'x']),
  perl: has('perl', ['-e', '1']),
  dotnet: process.platform === 'win32' || has('pwsh', ['-NoProfile', '-Command', 'exit 0']),
  ere: has('grep', ['-E', 'x']), bre: has('grep', ['x']),
  'sed-ere': has('sed', ['-E', '']), 'sed-bre': has('sed', ['']),
};

const results = new Map();
for (const engine of wanted) {
  const items = list.filter((c) => c.engine === engine);
  if (!items.length) continue;
  if (!available[engine]) { console.log(`${engine}: not installed, skipped ${items.length} checks`); continue; }
  let got;
  if (engine === 'perl' || engine === 'dotnet') got = batch(engine, items);
  else got = items.map((c) => engine === 'js' ? js(c)
    : engine === 'pcre2' ? grep(c, '-P') : engine === 'ere' ? grep(c, '-E') : engine === 'bre' ? grep(c, '-G')
    : sed(c, engine === 'sed-ere'));
  items.forEach((c, i) => results.set(c, got[i]));
}

let failed = 0, passed = 0;
const show = (v) => (v === ERR ? 'ERROR' : v === null || v === undefined ? 'no match' : JSON.stringify(v));
for (const [c, got] of results) {
  const ok = got === c.want || (got === undefined && c.want === null);
  if (ok) { passed++; continue; }
  failed++;
  console.log(`FAIL ${c.engine.padEnd(7)} ${c.why ? c.why + ': ' : ''}/${c.p}/${c.f ?? ''}${c.r !== undefined ? ` -> ${c.r}` : ''} on ${JSON.stringify(c.s)}: want ${show(c.want)}, got ${show(got)}`);
}
console.log(`${passed} passed, ${failed} failed`);
process.exitCode = failed ? 1 : 0;
