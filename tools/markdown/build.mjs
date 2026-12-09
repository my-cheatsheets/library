// Writes sheets/markdown/sheet.json and about.json from entries.mjs.
//   node tools/markdown/build.mjs [path to validate.mjs]
// Then validates the sheet, if the validator is there (it defaults to validate.mjs
// at the root of the repo).
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { SHEET, SECTIONS } from './entries.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '..', '..');
const OUT = join(ROOT, 'sheets', 'markdown');

function entry(e) {
  if ((e.code === undefined) === (e.say === undefined)) throw new Error(`${e.id}: give code or say, not both`);
  const answer = [{ text: e.code ?? e.say }];
  if (e.tag) answer.push({ tags: [e.tag] });
  const detail = [];
  if (e.block) detail.push({ text: e.block });
  if (e.note) detail.push({ text: e.note });
  return {
    id: e.id,
    label: e.label,
    ...(e.alt ? { alt: e.alt } : {}),
    answer,
    ...(detail.length ? { detail } : {}),
  };
}

const sheet = {
  schemaVersion: 1,
  title: SHEET.title,
  description: SHEET.description,
  tags: SHEET.tags,
  sections: SECTIONS.map((s) => ({ id: s.id, title: s.title, entries: s.entries.map(entry) })),
};
const about = { group: 'Computing', licence: 'CC-BY-4.0', credits: [] };

mkdirSync(OUT, { recursive: true });
const json = JSON.stringify(sheet, null, 2) + '\n';
writeFileSync(join(OUT, 'sheet.json'), json);
writeFileSync(join(OUT, 'about.json'), JSON.stringify(about, null, 2) + '\n');
const count = sheet.sections.reduce((n, s) => n + s.entries.length, 0);
console.log(`Wrote ${count} entries in ${sheet.sections.length} sections.`);

const validator = resolve(process.argv[2] ?? join(ROOT, 'validate.mjs'));
if (existsSync(validator)) {
  const { validate } = await import(pathToFileURL(validator).href);
  const result = validate(readFileSync(join(OUT, 'sheet.json'), 'utf8'));
  if (!result.valid) {
    console.error(JSON.stringify(result.errors, null, 2));
    process.exit(1);
  }
  console.log('The validator accepts it.');
} else {
  console.log(`No validator at ${validator}, so the sheet wasn't validated.`);
}
