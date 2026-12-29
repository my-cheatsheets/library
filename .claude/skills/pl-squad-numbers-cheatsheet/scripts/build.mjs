// Builds the Premier League squad numbers sheet from a season's data.
//   node build.mjs --season 2026-27 --out <file> [--previous <sheet.json>] [--data <folder>] [--validator <validate.mjs>]
// Exit codes: 0 written; 1 error, nothing written; 2 written, with matches to check;
// 3 nothing written, as the website's validator refuses the sheet.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { loadValidator, sheetProblems, withKeptId } from "./validator.mjs";
import { matchClub } from "./match.mjs";
import { bornText, makeSheet, readSheet, POSITIONS } from "./sheet.mjs";
import { diff, report, sameNames } from "./diff.mjs";

const CLUBS = 20;
const FEW_PLAYERS = 18;
const SQUAD_MAX = 25;

const readJson = (f) => JSON.parse(readFileSync(f, "utf8"));

/** Checks the season's players and lists. Returns the problems, which stop the build. */
export function checkData(players, lists) {
  const problems = [];
  const clubs = Object.keys(players.clubs ?? {});
  if (clubs.length !== CLUBS) problems.push(`players.json has ${clubs.length} clubs, not ${CLUBS}.`);
  if (lists) {
    const listed = Object.keys(lists.clubs ?? {});
    for (const c of clubs) if (!listed.includes(c)) problems.push(`lists.json has no lists for ${c}.`);
    for (const c of listed) if (!clubs.includes(c)) problems.push(`lists.json has a club that players.json doesn't: ${c}.`);
  }
  for (const club of clubs) {
    const { source, players: list } = players.clubs[club];
    if (!Array.isArray(list) || !list.length) {
      problems.push(`${club} has no players.`);
      continue;
    }
    const numbers = new Map();
    const names = new Set();
    for (const p of list) {
      const who = `${club} ${p.number} ${p.name}`;
      if (!Number.isInteger(p.number) || p.number < 1) problems.push(`${who}: the number must be a whole number from 1.`);
      if (numbers.has(p.number)) problems.push(`${club}: ${numbers.get(p.number)} and ${p.name} both have number ${p.number}.`);
      numbers.set(p.number, p.name);
      if (typeof p.name !== "string" || !p.name.trim()) problems.push(`${who}: no name.`);
      if (names.has(p.name)) problems.push(`${club}: ${p.name} is there twice.`);
      names.add(p.name);
      // A registered player the sources give no position for has none (null), so no position tag.
      if (p.position != null && !POSITIONS.includes(p.position)) problems.push(`${who}: the position must be one of ${POSITIONS.join(", ")}, or null if no source gives one.`);
      // Like the position, a player the sources give no country for has none (null).
      if (p.country != null && (typeof p.country !== "string" || !p.country.trim())) problems.push(`${who}: the country must be a name, or null if no source gives one.`);
      if (p.born != null) {
        try {
          bornText(p.born);
        } catch {
          problems.push(`${who}: the date of birth must be a real date as YYYY-MM-DD, or null if no source gives one.`);
        }
      }
      if (!p.source && !source) problems.push(`${who}: no source, for the player or the club.`);
    }
  }
  return problems;
}

/**
 * Builds the sheet and everything the report needs, without writing anything.
 * With `validator`, the website's validator from validator.mjs, `limits` has its
 * problems with the sheet, such as a club name too long for a tag. The sheet keeps
 * the ID of the sheet in `out`, the file it's written to.
 */
export function build({ players, lists, overrides = {}, previous, validator, out }) {
  const problems = checkData(players, lists);
  if (problems.length) return { problems };
  const before = previous ? readSheet(previous) : null;
  const oldAlts = new Map((before ?? []).filter((p) => p.alt.length).map((p) => [p.name, p.alt]));
  const clubs = {};
  const rows = [];
  const twice = [];
  const unmatched = [];
  const used = new Set();
  for (const [club, { players: list }] of Object.entries(players.clubs)) {
    let results = list.map((p) => ({ name: p.name, list: null, status: "no lists" }));
    if (lists) {
      const m = matchClub(club, list, lists.clubs[club], overrides);
      ({ results } = m);
      m.used.forEach((k) => used.add(k));
      twice.push(...m.twice);
      unmatched.push(...m.unmatched);
    }
    rows.push(...results);
    // With the lists, the sheet has only registered players: those who can play in a PL game.
    clubs[club] = list
      .map((p, i) => ({
        ...p,
        list: results[i].list,
        alt: overrides.alt?.[p.name] ?? oldAlts.get(p.name) ?? []
      }))
      .filter((p) => !lists || p.list);
  }
  const unused = lists
    ? [...Object.keys(overrides.match ?? {}), ...(overrides.noMatch ?? [])].filter((k) => !used.has(k))
    : [];
  const sheet = withKeptId(makeSheet(clubs), out);
  const after = readSheet(sheet);
  return {
    problems: [],
    sheet,
    rows,
    twice,
    unmatched,
    unused,
    limits: validator ? sheetProblems(validator, sheet) : [],
    changes: before ? diff(before, after) : null,
    sameNames: before ? [...new Set([...sameNames(before), ...sameNames(after)])] : []
  };
}

