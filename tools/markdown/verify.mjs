// Renders each entry's example, and checks the result does what the entry says.
//   node tools/markdown/verify.mjs [cm] [gh]
// cm: CommonMark, with commonmark.js 0.31.2, the reference implementation, run by npx.
// gh: GitHub, with GitHub's own renderer, through `gh api markdown` (needs the gh CLI,
// signed in). With neither named, both run. An entry's code blocks must all be in what's
// rendered. Exits with 1 if any check fails.
import { spawnSync } from 'node:child_process';
import { SECTIONS, detailParts } from './entries.mjs';

const wanted = process.argv.slice(2).length ? process.argv.slice(2) : ['cm', 'gh'];
const entries = SECTIONS.flatMap((s) => s.entries).filter((e) => e.check || e.block);

const render = {
  cm: (src) => run('npx', ['--yes', '--package=commonmark@0.31.2', 'commonmark'], src),
  gh: (src, mode = 'markdown') =>
    run('gh', ['api', 'markdown', '-f', `text=${src}`, '-f', `mode=${mode}`, '-f', 'context=my-cheatsheets/library']),
};

function run(cmd, args, input = '') {
  const r = spawnSync(cmd, args, { input, encoding: 'utf8', shell: process.platform === 'win32' });
  if (r.error || r.status !== 0) throw new Error(`${cmd} failed: ${r.error?.message ?? r.stderr}`);
  return r.stdout;
}

let failures = 0;
let passes = 0;
for (const e of entries) {
  const c = e.check ?? {};
  const blocks = detailParts(e).flatMap((p) => (p.code ? [p.code.text] : []));
  const src = c.src ?? (blocks.length ? blocks.join('\n\n') : e.code);
  for (const b of blocks) {
    if (src.includes(b)) continue;
    failures++;
    console.log(`FAIL ${e.id}: check.src doesn't include the code block ${JSON.stringify(b)}`);
  }
  for (const engine of wanted) {
    const want = c[engine] ?? [];
    const not = c[`${engine}Not`] ?? [];
    if (!want.length && !not.length) continue;
    const html = render[engine](src, c.mode);
    const problems = [
      ...want.filter((w) => !html.includes(w)).map((w) => `missing ${JSON.stringify(w)}`),
      ...not.filter((w) => html.includes(w)).map((w) => `shouldn't have ${JSON.stringify(w)}`),
    ];
    if (problems.length) {
      failures++;
      console.log(`FAIL ${e.id} (${engine}): ${problems.join('; ')}\n${html}`);
    } else passes++;
  }
}
console.log(`${passes} passed, ${failures} failed.`);
if (failures) process.exitCode = 1;
