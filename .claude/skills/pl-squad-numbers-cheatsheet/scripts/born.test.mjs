import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { clubMap, matchBorn, withBorn } from "./born.mjs";

const script = fileURLToPath(new URL("./born.mjs", import.meta.url));

const el = (team, first, second, birth, extra = {}) => ({ team, first_name: first, second_name: second, web_name: second, known_name: null, birth_date: birth, ...extra });
const fpl = {
  teams: [{ id: 1, name: "Arsenal" }, { id: 2, name: "Spurs" }],
  elements: [
    el(1, "David", "Raya Martín", "1995-09-15"),
    el(1, "Benjamin", "White", "1997-10-08"),
    el(1, "Martin", "Ødegaard", "1998-12-17"),
    el(1, "Gabriel", "dos Santos Magalhães", "1997-12-19", { known_name: "Gabriel Magalhães" }),
    el(1, "Gabriel", "Fernando de Jesus", "1997-04-03", { known_name: "Gabriel Jesus" }),
    el(1, "Youth", "Player", null),
    el(2, "Andrew", "Robertson", "1994-03-11"),
    el(2, "Đorđe", "Petrović", "1999-10-08")
  ]
};
const players = (clubs) => ({
  season: "test",
  clubs: Object.fromEntries(Object.entries(clubs).map(([club, names]) => [club, { source: "s", players: names.map((name, i) => ({ number: i + 1, name, position: "defender", country: "England" })) }]))
});
const status = (r, club, name) => r.results.find((x) => x.club === club && x.name === name);

test("maps Fantasy Premier League's club names to ours, and names any it can't", () => {
  assert.deepEqual(clubMap(fpl.teams, ["Arsenal", "Tottenham Hotspur"]), { map: { 1: "Arsenal", 2: "Tottenham Hotspur" }, missing: [] });
  assert.deepEqual(clubMap([{ id: 3, name: "Wrexham" }], ["Wrexham AFC"]).missing, ["Wrexham AFC"]);
});

test("a match is sure when every word of the name is in one of its names, accents ignored", () => {
  const r = matchBorn(players({ Arsenal: ["David Raya", "Martin Odegaard", "Gabriel Magalhaes"] }), fpl);
  assert.deepEqual(["David Raya", "Martin Odegaard", "Gabriel Magalhaes"].map((n) => [status(r, "Arsenal", n).status, status(r, "Arsenal", n).born]), [
    ["sure", "1995-09-15"],
    ["sure", "1998-12-17"],
    ["sure", "1997-12-19"]
  ]);
});

test("a surname and first initial is a weak match, taken but listed to check", () => {
  const r = matchBorn(players({ Arsenal: ["Ben White"], "Tottenham Hotspur": ["Andy Robertson", "Djordje Petrovic"] }), fpl);
  assert.equal(status(r, "Arsenal", "Ben White").status, "weak");
  assert.equal(status(r, "Arsenal", "Ben White").born, "1997-10-08");
  assert.equal(status(r, "Tottenham Hotspur", "Djordje Petrovic").born, "1999-10-08");
});

test("more than one candidate, or none, leaves no date", () => {
  const r = matchBorn(players({ Arsenal: ["Gabriel", "Nobody Here"] }), fpl);
  assert.deepEqual([status(r, "Arsenal", "Gabriel").status, status(r, "Arsenal", "Gabriel").born], ["ambiguous", null]);
  assert.deepEqual([status(r, "Arsenal", "Nobody Here").status, status(r, "Arsenal", "Nobody Here").born], ["none", null]);
});

test("a player it has with no date of birth has none", () => {
  const r = matchBorn(players({ Arsenal: ["Youth Player"] }), fpl);
  assert.deepEqual([status(r, "Arsenal", "Youth Player").status, status(r, "Arsenal", "Youth Player").born], ["no date", null]);
});

test("overrides settle a match, or reject one, and unused ones are listed", () => {
  const overrides = { bornMatch: { "Arsenal|Gabriel": "Gabriel Fernando de Jesus", "Arsenal|Gone": "X Y" }, bornNoMatch: ["Arsenal|Ben White"] };
  const r = matchBorn(players({ Arsenal: ["Gabriel", "Ben White"] }), fpl, overrides);
  assert.deepEqual([status(r, "Arsenal", "Gabriel").status, status(r, "Arsenal", "Gabriel").born], ["override", "1997-04-03"]);
  assert.deepEqual([status(r, "Arsenal", "Ben White").status, status(r, "Arsenal", "Ben White").born], ["rejected", null]);
  assert.deepEqual(r.unused, ["Arsenal|Gone"]);
});

test("an override naming no one at the club is a problem", () => {
  const r = matchBorn(players({ Arsenal: ["Gabriel"] }), fpl, { bornMatch: { "Arsenal|Gabriel": "Gabriel Nobody" } });
  assert.match(r.problems.join(), /Arsenal\|Gabriel: no "Gabriel Nobody" at Arsenal/);
});

test("one of its players matched to two on the sheet is listed", () => {
  const r = matchBorn(players({ Arsenal: ["David Raya", "Dave Raya"] }), fpl);
  assert.deepEqual(r.twice, ["Arsenal: David Raya Martín ← David Raya, Dave Raya"]);
});

test("writes born after the country, replacing any old date", () => {
  const data = players({ Arsenal: ["David Raya", "Nobody Here"] });
  data.clubs.Arsenal.players[1].born = "2000-01-01";
  const out = withBorn(data, matchBorn(data, fpl));
  assert.deepEqual(Object.keys(out.clubs.Arsenal.players[0]), ["number", "name", "position", "country", "born"]);
  assert.deepEqual(out.clubs.Arsenal.players.map((p) => p.born), ["1995-09-15", null]);
});

/** Runs the script on a season in a new folder. */
function run(names, fplData) {
  const dir = mkdtempSync(join(tmpdir(), "pl-born-"));
  mkdirSync(join(dir, "test"));
  writeFileSync(join(dir, "test", "players.json"), JSON.stringify(players(names)));
  writeFileSync(join(dir, "fpl.json"), JSON.stringify(fplData));
  const r = spawnSync(process.execPath, [script, "--season", "test", "--data", dir, "--fpl", join(dir, "fpl.json")], { encoding: "utf8" });
  return { code: r.status, stdout: r.stdout, stderr: r.stderr, players: JSON.parse(readFileSync(join(dir, "test", "players.json"), "utf8")) };
}

test("exits 0 and writes the dates when every match is sure", () => {
  const r = run({ Arsenal: ["David Raya"] }, fpl);
  assert.equal(r.code, 0, r.stderr);
  assert.equal(r.players.clubs.Arsenal.players[0].born, "1995-09-15");
});

test("exits 2 and writes the dates when there are matches to check", () => {
  const r = run({ Arsenal: ["Ben White"] }, fpl);
  assert.equal(r.code, 2);
  assert.match(r.stdout, /TO CHECK[\s\S]*Arsenal\|Ben White → Benjamin White/);
  assert.equal(r.players.clubs.Arsenal.players[0].born, "1997-10-08");
});

test("exits 1 and writes nothing for a club it can't map", () => {
  const r = run({ "Wrexham AFC": ["David Raya"] }, fpl);
  assert.equal(r.code, 1);
  assert.match(r.stderr, /Wrexham AFC/);
  assert.equal("born" in r.players.clubs["Wrexham AFC"].players[0], false);
});
