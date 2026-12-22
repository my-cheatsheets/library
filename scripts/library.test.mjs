// Tests for the library's check. Run with: node --test "scripts/*.test.mjs"
// They use a small stand-in for validate.mjs, so they test the check itself,
// not the sheet format. CI also runs the check on the real sheets, with the
// real validator.
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, describe, it } from "node:test";
import assert from "node:assert/strict";
import { changedIdProblems, checkAbout, checkGroups, checkLibrary, LICENCES, previewFile, previewProblems } from "./library.mjs";

/** Accepts any JSON object with a title. Refuses others, with a described error. */
const validator = {
  ID_MAX_LENGTH: 40,
  ID_PATTERN: /^[a-z0-9][a-z0-9-]{0,39}$/,
  validate(raw) {
    try {
      const sheet = JSON.parse(raw);
      if (typeof sheet?.title === "string") return { valid: true, sheet };
      return { valid: false, errors: [{ code: "MISSING_FIELD", path: "/title" }] };
    } catch {
      return { valid: false, errors: [{ code: "PARSE_ERROR", path: "" }] };
    }
  },
  describeError(error) {
    return error.code === "PARSE_ERROR" ? { where: "", message: "this isn't valid JSON." } : { where: "The sheet", message: "the title is missing." };
  }
};

const roots = [];
after(() => roots.forEach((root) => rmSync(root, { recursive: true, force: true })));

/**
 * Makes a library folder from { "sheets/id/file": text }, with a groups.json
 * holding Hobbies and Geography unless files has its own. A null text leaves the file out.
 */
function library(files) {
  const root = mkdtempSync(join(tmpdir(), "library-"));
  roots.push(root);
  mkdirSync(join(root, "sheets"));
  for (const [path, text] of Object.entries({ "groups.json": goodGroups, ...files })) {
    if (text === null) continue;
    mkdirSync(join(root, path, ".."), { recursive: true });
    writeFileSync(join(root, path), text);
  }
  return root;
}

const knots = { title: "Knots", sections: ["a", "b", "c"].map((id) => ({ title: id, entries: [1, 2, 3, 4].map((n) => ({ id: `${id}${n}`, answer: [] })) })) };
const preview = ["a1", "b1", "c1"];
/** Each folder's sheet has an ID of its own, as every sheet needs (spec 75), made here from the folder's name. */
const idOf = (name) => `00000000-0000-4000-8000-${createHash("sha256").update(name).digest("hex").slice(0, 12)}`;
const sheetFor = (name) => JSON.stringify({ ...knots, id: idOf(name) });
const goodSheet = sheetFor("knots");
const goodGroups = JSON.stringify(["Hobbies", "Geography"]);
const goodAbout = JSON.stringify({ group: "Hobbies", licence: "CC-BY-4.0", credits: [], preview });
const aboutIn = (group) => JSON.stringify({ group, licence: "CC-BY-4.0", credits: [], preview });
const good = (id) => ({ [`sheets/${id}/sheet.json`]: sheetFor(id), [`sheets/${id}/about.json`]: goodAbout });

