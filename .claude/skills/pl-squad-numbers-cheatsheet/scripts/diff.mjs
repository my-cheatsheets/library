// Compares two versions of the sheet, player by player, by name.
//   node diff.mjs <old sheet.json> <new sheet.json>
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { readSheet, REGISTRATION } from "./sheet.mjs";

const reg = (list) => (list ? REGISTRATION[list] : "none");

/** The changes from `before` to `after`, each a list of players read by readSheet. */
export function diff(before, after) {
  const index = (players) => new Map(players.map((p) => [p.name, p]));
  const a = index(before);
  const b = index(after);
  const changes = { joined: [], left: [], moved: [], number: [], position: [], country: [], born: [], registration: [] };
  for (const [name, p] of b) {
    const old = a.get(name);
    if (!old) {
      changes.joined.push(`${name}: ${p.club}, ${p.number}`);
      continue;
    }
    if (old.club !== p.club) changes.moved.push(`${name}: ${old.club} ${old.number} → ${p.club} ${p.number}`);
    else if (old.number !== p.number) changes.number.push(`${name} (${p.club}): ${old.number} → ${p.number}`);
    if (old.position !== p.position) changes.position.push(`${name} (${p.club}): ${old.position} → ${p.position}`);
    if (old.country !== p.country) changes.country.push(`${name} (${p.club}): ${old.country ?? "none"} → ${p.country ?? "none"}`);
    if (old.born !== p.born) changes.born.push(`${name} (${p.club}): ${old.born ?? "none"} → ${p.born ?? "none"}`);
    if (old.list !== p.list) changes.registration.push(`${name} (${p.club}): ${reg(old.list)} → ${reg(p.list)}`);
  }
  for (const [name, p] of a) if (!b.has(name)) changes.left.push(`${name}: ${p.club}, ${p.number}`);
  return changes;
}

/** Names that appear more than once, which diff can't tell apart. */
export const sameNames = (players) => {
  const seen = new Map();
  for (const p of players) seen.set(p.name, (seen.get(p.name) ?? 0) + 1);
  return [...seen].filter(([, n]) => n > 1).map(([name]) => name);
};

const HEADINGS = {
  joined: "Joined",
  left: "Left",
  moved: "Moved club",
  number: "New number",
  position: "New position",
  country: "New country",
  born: "New date of birth",
  registration: "New registration"
};

export function report(changes) {
  const lines = [];
  for (const [k, title] of Object.entries(HEADINGS)) {
    if (!changes[k].length) continue;
    lines.push(`${title} (${changes[k].length}):`, ...changes[k].map((c) => `  ${c}`));
  }
  return lines.length ? lines.join("\n") : "No changes.";
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [oldFile, newFile] = process.argv.slice(2);
  if (!oldFile || !newFile) {
    console.error("Usage: node diff.mjs <old sheet.json> <new sheet.json>");
    process.exit(1);
  }
  const read = (f) => readSheet(JSON.parse(readFileSync(f, "utf8")));
  console.log(report(diff(read(oldFile), read(newFile))));
}