function printReport(r, hasLists) {
  const by = (status) => r.rows.filter((x) => x.status === status);
  const count = (list) => r.rows.filter((x) => x.list === list).length;
  const kept = r.sheet.sections.reduce((n, s) => n + s.entries.length, 0);
  console.log(`${kept} players in ${r.sheet.sections.length} clubs, from ${r.rows.length} in the data.`);
  if (hasLists) console.log(`PL Squad: ${count("squad")}. PL U21: ${count("under21")}. On neither list, so left out: ${count(null)}.`);
  else console.log("No lists.json for this season yet, so no PL Squad or PL U21 tags.");
  for (const s of r.sheet.sections) {
    const tags = s.entries.map((e) => e.answer.at(-1).tags);
    const squad = tags.filter((t) => t.includes("PL Squad")).length;
    const u21 = tags.filter((t) => t.includes("PL U21")).length;
    const notes = [];
    if (squad > SQUAD_MAX) notes.push(`WARNING: more than ${SQUAD_MAX} PL Squad`);
    if (s.entries.length < FEW_PLAYERS) notes.push(`WARNING: only ${s.entries.length} players, so look for gaps`);
    console.log(`  ${s.title}: ${s.entries.length} players${hasLists ? `, ${squad} PL Squad, ${u21} PL U21` : ""}${notes.length ? `. ${notes.join(". ")}` : ""}`);
  }
  const list = (title, items) => {
    if (items.length) console.log(`\n${title} (${items.length}):\n${items.map((x) => `  ${x}`).join("\n")}`);
  };
  if (hasLists) {
    list("TO CHECK: weak matches, taken. Add each to overrides.match if right, or overrides.noMatch if not", by("weak").map((x) => `${x.club}|${x.name} → ${x.candidates[0]}`));
    list("TO CHECK: more than one candidate, so left out. Choose in overrides.match, or add to overrides.noMatch", by("ambiguous").map((x) => `${x.club}|${x.name} → ${x.candidates.join(" / ")}`));
    list("TO CHECK: one listed player matched to two on the sheet", r.twice.map((x) => `${x.club}: ${x.listed} ← ${x.players.join(", ")}`));
    list("On neither list, so left out", by("none").map((x) => `${x.club}: ${x.name}`));
    list("No position in the sources, so no position tag", r.sheet.sections.flatMap((s) => s.entries.filter((e) => !e.answer.at(-1).tags.some((t) => POSITIONS.includes(t))).map((e) => `${s.title}: ${e.label}`)));
    const missing = (field) => r.sheet.sections.flatMap((s) => readSheet({ sections: [s] }).filter((p) => p[field] === null).map((p) => `${s.title}: ${p.number}. ${p.name}`));
    list("No country in the sources", missing("country"));
    list("No date of birth in the sources", missing("born"));
    list("Rejected by overrides.noMatch, so left out", by("rejected").map((x) => `${x.club}: ${x.name}`));
    list("Overrides not used: tidy them up", r.unused);
    const squadGaps = r.unmatched.filter((x) => x.list === "squad");
    list("Named in a PL squad but not on the sheet: look for gaps", squadGaps.map((x) => `${x.club}: ${x.name}`));
    const u21 = r.unmatched.length - squadGaps.length;
    if (u21) console.log(`\n${u21} players on the under-21 lists aren't on the sheet, which is usual.`);
  }
  if (r.changes) {
    console.log(`\nChanges from the previous sheet:\n${report(r.changes)}`);
    if (r.sameNames.length) console.log(`Names on a sheet more than once, so their changes may be wrong: ${r.sameNames.join(", ")}`);
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { values } = parseArgs({
    options: {
      season: { type: "string" },
      previous: { type: "string" },
      out: { type: "string" },
      data: { type: "string" },
      validator: { type: "string" }
    }
  });
  if (!values.season || !values.out) {
    console.error("Usage: node build.mjs --season 2026-27 --out <file> [--previous <sheet.json>] [--data <folder>] [--validator <validate.mjs>]");
    process.exit(1);
  }
  const data = values.data ?? fileURLToPath(new URL("../data", import.meta.url));
  const seasonDir = join(data, values.season);
  const out = values.out;
  try {
    const playersFile = join(seasonDir, "players.json");
    if (!existsSync(playersFile)) throw new Error(`No players.json in ${seasonDir}`);
    const listsFile = join(seasonDir, "lists.json");
    const overridesFile = join(data, "overrides.json");
    const r = build({
      players: readJson(playersFile),
      lists: existsSync(listsFile) ? readJson(listsFile) : null,
      overrides: existsSync(overridesFile) ? readJson(overridesFile) : {},
      previous: values.previous ? readJson(values.previous) : null,
      validator: await loadValidator(values.validator),
      out
    });
    if (r.problems.length) throw new Error(`The season's data has problems:\n  ${r.problems.join("\n  ")}`);
    if (r.limits.length) {
      console.error(`Not written, as the website's validator refuses the sheet. Change the data and build again:\n  ${r.limits.join("\n  ")}`);
      process.exit(3);
    }
    printReport(r, existsSync(listsFile));
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, `${JSON.stringify(r.sheet, null, 2)}\n`);
    console.log(`\nWrote ${out}`);
    const toCheck = r.rows.some((x) => x.status === "weak" || x.status === "ambiguous") || r.twice.length;
    process.exit(toCheck ? 2 : 0);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