describe("checkLibrary", () => {
  it("passes good sheets, sorted by ID, with their bytes, sheet and about", () => {
    const { problems, sheets } = checkLibrary(library({ ...good("knots"), ...good("bends") }), validator);
    assert.deepEqual(problems, []);
    assert.deepEqual(sheets.map((s) => s.id), ["bends", "knots"]);
    assert.equal(sheets[0].raw.toString("utf8"), sheetFor("bends"));
    assert.deepEqual(sheets[0].sheet, { ...knots, id: idOf("bends") });
    assert.deepEqual(sheets[0].about, { group: "Hobbies", licence: "CC-BY-4.0", credits: [], preview });
  });

  it("refuses a sheet with no group, an empty one, or one not in groups.json", () => {
    const names = "Use one of the names in groups.json: Hobbies, Geography.";
    const check = (about) => checkLibrary(library({ ...good("knots"), "sheets/knots/about.json": about }), validator);
    const missing = check(JSON.stringify({ licence: "CC-BY-4.0", credits: [], preview }));
    assert.deepEqual(missing.problems, [`sheets/knots/about.json: the group is missing. ${names}`]);
    assert.equal(missing.sheets.length, 0);
    for (const group of ["", "  ", 3]) {
      assert.deepEqual(check(aboutIn(group)).problems, [`sheets/knots/about.json: the group must be a name with something in it. ${names}`]);
    }
    assert.deepEqual(check(aboutIn("hobbies")).problems, [
      `sheets/knots/about.json: the group "hobbies" isn't in groups.json. ${names} A sheet that needs a new group adds it there.`
    ]);
  });

  it("accepts each group in groups.json", () => {
    const { problems } = checkLibrary(library({ ...good("knots"), ...good("flags"), "sheets/flags/about.json": aboutIn("Geography") }), validator);
    assert.deepEqual(problems, []);
  });

  it("refuses a library with no groups.json, or a bad one, and still checks each sheet has a group", () => {
    const missing = checkLibrary(library({ ...good("knots"), "groups.json": null }), validator);
    assert.deepEqual(missing.problems, ["groups.json is missing. It lists the library's groups."]);
    const bad = checkLibrary(library({ ...good("knots"), "groups.json": "{}", "sheets/knots/about.json": aboutIn("") }), validator);
    assert.deepEqual(bad.problems, [
      'groups.json: must be a list of group names, such as ["Computing", "Geography"].',
      "sheets/knots/about.json: the group must be a name with something in it."
    ]);
  });

  it("ignores hidden files, such as .DS_Store", () => {
    const { problems } = checkLibrary(library({ ...good("knots"), "sheets/.DS_Store": "", "sheets/knots/.DS_Store": "" }), validator);
    assert.deepEqual(problems, []);
  });

  it("refuses a folder name that isn't an ID", () => {
    const { problems, sheets } = checkLibrary(library(good("Capital Cities")), validator);
    assert.match(problems[0], /^sheets\/Capital Cities: the folder's name isn't a valid ID/);
    assert.equal(sheets.length, 0);
  });

  it("refuses a file in sheets/ that isn't a folder", () => {
    const { problems } = checkLibrary(library({ ...good("knots"), "sheets/stray.json": "{}" }), validator);
    assert.deepEqual(problems, ["sheets/stray.json: isn't a folder. Each sheet has a folder, named by its ID."]);
  });

  it("refuses missing files and extra files", () => {
    const { problems } = checkLibrary(library({ "sheets/knots/sheet.json": goodSheet, "sheets/knots/notes.txt": "" }), validator);
    assert.deepEqual(problems, [
      "sheets/knots/notes.txt: isn't allowed. A sheet's folder holds only sheet.json and about.json.",
      "sheets/knots: about.json is missing."
    ]);
  });

  it("refuses a sheet the validator refuses, as the import page words it", () => {
    const { problems } = checkLibrary(library({ ...good("knots"), "sheets/knots/sheet.json": "{}" }), validator);
    assert.deepEqual(problems, ["sheets/knots/sheet.json: The sheet: the title is missing."]);
    const broken = checkLibrary(library({ ...good("knots"), "sheets/knots/sheet.json": "{ nope" }), validator);
    assert.deepEqual(broken.problems, ["sheets/knots/sheet.json: this isn't valid JSON."]);
  });

  it("refuses a sheet with no ID, saying how to make one (spec 75)", () => {
    const { problems, sheets } = checkLibrary(library({ ...good("knots"), "sheets/knots/sheet.json": JSON.stringify(knots) }), validator);
    assert.deepEqual(problems, ['sheets/knots/sheet.json: the ID is missing. Add an "id" straight after the "schemaVersion", with a UUID made with: node -p "crypto.randomUUID()"']);
    assert.equal(sheets.length, 0);
  });

  it("refuses a sheet with the same ID as one before it, naming that one, which passes (spec 75)", () => {
    const { problems, sheets } = checkLibrary(library({ ...good("bends"), ...good("flags"), ...good("knots"), "sheets/knots/sheet.json": sheetFor("bends") }), validator);
    assert.deepEqual(problems, ['sheets/knots/sheet.json: the ID is the same as in sheets/bends/sheet.json. Each sheet needs an ID of its own, so give whichever of the two isn\'t in the library yet a new one, made with: node -p "crypto.randomUUID()"']);
    assert.deepEqual(sheets.map((s) => s.id), ["bends", "flags"]);
  });

  it("names the about.json with a problem", () => {
    const { problems } = checkLibrary(library({ ...good("knots"), "sheets/knots/about.json": "{}" }), validator);
    assert.equal(problems.length, 2);
    assert.ok(problems.every((p) => p.startsWith("sheets/knots/about.json: ")));
  });

  it("refuses a library with no sheets folder, or no sheets", () => {
    const root = mkdtempSync(join(tmpdir(), "library-"));
    roots.push(root);
    writeFileSync(join(root, "groups.json"), goodGroups);
    assert.deepEqual(checkLibrary(root, validator).problems, ["There's no sheets folder."]);
    assert.deepEqual(checkLibrary(library({}), validator).problems, ["There are no sheets."]);
  });
});

