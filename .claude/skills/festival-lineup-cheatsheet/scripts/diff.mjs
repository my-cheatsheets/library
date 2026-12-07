// Lists what changed between two versions of a festival sheet, matching entries by id.
//   node diff.mjs <old.json> <new.json>
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const entries = (sheet) => new Map(sheet.sections.flatMap((s) => s.entries.map((e) => [e.id, { ...e, section: s.title }])));

/** { added, removed, moved, changed }: lines saying what changed. */
export function diff(before, after) {
  const a = entries(before);
  const b = entries(after);
  const out = { added: [], removed: [], moved: [], changed: [] };
  for (const [id, e] of b) {
    const old = a.get(id);
    if (!old) {
      out.added.push(`${e.label} (${e.section})`);
      continue;
    }
    if (old.section !== e.section) out.moved.push(`${e.label}: ${old.section} → ${e.section}`);
    const what = [];
    if (old.label !== e.label) what.push(`renamed from ${old.label}`);
    if (JSON.stringify(old.answer) !== JSON.stringify(e.answer)) what.push("answer");
    if (JSON.stringify(old.detail) !== JSON.stringify(e.detail)) what.push("detail");
    if (what.length) out.changed.push(`${e.label}: ${what.join(", ")}`);
  }
  for (const [id, e] of a) if (!b.has(id)) out.removed.push(`${e.label} (${e.section})`);
  return out;
}

export function report(d) {
  const part = (title, items) => (items.length ? `${title} (${items.length}):\n${items.map((x) => `  ${x}`).join("\n")}` : null);
  return (
    [part("Added", d.added), part("Removed", d.removed), part("Moved", d.moved), part("Changed", d.changed)].filter(Boolean).join("\n") ||
    "No changes."
  );
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [oldFile, newFile] = process.argv.slice(2);
  if (!oldFile || !newFile) {
    console.error("Usage: node diff.mjs <old.json> <new.json>");
    process.exit(1);
  }
  const read = (f) => JSON.parse(readFileSync(f, "utf8"));
  console.log(report(diff(read(oldFile), read(newFile))));
}
