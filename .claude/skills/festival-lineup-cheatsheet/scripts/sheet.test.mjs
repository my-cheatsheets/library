import { test } from "node:test";
import assert from "node:assert/strict";
import { fit, genreTags, makeSheet, mergeMembers, slug } from "./sheet.mjs";
import { diff } from "./diff.mjs";
import { loadValidator, sheetProblems } from "./validator.mjs";

const lineup = {
  festival: "Test Fest",
  year: 2027,
  sheet: { title: "Test Fest 2027 Lineup", description: "A test.", tags: ["music"] },
  days: [],
  sources: { official: { url: "https://example.com" } },
  bands: [
    { name: "Big Band", headliner: true, source: "official", announced: "2026-11-12" },
    { name: "Mötley Test", source: "official" },
    { name: "The Other", source: "official", official: false },
    { name: "Nobody Knows", source: "official" }
  ]
};
const research = {
  "Big Band": {
    wikipedia: { url: "https://en.wikipedia.org/wiki/Big_Band", genres: ["Pop-punk", "Punk rock"], origin: "Leeds, England", formed: 1999, members: [{ name: "A", roles: "vocals" }, { name: "B", roles: null }], pastMembers: ["C"] },
    musicbrainz: null,
    deezer: { url: "https://www.deezer.com/artist/1", related: ["Outside Act", "The Other"], top: ["Song"] }
  },
  "Mötley Test": { wikipedia: null, musicbrainz: { url: "https://musicbrainz.org/artist/x", genres: ["punk rock", "pop punk"], origin: null, formed: null, members: [], pastMembers: [] }, deezer: null },
  "The Other": { wikipedia: null, musicbrainz: null, deezer: null },
  "Nobody Knows": { wikipedia: null, musicbrainz: null, deezer: null }
};
const notes = { "Big Band": { style: "Loud and fast." }, "The Other": { solo: true, style: "A singer." } };

const sheet = makeSheet(lineup, research, notes);
const entry = (id) => sheet.sections.flatMap((s) => s.entries).find((e) => e.id === id);

test("ids and genre tags", () => {
  assert.equal(slug("Mötley Crüe"), "motley-crue");
  assert.equal(slug("Heaven’s Basement"), "heavens-basement");
  assert.equal(slug("Reclus.É"), "reclus-e");
  assert.deepEqual(genreTags(["Pop-punk", "pop punk", "Heavy metal music", "Post hardcore"]), ["pop punk", "heavy metal", "post-hardcore"]);
  assert.equal(fit("X: ", ["aaaa", "bbbb"], 10), "X: aaaa");
  assert.equal(fit("X: ", ["a very long item"], 5), null);
});

test("sections: headliners, then letters, with The sorted by what follows", () => {
  assert.deepEqual(sheet.sections.map((s) => [s.id, s.entries.map((e) => e.label)]), [
    ["headliners", ["Big Band"]],
    ["m-p", ["Mötley Test", "Nobody Knows", "The Other"]]
  ]);
});

test("a known band's answer and detail", () => {
  const e = entry("big-band");
  assert.deepEqual(e.answer, [
    { text: "Headliner" },
    { text: "From Leeds, England, active since 1999" },
    { text: "Sounds like: Outside Act" },
    { text: "Also on the bill: The Other" },
    { tags: ["pop punk", "punk rock"] }
  ]);
  assert.deepEqual(e.detail.map((p) => p.text), [
    "Loud and fast.",
    "Lineup:\nA – vocals\nB",
    "Former members: C",
    "Top tracks on Deezer: Song",
    "On the bill since 12 November 2026\nWikipedia: https://en.wikipedia.org/wiki/Big_Band\nDeezer: https://www.deezer.com/artist/1"
  ]);
});

test("other bands: on the bill both ways, accents folded, unknown acts still listed", () => {
  const other = entry("the-other");
  assert.deepEqual(other.answer, [{ text: "Not on the official list yet" }, { text: "Also on the bill: Big Band" }]);
  assert.equal(other.detail[1].text, "Solo artist");
  assert.deepEqual(entry("motley-test").alt, ["Motley Test"]);
  // No Deezer data, so it's matched to Big Band by their two shared genres.
  assert.deepEqual(entry("motley-test").answer, [{ text: "Also on the bill: Big Band" }, { tags: ["punk rock", "pop punk"] }]);
  const nobody = entry("nobody-knows");
  assert.deepEqual(nobody.answer, [{ text: "Nothing found about this act yet" }]);
  assert.equal(nobody.detail[1].text, "Lineup: not found in any source yet");
});

test("sections by day once days are known", () => {
  const withDays = { ...lineup, days: ["Friday 11 June"], bands: lineup.bands.map((b, i) => (i < 2 ? { ...b, day: "Friday 11 June", stage: "Apex Stage" } : b)) };
  const s = makeSheet(withDays, research, notes);
  assert.deepEqual(s.sections.map((x) => [x.id, x.entries.length]), [["friday-11-june", 2], ["day-tba", 2]]);
  assert.equal(s.sections[0].entries[0].answer[0].text, "Headliner · Friday 11 June · Apex Stage");
});

test("MusicBrainz members: one line each, no task-only credits", () => {
  assert.deepEqual(
    mergeMembers([
      { name: "A", roles: "guitar" },
      { name: "A", roles: "background vocals" },
      { name: "B", roles: "drums (drum set)" },
      { name: "C", roles: "task" },
      { name: "D", roles: null }
    ]),
    [
      { name: "A", roles: "guitar, background vocals" },
      { name: "B", roles: "drums" },
      { name: "D", roles: null }
    ]
  );
});

test("diff matches entries by id", () => {
  const after = structuredClone(sheet);
  after.sections[1].entries.pop();
  after.sections[0].entries[0].answer[0] = { text: "Headliner · Sunday" };
  const d = diff(sheet, after);
  assert.deepEqual(d.removed, ["The Other (M–P)"]);
  assert.deepEqual(d.changed, ["Big Band: answer"]);
});

test("the website's validator accepts the sheet", async () => {
  assert.deepEqual(sheetProblems(await loadValidator(process.env.VALIDATOR), sheet), []);
});
