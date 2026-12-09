// Tests for the marketplace check. Run with: node --test "scripts/*.test.mjs"
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, describe, it } from "node:test";
import assert from "node:assert/strict";
import { checkMarketplace, compareVersions, skillName, versionProblems } from "./skills.mjs";

const roots = [];
after(() => roots.forEach((root) => rmSync(root, { recursive: true, force: true })));

const skillFile = (name) => `---\nname: ${name}\ndescription: Makes a sheet.\n---\n\n# A skill\n`;
const entry = (name, extra = {}) => ({
  name,
  description: "Makes a sheet.",
  version: "1.0.0",
  source: `./.claude/skills/${name}`,
  strict: false,
  skills: ["./"],
  ...extra
});
const marketplace = (...plugins) => JSON.stringify({ name: "test", owner: { name: "Test" }, plugins });

/** Makes a library folder from { "path": text }. */
function library(files) {
  const root = mkdtempSync(join(tmpdir(), "skills-"));
  roots.push(root);
  for (const [path, text] of Object.entries(files)) {
    mkdirSync(join(root, path, ".."), { recursive: true });
    writeFileSync(join(root, path), text);
  }
  return root;
}

const twoSkills = {
  ".claude/skills/knots/SKILL.md": skillFile("knots"),
  ".claude/skills/bends/SKILL.md": skillFile("bends"),
  ".claude/skills/README.md": "# Skills"
};

describe("checkMarketplace", () => {
  it("passes a marketplace with an entry for each skill", () => {
    const root = library({ ...twoSkills, ".claude-plugin/marketplace.json": marketplace(entry("bends"), entry("knots")) });
    assert.deepEqual(checkMarketplace(root), []);
  });

  it("finds a skill with no entry, and an entry with no skill", () => {
    const root = library({ ...twoSkills, ".claude-plugin/marketplace.json": marketplace(entry("knots"), entry("hitches")) });
    const problems = checkMarketplace(root);
    assert.equal(problems.length, 2);
    assert.match(problems[0], /"hitches" has no skill/);
    assert.match(problems[1], /\.claude\/skills\/bends isn't in/);
  });

  it("finds an entry that isn't the skill's own folder, or has no version or description", () => {
    const root = library({
      ...twoSkills,
      ".claude-plugin/marketplace.json": marketplace(entry("bends", { source: "./" }), entry("knots", { strict: true, version: "1.0", description: "" }))
    });
    const problems = checkMarketplace(root);
    assert.equal(problems.length, 4);
    assert.match(problems[0], /"bends"'s "source" must be "\.\/\.claude\/skills\/bends"/);
    assert.match(problems[1], /"knots" must have "strict": false/);
    assert.match(problems[2], /"knots" needs a "version"/);
    assert.match(problems[3], /"knots" needs a "description"/);
  });

  it("finds an entry twice, and a SKILL.md named differently from its folder", () => {
    const root = library({
      ".claude/skills/knots/SKILL.md": skillFile("knotting"),
      ".claude-plugin/marketplace.json": marketplace(entry("knots"), entry("knots"))
    });
    const problems = checkMarketplace(root);
    assert.equal(problems.length, 2);
    assert.match(problems[0], /"knots" is there more than once/);
    assert.match(problems[1], /must have "name: knots"/);
  });

  it("finds a marketplace that's missing or isn't JSON", () => {
    assert.match(checkMarketplace(library(twoSkills))[0], /There's no \.claude-plugin\/marketplace\.json/);
    assert.match(checkMarketplace(library({ ...twoSkills, ".claude-plugin/marketplace.json": "{" }))[0], /isn't valid JSON/);
  });
});

describe("skillName", () => {
  it("reads the name from the frontmatter, and only there", () => {
    assert.equal(skillName(skillFile("knots")), "knots");
    assert.equal(skillName("---\r\nname: knots \r\n---\r\n"), "knots");
    assert.equal(skillName("# Knots\n\nname: knots\n"), null);
  });
});

describe("compareVersions", () => {
  it("compares each part as a number", () => {
    assert.ok(compareVersions("1.10.0", "1.9.0") > 0);
    assert.ok(compareVersions("1.0.0", "2.0.0") < 0);
    assert.equal(compareVersions("1.2.3", "1.2.3"), 0);
  });
});

describe("versionProblems", () => {
  const before = JSON.parse(marketplace(entry("knots"), entry("bends")));
  const now = (knots, bends) => JSON.parse(marketplace(entry("knots", { version: knots }), entry("bends", { version: bends })));

  it("passes a changed skill whose version went up", () => {
    assert.deepEqual(versionProblems(before, now("1.1.0", "1.0.0"), [".claude/skills/knots/SKILL.md"]), []);
  });

  it("finds a changed skill whose version didn't go up, but not one that's unchanged", () => {
    const problems = versionProblems(before, now("1.0.0", "1.0.0"), [".claude/skills/knots/scripts/build.mjs", "sheets/x/sheet.json"]);
    assert.deepEqual(problems.length, 1);
    assert.match(problems[0], /knots has changed, but its version is still 1\.0\.0/);
  });

  it("finds a version that went down", () => {
    assert.match(versionProblems(before, now("1.0.0", "0.9.0"), [])[0], /bends's version went down, from 1\.0\.0 to 0\.9\.0/);
  });

  it("passes a new skill, and a marketplace that's new", () => {
    const added = JSON.parse(marketplace(entry("knots"), entry("bends"), entry("hitches")));
    assert.deepEqual(versionProblems(before, added, [".claude/skills/hitches/SKILL.md"]), []);
    assert.deepEqual(versionProblems(null, added, [".claude/skills/knots/SKILL.md"]), []);
  });

  it("ignores changes outside a skill's folder", () => {
    assert.deepEqual(versionProblems(before, now("1.0.0", "1.0.0"), [".claude/skills/README.md", ".claude-plugin/marketplace.json"]), []);
  });
});
