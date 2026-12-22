import { test, before } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { build, checkData } from "./build.mjs";
import { makeSheet } from "./sheet.mjs";
import { fetchValidator, loadValidator, sheetProblems } from "./validator.mjs";

const script = fileURLToPath(new URL("./build.mjs", import.meta.url));
const dataDir = fileURLToPath(new URL("../data", import.meta.url));

// The website's validator, fetched once for all the tests, so they need the website, or the
// copy VALIDATOR names, as for the other skills.
let validatorFile;
let validator;
before(async () => {
  validatorFile = process.env.VALIDATOR ?? (await fetchValidator(mkdtempSync(join(tmpdir(), "pl-validator-"))));
  validator = await loadValidator(validatorFile);
});

/** 20 clubs, each with a goalkeeper and a defender. */
function season() {
  const clubs = {};
  const lists = { clubs: {} };
  for (let i = 0; i < 20; i++) {
    const club = `Club ${String.fromCharCode(65 + i)}`;
    clubs[club] = {
      source: "https://example.com/squads",
      players: [
        { number: 1, name: `Keeper ${i} Smith`, position: "goalkeeper" },
        { number: 2, name: `Back ${i} Jones`, position: "defender" }
      ]
    };
    lists.clubs[club] = { squad: [`Smith, Keeper ${i}`], under21: [`Jones, Back ${i}`] };
  }
  return { players: { season: "test", clubs }, lists };
}

test("checks the season's data", () => {
  const { players, lists } = season();
  assert.deepEqual(checkData(players, lists), []);
  const a = players.clubs["Club A"].players;
  a.push({ number: 1, name: "Second Keeper", position: "goalie", country: "", born: "15/09/1995" });
  delete players.clubs["Club A"].source;
  delete lists.clubs["Club T"];
  const problems = checkData(players, lists).join("\n");
  assert.match(problems, /Keeper 0 Smith and Second Keeper both have number 1/);
  assert.match(problems, /Second Keeper: the position must be one of/);
  assert.match(problems, /Second Keeper: the country must be a name, or null if no source gives one/);
  assert.match(problems, /Second Keeper: the date of birth must be a real date as YYYY-MM-DD, or null if no source gives one/);
  assert.match(problems, /Club A 2 Back 0 Jones: no source/);
  assert.match(problems, /lists.json has no lists for Club T/);
});

test("refuses a season without 20 clubs", () => {
  const { players } = season();
  delete players.clubs["Club A"];
  assert.match(checkData(players, null).join(), /19 clubs, not 20/);
});

test("refuses a player there twice in one club", () => {
  const { players } = season();
  players.clubs["Club A"].players.push({ number: 3, name: "Keeper 0 Smith", position: "goalkeeper" });
  assert.match(checkData(players, null).join(), /Keeper 0 Smith is there twice/);
});

test("checks the format's limits, such as a club name too long for a tag", () => {
  const { players } = season();
  players.clubs["A Club Name Far Too Long For A Tag"] = players.clubs["Club A"];
  delete players.clubs["Club A"];
  assert.match(build({ players, lists: null, validator }).limits.join(), /tag 1 is 34 characters long\. The limit is 30/);
});

test("with lists, a player on neither list is left out", () => {
  const { players, lists } = season();
  lists.clubs["Club A"].squad = [];
  const r = build({ players, lists });
  assert.deepEqual(r.sheet.sections[0].entries.map((e) => e.label), ["2. Back 0 Jones"]);
  assert.equal(r.rows.find((x) => x.name === "Keeper 0 Smith").status, "none");
});

test("a player with no position has no position tag, and one with an unknown position is refused", () => {
  const { players, lists } = season();
  players.clubs["Club A"].players[0].position = null;
  assert.deepEqual(checkData(players, lists), []);
  assert.deepEqual(build({ players, lists }).sheet.sections[0].entries[0].answer.at(-1).tags, ["Club A", "PL Squad"]);
  players.clubs["Club A"].players[0].position = "sweeper";
  assert.match(checkData(players, lists).join(), /position must be one of/);
});

