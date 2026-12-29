// Tests that each skill keeps the ID of the sheet it builds again, so importing the new sheet
// offers to replace the one before it (website spec 75). Each skill has its own copy of
// validator.mjs, so each copy is tested. Run with: node --test "scripts/*.test.mjs"
import { existsSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { after, describe, it } from "node:test";
import assert from "node:assert/strict";

const skills = fileURLToPath(new URL("../.claude/skills/", import.meta.url));
const names = readdirSync(skills).filter((name) => existsSync(join(skills, name, "scripts", "validator.mjs"))).sort();
const modules = await Promise.all(names.map((name) => import(pathToFileURL(join(skills, name, "scripts", "validator.mjs")).href)));

const folder = mkdtempSync(join(tmpdir(), "skill-ids-"));
after(() => rmSync(folder, { recursive: true, force: true }));
const file = (name, text) => {
  const path = join(folder, name);
  writeFileSync(path, text);
  return path;
};

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const sheet = { schemaVersion: 1, title: "Knots", sections: [] };
const id = "3b241101-e2bb-4255-8caf-4136c566a962";

describe("each skill's withKeptId", () => {
  it("is in every skill with a validator.mjs", () => assert.ok(names.length >= 4, names.join(", ")));

  names.forEach((name, i) => {
    const { withKeptId } = modules[i];

    it(`${name}: keeps the ID of the sheet it writes over, straight after the schema version`, () => {
      const kept = withKeptId(sheet, file(`${name}-old.json`, JSON.stringify({ schemaVersion: 1, id, title: "Old" })));
      assert.deepEqual(Object.keys(kept), ["schemaVersion", "id", "title", "sections"]);
      assert.deepEqual(kept, { ...sheet, id });
    });

    it(`${name}: gives a new sheet a new UUID, with no file given or none there yet, as it does a file with no ID`, () => {
      const files = [undefined, join(folder, `${name}-none.json`), file(`${name}-no-id.json`, JSON.stringify(sheet))];
      const ids = files.map((f) => withKeptId(sheet, f).id);
      for (const made of ids) assert.match(made, UUID);
      assert.equal(new Set(ids).size, 3);
    });

    it(`${name}: keeps the ID of a file that starts with a byte order mark, as a Windows editor may save it`, () => {
      assert.equal(withKeptId(sheet, file(`${name}-bom.json`, `\uFEFF${JSON.stringify({ schemaVersion: 1, id, title: "Old" })}`)).id, id);
    });

    it(`${name}: stops when the file is there but can't be read as a sheet, rather than give it a new ID`, () => {
      assert.throws(() => withKeptId(sheet, file(`${name}-broken.json`, "{ nope")), /isn't a sheet that can be read, so its ID can't be kept, and the sheet isn't written/);
      assert.throws(() => withKeptId(sheet, folder), /^Error: Couldn't read .*, to keep its sheet's ID, so the sheet isn't written/);
    });
  });
});
