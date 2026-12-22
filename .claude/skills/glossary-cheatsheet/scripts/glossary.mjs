// The glossary: look terms up, search the sources, save what's found, and keep the cheat sheet up to date.
// The glossary and the config are in data/ beside this folder, which git ignores, or in the folder --data names.
// Every command takes --data, as a skill installed as a plugin keeps them in the plugin's data folder. See SKILL.md.
//
//   node glossary.mjs init                                   make data/config.json, with Wikipedia as the only source
//   node glossary.mjs config [--cheatsheet <file>] [--title <t>] [--description <d>]
//                                                            show the config, or set where the sheet goes and its title
//   node glossary.mjs sources                                check each configured source and its credential
//   node glossary.mjs lookup <term> [--source <s>]           what the glossary holds, and from which sources
//   node glossary.mjs search <text> [--source <s>]           terms whose name or meaning contains the text
//   node glossary.mjs list [--source <s>]                    every term
//   node glossary.mjs find <source> [<term>] [--phrase <p>] [--limit <n>]
//                                                            search a source for a term, or a guessed expansion
//   node glossary.mjs read <source> <ref>                    read one page that find gave
//   node glossary.mjs add <term> --source <s> --stands-for <x> --synopsis <y> [--ref <where>] [--url <u>]
//                     [--context <c>] [--section <id>]       save a meaning, or replace the one with the same stands-for
//   node glossary.mjs remove <term> --source <s> [--stands-for <x>]
//   node glossary.mjs section <term> <id> [--source <s>]     move a term's entries to another section
//   node glossary.mjs cheatsheet                             rebuild the cheat sheet
//
// Exit codes: 0 done; 1 error and nothing changed, or lookup found no entry; 2 lookup found some sources' entries but not all;
// 3 the glossary is saved but the cheat sheet isn't written, as the message says; 4 the source has no
// script, so follow its instructions.
import { existsSync, mkdirSync, readFileSync, renameSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import { describeCredential, home, readSecret } from "./credential.mjs";
import { fetchValidator, sheetProblems, withKeptId } from "./validator.mjs";
import {
  addMeaning, closeTerms, lookupState, makeSheet, matchingTerms, removeMeanings, sheetChanges, sheetSections, sorted, SOURCE_NAME
} from "./store.mjs";

const SKILL = join(dirname(fileURLToPath(import.meta.url)), "..");
let DATA, CONFIG, GLOSSARY, WITH_DATA;

/** Where the glossary is kept: --data, then GLOSSARY_DATA, then data/ in this skill. See SKILL.md. */
function useData(folder) {
  DATA = resolve(folder || process.env.GLOSSARY_DATA || join(SKILL, "data"));
  CONFIG = join(DATA, "config.json");
  GLOSSARY = join(DATA, "glossary.json");
  WITH_DATA = folder ? ` --data "${DATA}"` : "";
}

const USER_AGENT = "glossary-cheatsheet/1.0 (a personal cheat sheet builder)";

class Stop extends Error {
  constructor(message, code = 1) {
    super(message);
    this.code = code;
  }
}

const readJson = (file) => JSON.parse(readFileSync(file, "utf8"));
function writeJson(file, value, compact = false) {
  mkdirSync(dirname(file), { recursive: true });
  const tmp = file + ".tmp";
  writeFileSync(tmp, compact ? JSON.stringify(value) : JSON.stringify(value, null, 2) + "\n");
  renameSync(tmp, file);
}

// --- Config ------------------------------------------------------------------------------------------

const DEFAULT_CONFIG = {
  cheatsheet: null,
  sheet: { title: "Glossary", description: "Acronyms and terms, with what they stand for. One entry per term for each source it's from, tagged with the source.", tags: ["glossary", "acronyms"] },
  sections: [],
  sources: { wikipedia: { type: "wikipedia", root: "https://en.wikipedia.org" } }
};

function loadConfig() {
  if (!existsSync(CONFIG)) throw new Stop(`There's no config in ${DATA} yet. Run: node ${join(SKILL, "scripts", "glossary.mjs")} init${WITH_DATA}`);
  const c = readJson(CONFIG);
  const problems = [];
  if (!c.sources || !Object.keys(c.sources).length) problems.push("No sources are configured.");
  for (const [name, s] of Object.entries(c.sources ?? {})) {
    if (!SOURCE_NAME.test(name)) problems.push(`Source "${name}": a name is lowercase letters, numbers and hyphens, up to 30.`);
    if (!s.type && !s.instructions) problems.push(`Source "${name}" needs a "type" (a script in sources/) or "instructions".`);
    if (s.type && !existsSync(join(SKILL, "sources", `${s.type}.mjs`))) problems.push(`Source "${name}": there's no sources/${s.type}.mjs.`);
  }
  for (const s of c.sections ?? []) if (!/^[a-z0-9][a-z0-9-]{0,39}$/.test(s.id ?? "") || !s.title) problems.push(`Section ${JSON.stringify(s)} needs an "id" (lowercase letters, numbers, hyphens) and a "title".`);
  if (problems.length) throw new Stop(`${CONFIG} has problems:\n- ${problems.join("\n- ")}`);
  return c;
}

const loadGlossary = () => (existsSync(GLOSSARY) ? readJson(GLOSSARY) : {});

async function adapter(name, config) {
  const s = config.sources[name];
  if (!s) throw new Stop(`There's no source "${name}". The sources are: ${Object.keys(config.sources).join(", ")}.`);
  if (!s.type) return { s, mod: null };
  return { s, mod: await import(pathToFileURL(join(SKILL, "sources", `${s.type}.mjs`)).href) };
}

const context = (s) => ({ userAgent: USER_AGENT, secret: () => readSecret(s.credential) });

// --- The cheat sheet ---------------------------------------------------------------------------------

/**
 * The website's validator, kept in data/ for a day so each change doesn't fetch it again, and
 * whether it's that kept copy, not one fetched now. With `again`, it's fetched now.
 */
async function validator(again = false) {
  const file = join(DATA, "validate.mjs");
  const kept = !again && existsSync(file) && Date.now() - statSync(file).mtimeMs < 24 * 3600 * 1000;
  if (!kept) {
    try {
      mkdirSync(DATA, { recursive: true });
      await fetchValidator(DATA);
    } catch (e) {
      if (!existsSync(file)) throw new Stop(`The glossary is saved, but the cheat sheet isn't written: ${e.message}. Run "cheatsheet" when online.`, 3);
      console.log(`Couldn't fetch the validator (${e.message}), so the copy from ${statSync(file).mtime.toISOString().slice(0, 10)} is used.`);
    }
  }
  // Node keeps each module it loads, so a copy fetched again is loaded by another name.
  return { check: await import(pathToFileURL(file).href + (again ? "?again" : "")), kept };
}

/** Rebuilds the cheat sheet where the config says, after checking it with the validator, and reports what changed. */
async function writeSheet(g, config) {
  if (!config.cheatsheet) {
    throw new Stop("The glossary is saved, but there's no cheat sheet location yet. ASK THE USER where to put the sheet, then run: config --cheatsheet <file>", 3);
  }
  const file = resolve(home(config.cheatsheet));
  const made = makeSheet(g, config);
  const count = made.sections.reduce((n, s) => n + s.entries.length, 0);
  if (!count) {
    console.log("The glossary is empty, so there's no cheat sheet to write yet.");
    return;
  }
  // The sheet keeps the ID of the one it writes over. If that one is there but can't be read,
  // the glossary is still saved, so the exit code is 3, not 1.
  let sheet;
  try {
    sheet = withKeptId(made, file);
  } catch (e) {
    throw new Stop(`The glossary is saved. ${e.message}`, 3);
  }
  const first = await validator();
  let problems = sheetProblems(first.check, sheet);
  // A copy kept from before the website's format changed may refuse what the website now
  // accepts, such as the sheet's ID, so a refusal by it is checked again with one fetched now.
  if (problems.length && first.kept) problems = sheetProblems((await validator(true)).check, sheet);
  if (problems.length) throw new Stop(`The glossary is saved, but the validator refuses the cheat sheet, so the last good one stays:\n${problems.join("\n")}`, 3);
  let before = null;
  try {
    before = readJson(file);
  } catch {}
  writeJson(file, sheet, true);
  const ch = sheetChanges(before, sheet);
  console.log(`Cheat sheet written: ${file} (${count} entries).`);
  const parts = [["added", ch.added], ["changed", ch.changed], ["removed", ch.removed]].filter(([, l]) => l.length);
  if (parts.length) {
    console.log(`TELL THE USER the cheat sheet changed, naming each entry, so they re-import it into My CheatSheets:`);
    for (const [what, list] of parts) console.log(`  ${what}: ${list.join(", ")}`);
  } else console.log("No entries changed.");
}

async function save(g, config) {
  writeJson(GLOSSARY, sorted(g));
  await writeSheet(g, config);
}

// --- Showing entries ---------------------------------------------------------------------------------

function show(term, source, record, note = "") {
  for (const m of record.meanings) {
    console.log(`${term} [${source}${note}] = ${m.stands_for}`);
    if (m.synopsis) console.log(`  ${m.synopsis}`);
    if (m.context) console.log(`  Context: ${m.context}`);
    const from = [m.ref, m.url].filter(Boolean).join(", ");
    console.log(`  From: ${from || "?"} (added ${m.added ?? "?"})`);
  }
}

function sourceFilter(config, source) {
  if (source && !config.sources[source]) throw new Stop(`There's no source "${source}". The sources are: ${Object.keys(config.sources).join(", ")}.`);
  return source ? [source] : Object.keys(config.sources);
}

// --- Commands ----------------------------------------------------------------------------------------

const commands = {
  init() {
    if (existsSync(CONFIG)) throw new Stop(`${CONFIG} already exists.`);
    writeJson(CONFIG, DEFAULT_CONFIG);
    console.log(`Made ${CONFIG}, with Wikipedia as the only source. Add others as sources/README.md says.`);
  },

  async config(_, o) {
    const c = existsSync(CONFIG) ? readJson(CONFIG) : (commands.init(), readJson(CONFIG));
    let changed = false;
    if (o.cheatsheet) {
      c.cheatsheet = resolve(home(o.cheatsheet));
      if (!c.cheatsheet.toLowerCase().endsWith(".json")) c.cheatsheet = join(c.cheatsheet, "Glossary.json");
      changed = true;
    }
    for (const k of ["title", "description"]) if (o[k]) ((c.sheet ??= {})[k] = o[k]), (changed = true);
    if (changed) writeJson(CONFIG, c);
    console.log(`Config: ${CONFIG}`);
    console.log(`Cheat sheet: ${c.cheatsheet ?? "not set: ask the user where to put it"}`);
    console.log(`Sheet title: ${c.sheet?.title ?? "Glossary"}`);
    console.log(`Sections: ${c.sections?.length ? c.sections.map((s) => s.id).join(", ") + ", other" : "one per first letter"}`);
    console.log(`Sources: ${Object.keys(c.sources ?? {}).join(", ") || "none"}`);
    if (changed && c.cheatsheet) await writeSheet(loadGlossary(), loadConfig());
  },

  async sources() {
    const c = loadConfig();
    let bad = 0;
    for (const name of Object.keys(c.sources)) {
      const { s, mod } = await adapter(name, c);
      const problems = mod?.check?.(s) ?? [];
      let cred = "not needed";
      if (mod?.needsCredential || s.credential) {
        cred = describeCredential(s.credential);
        try {
          readSecret(s.credential);
          cred += ": readable";
        } catch (e) {
          problems.push(e.message);
        }
      }
      bad += problems.length ? 1 : 0;
      console.log(`${name}: ${s.type ? `type ${s.type}, root ${s.root ?? "?"}` : "no script"}, credential ${cred}`);
      if (s.instructions) console.log(`  Instructions: ${s.instructions}`);
      for (const p of problems) console.log(`  PROBLEM: ${p}`);
    }
    if (bad) throw new Stop(`${bad} source(s) need fixing.`);
  },

  lookup([term], o) {
    if (!term) throw new Stop("Give a term to look up.");
    const c = loadConfig();
    const g = loadGlossary();
    const wanted = sourceFilter(c, o.source);
    const st = lookupState(g, term, wanted);
    for (const f of st.found) show(f.term, f.source, f.record);
    // Entries from other sources are shown when no source was asked for, such as one no longer configured.
    if (!o.source) for (const f of st.other) show(f.term, f.source, f.record, ", not a configured source");
    const missing = st.missing.join(", ");
    if (o.source) {
      if (st.have.length) {
        console.log(`STATE: ${o.source} has an entry for ${term}.`);
        console.log(`NEXT: answer from it. Don't search ${o.source} again.`);
        return;
      }
      console.log(`STATE: ${o.source} has no entry for ${term}.${hint(g, term)}`);
      console.log(`NEXT: search ${o.source}, and only ${o.source}. Tell the user it had no entry.`);
      return 1;
    }
    if (!st.missing.length) {
      console.log(`STATE: every source has an entry for ${term}: ${st.have.join(", ")}.`);
      console.log("NEXT: answer from them.");
      return;
    }
    if (st.have.length) {
      console.log(`STATE: entries for ${term} from ${st.have.join(", ")}. No entry from ${missing}.`);
      console.log(`NEXT: answer from the entries above, and don't search ${missing}. Tell the user ${missing} had no entry and that they can ask for ${term} to be looked up there.`);
      return 2;
    }
    console.log(`STATE: no source has an entry for ${term}.${hint(g, term)}`);
    console.log(`NEXT: search every source: ${missing}. Tell the user none had an entry.`);
    return 1;
  },

  search([text], o) {
    if (!text) throw new Stop("Give some text to search for.");
    const c = loadConfig();
    const g = loadGlossary();
    const t = text.toLowerCase();
    let n = 0;
    for (const [term, records] of Object.entries(g)) {
      for (const [source, r] of Object.entries(records)) {
        if (o.source && source !== o.source) continue;
        const ms = r.meanings.filter((m) => [term, m.stands_for, m.synopsis, m.context].some((x) => x?.toLowerCase().includes(t)));
        if (ms.length) show(term, source, { ...r, meanings: ms }, c.sources[source] ? "" : ", not a configured source"), (n += ms.length);
      }
    }
    if (!n) throw new Stop("NOT FOUND");
  },

  list(_, o) {
    const g = loadGlossary();
    for (const [term, records] of Object.entries(g)) {
      const line = Object.entries(records)
        .filter(([s]) => !o.source || s === o.source)
        .map(([s, r]) => `[${s}] ${r.meanings.map((m) => m.stands_for).join(" | ")}`);
      if (line.length) console.log(`${term}: ${line.join("  ")}`);
    }
  },

  async find([name, term], o) {
    if (!name || (!term && !o.phrase)) throw new Stop("Give a source, and a term or --phrase.");
    const c = loadConfig();
    const { s, mod } = await adapter(name, c);
    if (!mod) {
      console.log(`${name} has no script. Search it as its instructions say:\n${s.instructions}`);
      return 4;
    }
    if (s.instructions) console.log(`Instructions for ${name}: ${s.instructions}\n`);
    const results = await mod.find({ term, phrase: o.phrase, limit: Number(o.limit ?? 10) }, s, context(s));
    for (const q of results) {
      console.log(`## ${q.query}${q.total != null ? `  (total ${q.total})` : ""}`);
      for (const r of q.results) {
        console.log(`- ${r.where ? `[${r.where}] ` : ""}${r.title}  (ref: ${r.ref}${r.url ? `, ${r.url}` : ""})`);
        if (r.excerpt) console.log(`  ${r.excerpt.replace(/\n/g, "\n  ")}`);
      }
    }
  },

  async read([name, ref]) {
    if (!name || !ref) throw new Stop("Give a source and a ref from find.");
    const c = loadConfig();
    const { s, mod } = await adapter(name, c);
    if (!mod?.read) {
      console.log(`${name} has no script to read with. Read it as its instructions say:\n${s.instructions ?? "(none)"}`);
      return 4;
    }
    const p = await mod.read(ref, s, context(s));
    console.log(`# ${p.where ? `[${p.where}] ` : ""}${p.title}${p.url ? `\n${p.url}` : ""}\n`);
    console.log(p.text.length > 30000 ? p.text.slice(0, 30000) + "\n… (cut at 30,000 characters)" : p.text);
  },

  async add([term], o) {
    if (!term?.trim()) throw new Stop("Give the term.");
    for (const k of ["source", "stands-for", "synopsis"]) if (!o[k]?.trim()) throw new Stop(`Give --${k}.`);
    const c = loadConfig();
    if (!c.sources[o.source]) throw new Stop(`There's no source "${o.source}". The sources are: ${Object.keys(c.sources).join(", ")}.`);
    const ids = sheetSections(c).map((s) => s.id);
    if (o.section && !c.sections?.length) console.log("No sections are configured, so --section is ignored: the sheet has a section per first letter.");
    else if (o.section && !ids.includes(o.section)) throw new Stop(`There's no section "${o.section}". The sections are: ${ids.join(", ")}.`);
    const g = loadGlossary();
    const meaning = { stands_for: o["stands-for"].trim(), synopsis: o.synopsis.trim() };
    for (const k of ["ref", "url", "context"]) if (o[k]?.trim()) meaning[k] = o[k].trim();
    meaning.added = new Date().toISOString().slice(0, 10);
    const r = addMeaning(g, { term: term.trim(), source: o.source, section: c.sections?.length ? o.section : undefined, meaning });
    console.log(`${r.replaced ? "Replaced" : "Saved"} ${r.term} [${o.source}] = ${meaning.stands_for} (${r.record.meanings.length} meaning(s) from ${o.source}, entry ${r.record.id}${r.record.section ? `, section ${r.record.section}` : ""}).`);
    await save(g, c);
  },

  async remove([term], o) {
    if (!term || !o.source) throw new Stop("Give the term and --source.");
    const c = loadConfig();
    const g = loadGlossary();
    const n = removeMeanings(g, term, o.source, o["stands-for"]);
    if (!n) throw new Stop(`NOT FOUND: ${term} has no ${o["stands-for"] ? `meaning "${o["stands-for"]}" ` : "entry "}from ${o.source}.`);
    console.log(`Removed ${n} meaning(s) of ${term} from ${o.source}.`);
    await save(g, c);
  },

  async section([term, id], o) {
    const c = loadConfig();
    if (!c.sections?.length) throw new Stop("No sections are configured: the sheet has a section per first letter.");
    const ids = sheetSections(c).map((s) => s.id);
    if (!ids.includes(id)) throw new Stop(`There's no section "${id}". The sections are: ${ids.join(", ")}.`);
    const g = loadGlossary();
    let n = 0;
    for (const k of matchingTerms(g, term ?? "")) {
      for (const [s, r] of Object.entries(g[k])) if (!o.source || s === o.source) (r.section = id), n++;
    }
    if (!n) throw new Stop("NOT FOUND");
    console.log(`Moved ${n} entr${n === 1 ? "y" : "ies"} to section ${id}.`);
    await save(g, c);
  },

  async cheatsheet() {
    await writeSheet(loadGlossary(), loadConfig());
  }
};

function hint(g, term) {
  const close = closeTerms(g, term);
  return close.length ? ` Close spellings in the glossary: ${close.join(", ")}. Check them for a near match first.` : "";
}

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: Object.fromEntries(
      ["source", "stands-for", "synopsis", "ref", "url", "context", "section", "phrase", "limit", "cheatsheet", "title", "description", "data"].map((k) => [k, { type: "string" }])
    )
  });
  useData(values.data);
  const [cmd, ...args] = positionals;
  if (!commands[cmd]) throw new Stop(`Commands: ${Object.keys(commands).join(", ")}. See the top of ${fileURLToPath(import.meta.url)}.`);
  return (await commands[cmd](args, values)) ?? 0;
}

main().then(
  (code) => (process.exitCode = code),
  (e) => {
    console.log(e instanceof Stop ? e.message : `ERROR: ${e.message}`);
    process.exitCode = e instanceof Stop ? e.code : 1;
  }
);
