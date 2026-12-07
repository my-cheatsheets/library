import { test } from "node:test";
import assert from "node:assert/strict";
import { diff, report, sameNames } from "./diff.mjs";

const p = (club, number, name, position = "defender", list = "squad", country = "England") => ({ club, number, name, position, country, born: null, list, alt: [] });
const before = [
  p("Arsenal", 1, "David Raya", "goalkeeper"),
  p("Arsenal", 4, "Ben White"),
  p("Liverpool", 3, "Andy Robertson"),
  p("Chelsea", 10, "Cole Palmer", "midfielder"),
  p("Fulham", 30, "Youngster", "forward", "under21")
];

test("finds no changes between a sheet and itself", () => {
  const c = diff(before, before);
  assert.ok(Object.values(c).every((x) => x.length === 0));
  assert.equal(report(c), "No changes.");
});

test("finds each kind of change", () => {
  const after = [
    p("Arsenal", 1, "David Raya", "goalkeeper"),
    p("Arsenal", 2, "Ben White"),
    p("Tottenham Hotspur", 3, "Andy Robertson"),
    p("Fulham", 30, "Youngster", "midfielder", "squad", "Wales"),
    p("Arsenal", 7, "New Signing", "forward")
  ];
  after[0] = { ...after[0], born: "1995-09-15" };
  assert.deepEqual(diff(before, after), {
    joined: ["New Signing: Arsenal, 7"],
    left: ["Cole Palmer: Chelsea, 10"],
    moved: ["Andy Robertson: Liverpool 3 → Tottenham Hotspur 3"],
    number: ["Ben White (Arsenal): 4 → 2"],
    position: ["Youngster (Fulham): forward → midfielder"],
    country: ["Youngster (Fulham): England → Wales"],
    born: ["David Raya (Arsenal): none → 1995-09-15"],
    registration: ["Youngster (Fulham): PL U21 → PL Squad"]
  });
});

test("a player who comes off the lists shows as none", () => {
  const after = before.map((x) => (x.name === "Ben White" ? { ...x, list: null } : x));
  assert.deepEqual(diff(before, after).registration, ["Ben White (Arsenal): PL Squad → none"]);
});

test("the report lists only the kinds that changed", () => {
  const r = report({ joined: ["A: B, 1"], left: [], moved: [], number: [], position: [], country: [], born: [], registration: [] });
  assert.equal(r, "Joined (1):\n  A: B, 1");
});

test("finds names used more than once", () => {
  assert.deepEqual(sameNames([...before, p("Everton", 5, "Ben White")]), ["Ben White"]);
});
