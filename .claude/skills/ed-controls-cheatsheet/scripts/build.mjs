// Builds a My CheatSheets sheet of the Elite Dangerous control bindings in use.
//
//   node build.mjs --out <file> [--bindings <folder>] [--validator <validate.mjs>]
//
// It reads which presets are active for general, ship, SRV and on-foot controls
// from the game's StartPreset.4.start, takes each preset's newest .binds file,
// and writes one section per group of controls in labels.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { parseBinds } from './parse.mjs';
import { gladiator, sides, implied, pad, kb, mouse } from './names.mjs';
import { groups } from './labels.mjs';
import { loadValidator, sheetProblems, withKeptId } from './validator.mjs';

const { values: args } = parseArgs({
  options: {
    bindings: {
      type: 'string',
      default: path.join(process.env.LOCALAPPDATA ?? '', 'Frontier Developments', 'Elite Dangerous', 'Options', 'Bindings'),
    },
    out: { type: 'string' },
    validator: { type: 'string' },
  },
});
if (!args.out) {
  console.error('Usage: node build.mjs --out <file> [--bindings <folder>] [--validator <validate.mjs>]');
  process.exit(1);
}

// ---- Active presets ----
// StartPreset.4.start has one line per category: general, ship, SRV, on foot.
const startFile = path.join(args.bindings, 'StartPreset.4.start');
const presetLines = fs.readFileSync(startFile, 'utf8').split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
if (presetLines.length < 4) throw new Error(`Expected 4 presets in ${startFile}, found ${presetLines.length}`);
const presets = { gen: presetLines[0], ship: presetLines[1], srv: presetLines[2], foot: presetLines[3] };

// The newest version of a preset's file, such as "Custom.4.2.binds" over "Custom.4.1.binds".
function bindsFile(preset) {
  const escaped = preset.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const re = new RegExp(`^${escaped}\\.(\\d+)\\.(\\d+)\\.binds$`);
  const found = fs.readdirSync(args.bindings)
    .map((f) => ({ f, m: re.exec(f) }))
    .filter((x) => x.m)
    .sort((a, b) => b.m[1] - a.m[1] || b.m[2] - a.m[2]);
  if (!found.length) throw new Error(`No .binds file for preset "${preset}" in ${args.bindings}`);
  return { file: found[0].f, version: `${found[0].m[1]}.${found[0].m[2]}` };
}
const files = {};
const bound = {};
for (const [cat, preset] of Object.entries(presets)) {
  files[cat] = bindsFile(preset);
  bound[cat] = new Map(parseBinds(path.join(args.bindings, files[cat].file)).map((c) => [c.name, c]));
}

// ---- Key names ----
function keyName(device, key) {
  if (sides[device]) {
    const name = gladiator[key];
    if (!name) throw new Error(`No name in names.mjs for ${device} ${key}`);
    return `${sides[device]} ${name}`;
  }
  if (device === 'GamePad') { if (!pad[key]) throw new Error(`No name in names.mjs for pad ${key}`); return `Pad ${pad[key]}`; }
  if (device === 'Keyboard') { const k = key.replace(/^Key_/, ''); return kb[k] ?? k; }
  if (device === 'Mouse') { if (!mouse[key]) throw new Error(`No name in names.mjs for mouse ${key}`); return mouse[key]; }
  throw new Error(`Unknown device ${device} (${key}): add it to names.mjs`);
}
// One binding as one answer part, such as R Pinky button (D1) + R Thumb hat (C1) →.
function bindingPart(b) {
  const mods = b.mods.filter((m) => !(m.device === b.device && implied[b.key]?.includes(m.key)));
  return { keys: [...mods, b].map((k) => keyName(k.device, k.key)) };
}

// ---- Sections ----
const labelled = new Set();
const ids = new Set();
const slug = (s) => s.toLowerCase().replace(/%/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const sections = groups.map(([id, title, lines]) => {
  const cat = id.split('-')[0];
  if (!bound[cat]) throw new Error(`Section id ${id} must start with gen-, ship-, srv- or foot-`);
  const entries = [];
  for (const line of lines.trim().split('\n')) {
    const [name, label, alt] = line.split('|');
    labelled.add(name);
    const c = bound[cat].get(name);
    if (!c) continue;
    let eid = slug(label).slice(0, 40).replace(/-$/, '');
    if (ids.has(eid)) eid = `${cat}-${eid}`.slice(0, 40).replace(/-$/, '');
    if (ids.has(eid)) throw new Error(`Two entries would have the id ${eid}: change a label`);
    ids.add(eid);
    const answer = c.binds.map(bindingPart);
    const notes = [];
    if (c.toggle) notes.push('Set to toggle: press once to turn on, again to turn off.');
    if (c.inverted) notes.push('The axis is inverted.');
    if (c.binds.some((b) => b.mods.length)) notes.push('Hold the first, then press the last.');
    const e = { id: eid, label };
    if (alt) e.alt = alt.split(',');
    e.answer = answer;
    if (notes.length) e.detail = [{ text: notes.join(' ') }];
    entries.push(e);
  }
  return { id, title, entries };
}).filter((s) => s.entries.length);

// ---- Bound controls with no label ----
// The game doesn't say which category a binding belongs to, so on-foot names
// (Humanoid… or …_Humanoid) are checked in the on-foot preset and the rest in
// the general, ship and SRV presets.
const onFoot = (n) => n.startsWith('Humanoid') || n.endsWith('_Humanoid');
const missing = new Set();
for (const [cat, map] of Object.entries(bound)) {
  for (const name of map.keys()) if (onFoot(name) === (cat === 'foot') && !labelled.has(name)) missing.add(name);
}
if (missing.size) {
  console.error(`Bound but not in labels.mjs, so not on the sheet:\n  ${[...missing].join('\n  ')}`);
  process.exitCode = 2;
}

// ---- Sheet ----
const date = new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
const sameUpper = presets.gen === presets.ship && presets.ship === presets.srv;
const which = sameUpper
  ? `${presets.gen} for general, ship and SRV, and ${presets.foot} on foot`
  : `${presets.gen} general, ${presets.ship} ship, ${presets.srv} SRV, ${presets.foot} on foot`;
let description = `My bindings: ${which}. R and L are the right and left VKB Gladiator NXT EVO grips, with the code on the grip in brackets. Pad is the Xbox controller. Read on ${date}.`;
if (description.length > 300) description = `My bindings: ${which}. Read on ${date}.`.slice(0, 300).trim();

for (const [cat, f] of Object.entries(files)) console.log(`${cat}: ${presets[cat]} (${f.file})`);
console.log(`${sections.length} sections, ${sections.reduce((n, s) => n + s.entries.length, 0)} entries`);

// The website's validator checks the sheet. If it refuses it, such as for a key
// over the format's limit, nothing is written, and the last good sheet stays.
// The sheet keeps the ID of the one it writes over.
const sheet = withKeptId({ schemaVersion: 1, title: 'Elite Dangerous: My controls', description, sections }, args.out);
const problems = sheetProblems(await loadValidator(args.validator), sheet);
if (problems.length) {
  console.error(`Not written, as the validator refuses the sheet. For a key that's too long, shorten its name in names.mjs:\n  ${problems.join('\n  ')}`);
  process.exit(3);
}
fs.mkdirSync(path.dirname(args.out), { recursive: true });
fs.writeFileSync(args.out, JSON.stringify(sheet, null, 2) + '\n');
console.log(`Written to ${args.out}`);