test("checks the sheet's own tags against the limits", () => {
  const sheet = makeSheet({ Club: [{ number: 1, name: "X", position: "forward", list: null }] });
  assert.deepEqual(sheetProblems(validator, sheet), []);
  sheet.tags = ["A sheet tag far too long to be allowed"];
  assert.match(sheetProblems(validator, sheet).join(), /Sheet: tag 1 is 38 characters long\. The limit is 30/);
  sheet.tags = Array.from({ length: 11 }, (_, i) => `t${i}`);
  assert.match(sheetProblems(validator, sheet).join(), /Sheet: the tags list has 11 items\. The limit is 10/);
});

test("without lists, every player is kept, with no registration tag", () => {
  const { players } = season();
  const r = build({ players, lists: null });
  assert.equal(r.sheet.sections.length, 20);
  assert.ok(r.sheet.sections.every((s) => s.entries.every((e) => e.answer.at(-1).tags.length === 2)));
});

test("a player's country and date of birth come from the data, and are left out when null", () => {
  const { players } = season();
  Object.assign(players.clubs["Club A"].players[0], { country: "Spain", born: "1995-09-15" });
  Object.assign(players.clubs["Club A"].players[1], { country: null, born: null });
  const answers = build({ players, lists: null }).sheet.sections[0].entries.map((e) => e.answer);
  assert.deepEqual(answers, [
    [{ text: "Spain" }, { text: "Born 15 September 1995" }, { tags: ["Club A", "goalkeeper"] }],
    [{ tags: ["Club A", "defender"] }]
  ]);
});

test("with lists, players get PL Squad or PL U21", () => {
  const { players, lists } = season();
  const r = build({ players, lists });
  assert.deepEqual(r.sheet.sections[0].entries.map((e) => e.answer.at(-1).tags), [
    ["Club A", "goalkeeper", "PL Squad"],
    ["Club A", "defender", "PL U21"]
  ]);
});

test("keeps the previous sheet's alternative names, and overrides.alt wins", () => {
  const { players } = season();
  const previous = build({ players, lists: null, overrides: { alt: { "Keeper 0 Smith": ["Keeps"] } } }).sheet;
  assert.deepEqual(previous.sections[0].entries[0].alt, ["Keeps"]);
  assert.deepEqual(build({ players, lists: null, previous }).sheet.sections[0].entries[0].alt, ["Keeps"]);
  const r = build({ players, lists: null, previous, overrides: { alt: { "Keeper 0 Smith": ["New"] } } });
  assert.deepEqual(r.sheet.sections[0].entries[0].alt, ["New"]);
});

test("reports the changes from the previous sheet", () => {
  const { players } = season();
  const previous = build({ players, lists: null }).sheet;
  players.clubs["Club A"].players[0].number = 13;
  const r = build({ players, lists: null, previous });
  assert.deepEqual(r.changes.number, ["Keeper 0 Smith (Club A): 1 → 13"]);
});

test("lists overrides that weren't used", () => {
  const { players, lists } = season();
  const r = build({ players, lists, overrides: { match: { "Club A|Nobody": "Smith, Keeper 0" }, noMatch: ["Club B|Gone"] } });
  assert.deepEqual(r.unused, ["Club A|Nobody", "Club B|Gone"]);
});

// The season's data stays on the machine it was made on, as git ignores it.
const noSeason = !existsSync(join(dataDir, "2026-27", "players.json")) && "there's no 2026-27 data on this machine";

