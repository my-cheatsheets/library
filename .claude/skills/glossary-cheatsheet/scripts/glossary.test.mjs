import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { addMeaning, closeTerms, lookupState, makeSheet, newId, removeMeanings, sheetChanges, slug } from "./store.mjs";
import { loadValidator, sheetProblems } from "./validator.mjs";

const m = (stands_for, synopsis = "A thing.") => ({ stands_for, synopsis, ref: "Some page", added: "2026-12-09" });

function glossary() {
  const g = {};
  addMeaning(g, { term: "XS", source: "wiki", meaning: m("Extra Small", "A clothing size.") });
  addMeaning(g, { term: "XS", source: "intranet", meaning: m("Xyz Service") });
  addMeaning(g, { term: "XS", source: "intranet", meaning: m("Cross Sell") });
  addMeaning(g, { term: "Windows 11", source: "wiki", meaning: m("Windows 11", "Windows 11.") });
  addMeaning(g, { term: "MOPs", source: "intranet", meaning: m("Methods of Procedure") });
  return g;
}

test("ids are stable, unique and valid", () => {
  const g = glossary();
  assert.equal(g.XS.wiki.id, "xs-wiki");
  assert.equal(g.XS.intranet.id, "xs-intranet");
  // A term that makes the same slug gets a numbered id, and a replaced meaning keeps the entry's id.
  addMeaning(g, { term: "XS!", source: "wiki", meaning: m("Other") });
  assert.equal(g["XS!"].wiki.id, "xs-wiki-2");
  addMeaning(g, { term: "XS", source: "wiki", meaning: m("extra small", "Changed.") });
  assert.equal(g.XS.wiki.id, "xs-wiki");
  assert.equal(g.XS.wiki.meanings.length, 1);
  assert.match(newId(g, "A".repeat(60), "a-very-long-source-name"), /^[a-z0-9][a-z0-9-]{0,39}$/);
  assert.equal(slug("Café & Co"), "cafe-co");
});

test("lookup state by source", () => {
  const g = glossary();
  let st = lookupState(g, "xs", ["intranet", "wiki"]);
  assert.deepEqual([st.have, st.missing], [["intranet", "wiki"], []]);
  assert.equal(st.found.find((f) => f.source === "intranet").record.meanings.length, 2);
  st = lookupState(g, "windows11", ["intranet", "wiki"]);
  assert.deepEqual([st.have, st.missing], [["wiki"], ["intranet"]]);
  st = lookupState(g, "MOPs", ["wiki"]);
  assert.deepEqual([st.have, st.missing, st.other.length], [[], ["wiki"], 1]);
  st = lookupState(g, "ABC", ["intranet", "wiki"]);
  assert.deepEqual([st.found.length, st.missing], [0, ["intranet", "wiki"]]);
  assert.deepEqual(closeTerms(g, "MOP"), ["MOPs"]);
});

test("one entry per term per source, tagged with the source", () => {
  const g = glossary();
  const sheet = makeSheet(g, { sheet: { title: "Test" }, sources: { wiki: { tag: "Wikipedia" }, intranet: {} } });
  const entries = sheet.sections.flatMap((s) => s.entries);
  const xs = entries.filter((e) => e.label === "XS");
  assert.equal(xs.length, 2);
  const intranet = xs.find((e) => e.id === "xs-intranet");
  assert.deepEqual(intranet.answer, [{ text: "Xyz Service" }, { text: "Cross Sell" }, { tags: ["intranet"] }]);
  assert.match(intranet.detail[0].text, /^Xyz Service: A thing\.\nFrom intranet: Some page$/);
  assert.deepEqual(xs.find((e) => e.id === "xs-wiki").answer.at(-1), { tags: ["Wikipedia"] });
  // A synopsis that only repeats the expansion is left out.
  assert.equal(entries.find((e) => e.label === "Windows 11").detail[0].text, "From Wikipedia: Some page");
  assert.deepEqual(sheet.sections.map((s) => s.id), ["m", "w", "x"]);
});

test("configured sections, and changes between sheets", () => {
  const g = glossary();
  const config = { sections: [{ id: "tech", title: "Tech" }], sources: {} };
  addMeaning(g, { term: "API", source: "wiki", section: "tech", meaning: m("Application Programming Interface") });
  addMeaning(g, { term: "API", source: "intranet", meaning: m("Application Programming Interface") });
  assert.equal(g.API.intranet.section, "tech");
  const before = makeSheet(g, config);
  assert.deepEqual(before.sections.map((s) => [s.id, s.entries.length]), [["tech", 2], ["other", 4]]);
  removeMeanings(g, "XS", "intranet", "Cross Sell");
  removeMeanings(g, "MOPs", "intranet");
  addMeaning(g, { term: "SaaS", source: "wiki", meaning: m("Software as a Service") });
  assert.deepEqual(sheetChanges(before, makeSheet(g, config)), { added: ["SaaS [wiki]"], changed: ["XS [intranet]"], removed: ["MOPs [intranet]"] });
});

