import { test } from "node:test";
import assert from "node:assert/strict";
import { fold, matchClub } from "./match.mjs";

const lists = {
  squad: ["Raya Martin, David", "White, Benjamin", "Taylor, Jack Henry", "Junqueira de Jesus, Joao Pedro", "Bailey-Joseph, Brando Nyle"],
  under21: ["Taylor, Thomas Jack", "Franco da Rocha dos Santos, Alysson Edward", "Sanchez Velasco, Juan Luis", "Odegaard, Martin"]
};
const players = (...names) => names.map((name, i) => ({ number: i + 1, name, position: "midfielder" }));
const one = (name, overrides) => matchClub("Club", players(name), lists, overrides).results[0];

test("folds accents and Nordic letters", () => {
  assert.equal(fold("Martin Ødegaard"), "martin odegaard");
  assert.equal(fold("Gyökeres"), "gyokeres");
  assert.equal(fold("Đorđe Petrović"), "dorde petrovic");
  assert.equal(fold("Kadıoğlu"), "kadioglu");
});

test("a first name and surname found in the listed name is a strong match", () => {
  const r = one("David Raya");
  assert.equal(r.status, "matched");
  assert.equal(r.list, "squad");
  assert.equal(r.listed, "Raya Martin, David");
});

test("accents don't stop a match", () => {
  assert.equal(one("Martin Ødegaard").list, "under21");
});

test("every word in the listed name is a match, as for Joao Pedro", () => {
  const r = one("Joao Pedro");
  assert.equal(r.status, "matched");
  assert.equal(r.list, "squad");
});

test("a surname alone, or a single name, is weak but taken", () => {
  assert.deepEqual([one("Ben White").status, one("Ben White").list], ["weak", "squad"]);
  assert.deepEqual([one("Alysson").status, one("Alysson").list], ["weak", "under21"]);
});

test("two candidates are ambiguous and not tagged, until an override chooses", () => {
  const r = one("Tom Taylor");
  assert.equal(r.status, "ambiguous");
  assert.equal(r.list, null);
  assert.equal(r.candidates.length, 2);
  const o = one("Tom Taylor", { match: { "Club|Tom Taylor": "Taylor, Thomas Jack" } });
  assert.deepEqual([o.status, o.list], ["override", "under21"]);
});

test("an override matches a name the matching can't, such as a nickname", () => {
  assert.equal(one("Juanlu").status, "none");
  const r = one("Juanlu", { match: { "Club|Juanlu": "Sanchez Velasco, Juan Luis" } });
  assert.deepEqual([r.status, r.list], ["override", "under21"]);
});

test("noMatch refuses a candidate who is a different player", () => {
  assert.equal(one("Vincent Joseph").status, "weak");
  const r = one("Vincent Joseph", { noMatch: ["Club|Vincent Joseph"] });
  assert.deepEqual([r.status, r.list], ["rejected", null]);
});

test("an override naming someone not on the lists is not used, and the matching runs as usual", () => {
  const m = matchClub("Club", players("Ben White"), lists, { match: { "Club|Ben White": "Nobody, Here" } });
  assert.equal(m.results[0].status, "weak");
  assert.equal(m.used.size, 0);
});

test("overrides only apply to their own club", () => {
  const m = matchClub("Other", players("Juanlu"), lists, { match: { "Club|Juanlu": "Sanchez Velasco, Juan Luis" } });
  assert.equal(m.results[0].status, "none");
});

test("a player on neither list has no list", () => {
  assert.deepEqual([one("Richarlison").status, one("Richarlison").list], ["none", null]);
});

test("reports a listed player matched to two on the sheet, and the listed players no one matched", () => {
  const m = matchClub("Club", players("Ben White", "Benjamin White"), lists);
  assert.deepEqual(m.twice, [{ club: "Club", listed: "White, Benjamin", players: ["Ben White", "Benjamin White"] }]);
  assert.ok(m.unmatched.some((u) => u.name === "Raya Martin, David" && u.list === "squad"));
  assert.ok(!m.unmatched.some((u) => u.name === "White, Benjamin"));
});
