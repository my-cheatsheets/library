import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { copyMissing } from "./data.mjs";

/** A new folder holding { "path": text }. */
function folder(files) {
  const dir = mkdtempSync(join(tmpdir(), "data-"));
  for (const [path, text] of Object.entries(files)) {
    mkdirSync(dirname(join(dir, path)), { recursive: true });
    writeFileSync(join(dir, path), text);
  }
  return dir;
}

test("copies every file into a folder that's empty or doesn't exist yet", () => {
  const from = folder({ "a.json": "a", "2026/b.json": "b" });
  const to = join(folder({}), "new");
  assert.deepEqual(copyMissing(from, to), ["2026/b.json", "a.json"]);
  assert.equal(readFileSync(join(to, "2026", "b.json"), "utf8"), "b");
});

test("copies only the files the folder lacks, keeping its own", () => {
  const from = folder({ "a.json": "theirs", "2027/b.json": "new" });
  const to = folder({ "a.json": "mine", "2026/c.json": "mine" });
  assert.deepEqual(copyMissing(from, to), ["2027/b.json"]);
  assert.equal(readFileSync(join(to, "a.json"), "utf8"), "mine");
  assert.deepEqual(copyMissing(from, to), []);
});

test("copies nothing into the skill's own folder, or from one that doesn't exist", () => {
  const from = folder({ "a.json": "a" });
  assert.deepEqual(copyMissing(from, from), []);
  assert.deepEqual(copyMissing(join(from, "none"), folder({})), []);
});
