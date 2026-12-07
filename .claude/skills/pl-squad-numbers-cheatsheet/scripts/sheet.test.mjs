import { test } from "node:test";
import assert from "node:assert/strict";
import { bornText, makeSheet, readSheet, slug, sortClubs } from "./sheet.mjs";

test("a club's id is a slug, with & as and", () => {
  assert.equal(slug("Brighton & Hove Albion"), "brighton-and-hove-albion");
  assert.equal(slug("AFC Bournemouth"), "afc-bournemouth");
});

test("clubs are in A–Z order, ignoring a leading AFC", () => {
  assert.deepEqual(sortClubs(["Brentford", "AFC Bournemouth", "Aston Villa", "Arsenal"]), ["Arsenal", "Aston Villa", "AFC Bournemouth", "Brentford"]);
});

const clubs = {
  Brentford: [{ number: 9, name: "Igor Thiago", position: "forward", country: "Brazil", list: "squad", alt: [] }],
  Arsenal: [
    { number: 22, name: "Ben White", position: "defender", country: "England", list: null, alt: [] },
    { number: 1, name: "David Raya", position: "goalkeeper", country: "Spain", born: "1995-09-15", list: "squad", alt: [] },
    { number: 49, name: "Max Dowman", position: "midfielder", country: null, list: "under21", alt: ["Maxwell Dowman"] }
  ]
};

test("makes one section per club, with entries in number order", () => {
  const s = makeSheet(clubs);
  assert.equal(s.schemaVersion, 1);
  assert.deepEqual(s.tags, ["football"]);
  assert.deepEqual(Object.keys(s), ["schemaVersion", "title", "description", "tags", "sections"]);
  assert.deepEqual(s.sections.map((x) => x.id), ["arsenal", "brentford"]);
  assert.deepEqual(s.sections[0].entries.map((e) => e.id), ["arsenal-1", "arsenal-22", "arsenal-49"]);
  assert.equal(s.sections[0].entries[0].label, "1. David Raya");
});

test("tags are club, position, then registration, and a player on no list has no registration tag", () => {
  const tags = makeSheet(clubs).sections[0].entries.map((e) => e.answer.at(-1).tags);
  assert.deepEqual(tags, [
    ["Arsenal", "goalkeeper", "PL Squad"],
    ["Arsenal", "defender"],
    ["Arsenal", "midfielder", "PL U21"]
  ]);
});

test("the country, then the date of birth, are text above the tags, each left out when unknown", () => {
  const [raya, white, dowman] = makeSheet(clubs).sections[0].entries.map((e) => e.answer);
  assert.deepEqual(raya, [{ text: "Spain" }, { text: "Born 15 September 1995" }, { tags: ["Arsenal", "goalkeeper", "PL Squad"] }]);
  assert.deepEqual(white, [{ text: "England" }, { tags: ["Arsenal", "defender"] }]);
  assert.deepEqual(dowman, [{ tags: ["Arsenal", "midfielder", "PL U21"] }]);
});

test("a date of birth is written as d MMMM yyyy, with the month in full", () => {
  assert.equal(bornText("2006-01-01"), "Born 1 January 2006");
  assert.equal(bornText("1995-09-15"), "Born 15 September 1995");
  assert.throws(() => bornText("15/09/1995"), /YYYY-MM-DD/);
  assert.throws(() => bornText("1995-02-30"), /not a real date/);
});

test("alternative names are kept, and left out when there are none", () => {
  const [raya, , dowman] = makeSheet(clubs).sections[0].entries;
  assert.equal("alt" in raya, false);
  assert.deepEqual(dowman.alt, ["Maxwell Dowman"]);
  assert.deepEqual(Object.keys(dowman), ["id", "label", "alt", "answer"]);
});

test("reads a sheet back into players", () => {
  const players = readSheet(makeSheet(clubs));
  assert.deepEqual(players.find((p) => p.name === "Max Dowman"), {
    club: "Arsenal",
    number: 49,
    name: "Max Dowman",
    position: "midfielder",
    country: null,
    born: null,
    list: "under21",
    alt: ["Maxwell Dowman"]
  });
  const white = players.find((p) => p.name === "Ben White");
  assert.equal(white.list, null);
  assert.equal(white.country, "England");
  const raya = players.find((p) => p.name === "David Raya");
  assert.deepEqual([raya.country, raya.born], ["Spain", "1995-09-15"]);
});

test("refuses to read a label that isn't a number and a name", () => {
  const s = makeSheet(clubs);
  s.sections[0].entries[0].label = "David Raya";
  assert.throws(() => readSheet(s), /Not "<number>. <name>"/);
});