describe("previewProblems", () => {
  /** A sheet with a section for each number, of that many entries: s1-1, s1-2, s2-1 and so on. */
  const sheetOf = (...sizes) => ({
    sections: sizes.map((size, s) => ({ title: `S${s + 1}`, entries: Array.from({ length: size }, (_, e) => ({ id: `s${s + 1}-${e + 1}`, answer: [] })) }))
  });
  /** The first `count` entries of a section. */
  const first = (section, count) => Array.from({ length: count }, (_, e) => `s${section}-${e + 1}`);

  it("accepts up to 20 entries, and no more", () => {
    const sheet = sheetOf(40, 40, 40);
    assert.deepEqual(previewProblems([...first(1, 10), ...first(2, 5), ...first(3, 5)], sheet), []);
    assert.match(previewProblems([...first(1, 10), ...first(2, 5), ...first(3, 6)], sheet)[0], /^the preview has 21 of the sheet's 120 entries, but may have at most 20/);
  });

  it("accepts up to a quarter of the sheet, rounded down, and no more", () => {
    const sheet = sheetOf(8, 8, 7);
    assert.deepEqual(previewProblems([...first(1, 2), ...first(2, 2), ...first(3, 1)], sheet), []);
    assert.match(previewProblems([...first(1, 2), ...first(2, 2), ...first(3, 2)], sheet)[0], /^the preview has 6 of the sheet's 23 entries, but may have at most 5/);
  });

  it("needs at least 3, which even a small sheet may have", () => {
    const sheet = sheetOf(2, 2, 2);
    assert.deepEqual(previewProblems(["s1-1", "s2-1", "s3-1"], sheet), []);
    assert.deepEqual(previewProblems(["s1-1", "s2-1"], sheetOf(5, 5)), ["the preview has 2 of the sheet's entries, but must have at least 3."]);
    assert.match(previewProblems([], sheet)[0], /^the preview has 0 /);
  });

  it("refuses an ID the sheet doesn't have, or one listed twice", () => {
    const sheet = sheetOf(8, 8, 8);
    assert.deepEqual(previewProblems(["s1-1", "nope", "s2-1", "s2-1", "s3-1"], sheet), [
      'the preview lists "nope", but the sheet has no entry with that ID.',
      'the preview lists "s2-1" twice.'
    ]);
  });

  it("refuses anything but a list of IDs", () => {
    for (const bad of ["s1-1", null, {}, [1, 2, 3]]) assert.match(previewProblems(bad, sheetOf(8, 8, 8))[0], /^the preview must be a list of entry IDs/);
  });

  it("needs three sections, or every section if there are fewer", () => {
    assert.deepEqual(previewProblems([...first(1, 2), "s2-1"], sheetOf(8, 8, 8)), ["the preview's entries come from too few sections: 2, but at least 3 are needed."]);
    assert.deepEqual(previewProblems([...first(1, 2), "s2-1"], sheetOf(8, 8)), []);
    assert.deepEqual(previewProblems(first(1, 3), sheetOf(16)), []);
  });

  it("refuses every entry of a section, unless it has only one", () => {
    assert.deepEqual(previewProblems(["s1-1", "s1-2", "s2-1", "s3-1"], sheetOf(2, 8, 8)), ['the preview has every entry in the section "S1". Leave at least one out.']);
    assert.deepEqual(previewProblems(["s1-1", "s2-1", "s3-1"], sheetOf(1, 8, 8)), []);
  });

  it("refuses one too big for the app to download", () => {
    const ids = ["s1-1", "s2-1", "s3-1"];
    const sheet = { ...sheetOf(8, 8, 8), description: "" };
    sheet.description = "x".repeat(1_000_000 - Buffer.byteLength(previewFile(sheet, { preview: ids })));
    assert.deepEqual(previewProblems(ids, sheet), []);
    sheet.description += "x";
    assert.deepEqual(previewProblems(ids, sheet), ["the preview is 1000001 bytes, but the app downloads at most 1000000. Leave out an entry with a big image."]);
  });

  it("is named with its file by checkLibrary", () => {
    const sheet = JSON.stringify({ id: idOf("knots"), title: "Knots", ...sheetOf(8, 8, 8) });
    const check = (preview) => checkLibrary(library({ "sheets/knots/sheet.json": sheet, "sheets/knots/about.json": JSON.stringify({ group: "Hobbies", licence: "CC-BY-4.0", credits: [], preview }) }), validator);
    assert.deepEqual(check(["s1-1", "s2-1", "s3-1"]).problems, []);
    const bad = check(["s1-1", "s2-1", "s9-1"]);
    assert.deepEqual(bad.problems, ['sheets/knots/about.json: the preview lists "s9-1", but the sheet has no entry with that ID.']);
    assert.equal(bad.sheets.length, 0);
    const missing = check(undefined);
    assert.match(missing.problems[0], /^sheets\/knots\/about.json: the preview is missing\./);
    assert.equal(missing.sheets.length, 0);
  });
});

describe("changedIdProblems", () => {
  const checked = (id, uuid) => ({ id, sheet: { ...knots, id: uuid } });
  const before = new Map([["knots", idOf("knots")]]);

  it("refuses a sheet whose ID has changed since then, giving both (spec 75)", () => {
    assert.deepEqual(changedIdProblems([checked("knots", idOf("bends"))], before, "origin/main"), [
      `sheets/knots/sheet.json: the ID was ${idOf("knots")} at origin/main, and is now ${idOf("bends")}. A sheet's ID never changes, as the website and the app know the sheet by it, so put ${idOf("knots")} back.`
    ]);
  });

  it("passes a sheet whose ID is the same, and one with no ID then, such as a new one", () => {
    assert.deepEqual(changedIdProblems([checked("bends", idOf("bends")), checked("knots", idOf("knots"))], before, "origin/main"), []);
  });
});

describe("checkGroups", () => {
  it("accepts a list of names", () => {
    assert.deepEqual(checkGroups('["Computing", "Geography"]'), { problems: [], groups: ["Computing", "Geography"] });
  });

  it("refuses text that isn't a list, or an empty list", () => {
    assert.deepEqual(checkGroups("{ nope").problems, ["isn't valid JSON."]);
    assert.deepEqual(checkGroups('{"groups": []}').problems, ['must be a list of group names, such as ["Computing", "Geography"].']);
    assert.deepEqual(checkGroups("[]").problems, ["there are no groups."]);
  });

  it("refuses an empty name, untidy spaces, and a name listed twice", () => {
    assert.deepEqual(checkGroups('["Computing", "", 3, " Music", "Computing"]').problems, [
      "group 2 must be a name with something in it.",
      "group 3 must be a name with something in it.",
      'group 4: " Music" has spaces at its start or end.',
      'group 5: "Computing" is listed twice.'
    ]);
  });
});

describe("checkAbout", () => {
  const about = (value) => checkAbout(JSON.stringify(value));

  it("accepts each allowed licence, with or without credits and links", () => {
    for (const licence of LICENCES) assert.deepEqual(about({ licence, credits: [] }).problems, []);
    const credits = [{ text: "Flag of Oman: Government of Oman" }, { text: "Photo", url: "https://example.com/licence" }];
    assert.deepEqual(about({ licence: "CC-BY-4.0", credits }), { problems: [], about: { licence: "CC-BY-4.0", credits } });
  });

  it("refuses text that isn't a JSON object", () => {
    assert.deepEqual(checkAbout("{ nope").problems, ["isn't valid JSON."]);
    assert.deepEqual(checkAbout("[]").problems, ["must be a JSON object."]);
  });

  it("refuses a missing or unknown licence, including more restrictive ones", () => {
    assert.match(about({ credits: [] }).problems[0], /^the licence is missing/);
    for (const licence of ["CC-BY-NC-4.0", "CC-BY-ND-4.0", "MIT", "cc-by-4.0"]) {
      assert.match(about({ licence, credits: [] }).problems[0], /^the licence must be one of/);
    }
  });

  it("refuses missing credits, and credits that aren't a list", () => {
    assert.match(about({ licence: "CC0-1.0" }).problems[0], /^the credits are missing/);
    assert.deepEqual(about({ licence: "CC0-1.0", credits: "Me" }).problems, ["the credits must be a list."]);
  });

  it("refuses a credit with no text, untidy text, a bad link or other fields", () => {
    const problems = about({
      licence: "CC-BY-4.0",
      credits: ["Me", { text: "" }, { text: " Me" }, { text: "Me", url: "http://example.com" }, { text: "Me", url: "nope" }, { text: "Me", by: "x" }]
    }).problems;
    assert.deepEqual(problems, [
      'credit 1 must be an object with "text", and an optional "url".',
      "credit 2: the text is missing or empty.",
      "credit 3: the text has spaces at its start or end.",
      "credit 4: the url must be a web address starting https://.",
      "credit 5: the url must be a web address starting https://.",
      'credit 6: "by" isn\'t allowed. Only "text" and "url" are.'
    ]);
  });

  it("refuses other fields, so a typing mistake is caught", () => {
    assert.deepEqual(about({ licence: "CC-BY-4.0", credits: [], licnece: "x" }).problems, ['"licnece" isn\'t allowed. Only "group", "licence", "credits" and "preview" are.']);
  });

  it("accepts a group, and doesn't require one, as past versions have none", () => {
    assert.deepEqual(about({ group: "Hobbies", licence: "CC0-1.0", credits: [] }), { problems: [], about: { group: "Hobbies", licence: "CC0-1.0", credits: [] } });
    assert.deepEqual(about({ licence: "CC0-1.0", credits: [] }).problems, []);
  });
});