test("more than four meanings from a source", () => {
  const g = {};
  for (const x of ["A", "B", "C", "D", "E", "F"]) addMeaning(g, { term: "ZZ", source: "wiki", meaning: m(`Zed ${x}`) });
  const e = makeSheet(g, { sources: {} }).sections[0].entries[0];
  assert.equal(e.answer.length, 5);
  assert.equal(e.detail.length, 6);
});

test("the website's validator accepts the sheet", async () => {
  const g = glossary();
  for (let i = 0; i < 12; i++) addMeaning(g, { term: "Many", source: "wiki", meaning: m(`Meaning ${i}`, "x".repeat(900)) });
  const v = await loadValidator(process.env.VALIDATOR);
  assert.deepEqual(sheetProblems(v, makeSheet(g, { sheet: { title: "Test", tags: ["glossary"] }, sources: {} })), []);
});

/** Runs a glossary command, as the skill does. */
const GLOSSARY = fileURLToPath(new URL("./glossary.mjs", import.meta.url));
const cli = (...args) => spawnSync(process.execPath, [GLOSSARY, ...args], { encoding: "utf8" });

test("keeps the glossary, and exits 3, when the sheet it writes over can't be read, so its ID can't be kept", (t) => {
  const data = mkdtempSync(join(tmpdir(), "glossary-data-"));
  const sheets = mkdtempSync(join(tmpdir(), "glossary-sheets-"));
  t.after(() => [data, sheets].forEach((dir) => rmSync(dir, { recursive: true, force: true })));
  const file = join(sheets, "Glossary.json");
  writeFileSync(file, "{ broken");
  assert.equal(cli("init", "--data", data).status, 0);
  // While the glossary is empty there's no sheet to write, so the one there isn't read.
  const config = cli("config", "--cheatsheet", file, "--data", data);
  assert.equal(config.status, 0, config.stdout);
  const added = cli("add", "SaaS", "--source", "wikipedia", "--stands-for", "Software as a service", "--synopsis", "Software rented over the internet.", "--data", data);
  assert.equal(added.status, 3, added.stdout);
  assert.match(added.stdout, /^The glossary is saved\. .*Glossary\.json isn't a sheet that can be read/m);
  assert.equal(cli("lookup", "SaaS", "--data", data).status, 0);
  assert.equal(readFileSync(file, "utf8"), "{ broken");
});

/**
 * Runs a glossary command with a stand-in for fetch, which serves `website` as the website's
 * validator, or with none, fails as if offline.
 */
const cliFetching = (website, ...args) => {
  const fetch = website === undefined ? 'async () => { throw new Error("offline"); }' : `async () => new Response(${JSON.stringify(website)})`;
  const standIn = `data:text/javascript,${encodeURIComponent(`globalThis.fetch = ${fetch};`)}`;
  return spawnSync(process.execPath, ["--import", standIn, GLOSSARY, ...args], { encoding: "utf8" });
};

test("checks a refusal by the validator it kept again, with one fetched now, as the kept one may be older than the website's", (t) => {
  const data = mkdtempSync(join(tmpdir(), "glossary-data-"));
  const sheets = mkdtempSync(join(tmpdir(), "glossary-sheets-"));
  t.after(() => [data, sheets].forEach((dir) => rmSync(dir, { recursive: true, force: true })));
  const file = join(sheets, "Glossary.json");
  assert.equal(cli("init", "--data", data).status, 0);
  assert.equal(cli("config", "--cheatsheet", file, "--data", data).status, 0);
  // The copy kept today refuses an ID, as the website's did before step 75. The website's accepts it.
  const kept = join(data, "validate.mjs");
  writeFileSync(kept, 'export const report = (text) => (JSON.parse(text).id ? { lines: ["Not valid", "/id: not allowed"], code: 1 } : { lines: ["Valid"], code: 0 });\n');
  const website = 'export const report = () => ({ lines: ["Valid"], code: 0 });\n';

  const offline = cliFetching(undefined, "add", "SaaS", "--source", "wikipedia", "--stands-for", "Software as a service", "--synopsis", "Software rented over the internet.", "--data", data);
  assert.equal(offline.status, 3, offline.stdout);
  assert.match(offline.stdout, /Couldn't fetch the validator \(offline\), so the copy from \d{4}-\d{2}-\d{2} is used/);
  assert.match(offline.stdout, /the validator refuses the cheat sheet[^]*\/id: not allowed/);
  assert.equal(existsSync(file), false);

  const online = cliFetching(website, "cheatsheet", "--data", data);
  assert.equal(online.status, 0, online.stdout);
  assert.match(JSON.parse(readFileSync(file, "utf8")).id, /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
  assert.equal(readFileSync(kept, "utf8"), website);
});