test("rebuilds the 2026-27 sheet with 455 PL Squad and 151 PL U21, leaving out 22 on neither list", { skip: noSeason }, () => {
  const read = (f) => JSON.parse(readFileSync(join(dataDir, f), "utf8"));
  const r = build({ players: read("2026-27/players.json"), lists: read("2026-27/lists.json"), overrides: read("overrides.json"), validator });
  assert.deepEqual(r.problems, []);
  assert.deepEqual(r.limits, []);
  const count = (list) => r.rows.filter((x) => x.list === list).length;
  assert.deepEqual([r.rows.length, count("squad"), count("under21"), count(null)], [628, 455, 151, 22]);
  assert.equal(r.sheet.sections.reduce((n, s) => n + s.entries.length, 0), 606);
  assert.deepEqual(r.unused, []);
  assert.ok(!r.rows.some((x) => x.status === "weak" || x.status === "ambiguous"));
});

/** Writes a season into a new folder, and runs the build on it, writing the sheet to `out` or a new file. */
function run(players, lists, overrides, out) {
  const dir = mkdtempSync(join(tmpdir(), "pl-build-"));
  mkdirSync(join(dir, "test"));
  writeFileSync(join(dir, "test", "players.json"), JSON.stringify(players));
  if (lists) writeFileSync(join(dir, "test", "lists.json"), JSON.stringify(lists));
  if (overrides) writeFileSync(join(dir, "overrides.json"), JSON.stringify(overrides));
  out ??= join(dir, "out", "sheet.json");
  const r = spawnSync(process.execPath, [script, "--season", "test", "--data", dir, "--out", out, "--validator", validatorFile], { encoding: "utf8" });
  return { code: r.status, out, stdout: r.stdout, stderr: r.stderr };
}

test("exits 0 and writes the sheet when all is well", () => {
  const { players, lists } = season();
  const r = run(players, lists);
  assert.equal(r.code, 0, r.stderr);
  assert.equal(JSON.parse(readFileSync(r.out, "utf8")).sections.length, 20);
});

test("keeps the ID of the sheet it writes over, after the schema version, so Import offers to replace it (website spec 75)", () => {
  const { players, lists } = season();
  const first = run(players, lists);
  assert.equal(first.code, 0, first.stderr);
  const { id, ...rest } = JSON.parse(readFileSync(first.out, "utf8"));
  assert.deepEqual(Object.keys(JSON.parse(readFileSync(first.out, "utf8"))).slice(0, 2), ["schemaVersion", "id"]);
  const again = run(players, lists, undefined, first.out);
  assert.equal(again.code, 0, again.stderr);
  assert.deepEqual(JSON.parse(readFileSync(first.out, "utf8")), { id, ...rest });
  assert.notEqual(JSON.parse(readFileSync(run(players, lists).out, "utf8")).id, id);
});

test("exits 2 and writes the sheet when there's a match to check", () => {
  const { players, lists } = season();
  players.clubs["Club A"].players[0].name = "Kip Smith";
  const r = run(players, lists);
  assert.equal(r.code, 2);
  assert.match(r.stdout, /TO CHECK: weak matches[\s\S]*Club A\|Kip Smith → Smith, Keeper 0 \(squad\)/);
  assert.ok(existsSync(r.out));
  const fixed = run(players, lists, { match: { "Club A|Kip Smith": "Smith, Keeper 0" } });
  assert.equal(fixed.code, 0, fixed.stdout);
});

test("exits 1 and writes nothing when the data has a problem", () => {
  const { players, lists } = season();
  players.clubs["Club A"].players[0].position = "sweeper";
  const r = run(players, lists);
  assert.equal(r.code, 1);
  assert.match(r.stderr, /position must be one of/);
  assert.ok(!existsSync(r.out));
});

test("exits 3 and writes nothing when the sheet would break a limit", () => {
  const { players } = season();
  players.clubs["A Club Name Far Too Long For A Tag"] = players.clubs["Club A"];
  delete players.clubs["Club A"];
  const r = run(players, null);
  assert.equal(r.code, 3);
  assert.match(r.stderr, /tag 1 is 34 characters long\. The limit is 30/);
  assert.ok(!existsSync(r.out));
});
