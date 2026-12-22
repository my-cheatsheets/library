// Builds a festival lineup sheet from data/<festival>/: lineup.json, research.json and notes.json.
//   node build.mjs --festival download-2027 --out <file> [--previous <sheet.json>] [--data <folder>] [--validator <validate.mjs>]
// Exit codes: 0 written; 1 error, nothing written; 3 nothing written, as the website's validator refuses the sheet.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { loadValidator, sheetProblems, withKeptId } from "./validator.mjs";
import { bandInfo, makeSheet, slug } from "./sheet.mjs";
import { diff, report } from "./diff.mjs";

/** Checks the data. Returns the problems, which stop the build. */
export function checkData(lineup, research, notes) {
  const problems = [];
  const names = new Set();
  const ids = new Set();
  for (const k of ["festival", "year", "sheet", "sources", "bands"]) if (lineup[k] == null) problems.push(`lineup.json has no "${k}".`);
  if (problems.length) return problems;
  for (const b of lineup.bands) {
    if (typeof b.name !== "string" || b.name.trim() !== b.name || !b.name) problems.push(`A band has no name, or spaces around it: ${JSON.stringify(b)}`);
    if (names.has(b.name)) problems.push(`${b.name} is in lineup.json twice.`);
    names.add(b.name);
    const id = b.id ?? slug(b.name);
    if (!id) problems.push(`${b.name}: its name makes no id, so give it one.`);
    if (ids.has(id)) problems.push(`${b.name}: another band has the id "${id}". Give one of them its own "id".`);
    ids.add(id);
    if (!lineup.sources[b.source]) problems.push(`${b.name}: its source "${b.source}" isn't in lineup.json's sources.`);
    if (b.day && !(lineup.days ?? []).includes(b.day)) problems.push(`${b.name}: its day "${b.day}" isn't in lineup.json's days.`);
    if (!research[b.name]) problems.push(`${b.name} has no research. Run research.mjs first.`);
  }
  for (const n of Object.keys(notes)) if (!names.has(n)) problems.push(`notes.json has "${n}", who isn't in lineup.json. Fix the name, or remove the note.`);
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { values } = parseArgs({
    options: {
      festival: { type: "string" },
      out: { type: "string" },
      previous: { type: "string" },
      data: { type: "string" },
      validator: { type: "string" }
    }
  });
  if (!values.festival || !values.out) {
    console.error("Usage: node build.mjs --festival <id> --out <file> [--previous <sheet.json>] [--data <folder>] [--validator <validate.mjs>]");
    process.exit(1);
  }
  const dir = join(values.data ?? fileURLToPath(new URL("../data", import.meta.url)), values.festival);
  const read = (f, fallback) => (existsSync(join(dir, f)) ? JSON.parse(readFileSync(join(dir, f), "utf8")) : fallback);
  try {
    const lineup = read("lineup.json", null);
    if (!lineup) throw new Error(`No lineup.json in ${dir}`);
    const research = read("research.json", {});
    const notes = read("notes.json", {});
    const problems = checkData(lineup, research, notes);
    if (problems.length) throw new Error(`The data has problems:\n  ${problems.join("\n  ")}`);
    const sheet = withKeptId(makeSheet(lineup, research, notes), values.out);
    const limits = sheetProblems(await loadValidator(values.validator), sheet);
    if (limits.length) {
      console.error(`Not written, as the website's validator refuses the sheet:\n  ${limits.join("\n  ")}`);
      process.exit(3);
    }

    const count = sheet.sections.reduce((n, s) => n + s.entries.length, 0);
    console.log(`${count} acts in ${sheet.sections.length} sections:`);
    for (const s of sheet.sections) console.log(`  ${s.title}: ${s.entries.length}`);
    const gaps = (title, test) => {
      const list = lineup.bands.filter((b) => test(bandInfo(b, research[b.name], notes[b.name]), b)).map((b) => b.name);
      if (list.length) console.log(`\n${title} (${list.length}): ${list.join(", ")}`);
    };
    gaps("No style written in notes.json", (i) => !i.style);
    gaps("No genres", (i) => !i.genres.length);
    gaps("No lineup, and not marked solo", (i) => !i.members.length && !i.solo);
    gaps("No similar artists", (i) => !i.similar.length);
    gaps("Nothing from Wikipedia, MusicBrainz or Deezer", (i, b) => !research[b.name].wikipedia && !research[b.name].musicbrainz && !research[b.name].deezer);
    gaps("Not on the official list", (i, b) => b.official === false);
    if (values.previous) console.log(`\nChanges from the previous sheet:\n${report(diff(JSON.parse(readFileSync(values.previous, "utf8")), sheet))}`);

    mkdirSync(dirname(values.out), { recursive: true });
    writeFileSync(values.out, `${JSON.stringify(sheet, null, 2)}\n`);
    console.log(`\nWrote ${values.out}`);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
