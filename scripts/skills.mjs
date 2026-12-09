// Checks the Claude Code marketplace, .claude-plugin/marketplace.json, against the skills in .claude/skills/.
// Each skill is a plugin of its own, so people can install just the one they want.
//   node scripts/skills.mjs [--since <git ref>]
// With --since, such as origin/main, it also checks that each skill changed since then has a higher
// version, as installed copies are only updated when it goes up.
// Exits with 1 if there's a problem, or 2 if git can't compare with the ref.
import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

export const MARKETPLACE = ".claude-plugin/marketplace.json";
export const SKILLS = ".claude/skills";
const VERSION = /^(\d+)\.(\d+)\.(\d+)$/;

/** The skills in the library: each folder in .claude/skills/ with a SKILL.md. */
export function skillFolders(root) {
  const dir = join(root, SKILLS);
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true })
    .filter((d) => d.isDirectory() && existsSync(join(dir, d.name, "SKILL.md")))
    .map((d) => d.name)
    .sort();
}

/** The name in a SKILL.md's frontmatter, or null. */
export function skillName(text) {
  const front = /^---\r?\n([\s\S]*?)\r?\n---/.exec(text);
  return front ? (/^name:\s*(.+?)\s*$/m.exec(front[1])?.[1] ?? null) : null;
}

/** Checks that the marketplace has an entry for each skill, and only those. Returns the problems. */
export function checkMarketplace(root) {
  const file = join(root, MARKETPLACE);
  if (!existsSync(file)) return [`There's no ${MARKETPLACE}.`];
  let marketplace;
  try {
    marketplace = JSON.parse(readFileSync(file, "utf8"));
  } catch (error) {
    return [`${MARKETPLACE} isn't valid JSON: ${error.message}`];
  }
  const problems = [];
  const plugins = Array.isArray(marketplace.plugins) ? marketplace.plugins : [];
  if (!plugins.length) problems.push(`${MARKETPLACE} has no plugins.`);
  const skills = skillFolders(root);
  const seen = new Set();
  for (const p of plugins) {
    const name = p?.name;
    const where = `${MARKETPLACE}: "${name}"`;
    if (seen.has(name)) problems.push(`${where} is there more than once.`);
    seen.add(name);
    if (!skills.includes(name)) {
      problems.push(`${where} has no skill: there's no ${SKILLS}/${name}/SKILL.md. Remove the entry, or fix its name.`);
      continue;
    }
    if (p.source !== `./${SKILLS}/${name}`) problems.push(`${where}'s "source" must be "./${SKILLS}/${name}".`);
    if (p.strict !== false || JSON.stringify(p.skills) !== '["./"]') problems.push(`${where} must have "strict": false and "skills": ["./"], so the skill's folder is the plugin.`);
    if (!VERSION.test(p.version ?? "")) problems.push(`${where} needs a "version", such as "1.0.0".`);
    if (typeof p.description !== "string" || !p.description.trim()) problems.push(`${where} needs a "description".`);
  }
  for (const name of skills) {
    if (!seen.has(name)) problems.push(`${SKILLS}/${name} isn't in ${MARKETPLACE}. Add an entry for it, like the others, with "version": "1.0.0".`);
    const own = skillName(readFileSync(join(root, SKILLS, name, "SKILL.md"), "utf8"));
    if (own !== name) problems.push(`${SKILLS}/${name}/SKILL.md must have "name: ${name}" in its frontmatter, the same as its folder.`);
  }
  return problems;
}

/** Compares two versions: negative if a is lower, 0 if the same, positive if higher. */
export function compareVersions(a, b) {
  const [x, y] = [VERSION.exec(a), VERSION.exec(b)];
  for (let i = 1; i <= 3; i++) if (Number(x[i]) !== Number(y[i])) return Number(x[i]) - Number(y[i]);
  return 0;
}

/**
 * Checks that each skill with a file in changed has a higher version in after than in before.
 * before and after are the marketplace then and now; before is null if it didn't exist yet.
 * A skill new since then needs no particular version. Returns the problems.
 */
export function versionProblems(before, after, changed) {
  const versions = (m) => new Map((m?.plugins ?? []).filter((p) => VERSION.test(p?.version ?? "")).map((p) => [p.name, p.version]));
  const [then, now] = [versions(before), versions(after)];
  const touched = new Set(changed.filter((f) => f.startsWith(`${SKILLS}/`)).map((f) => f.split("/")[2]));
  const problems = [];
  for (const [name, version] of now) {
    if (!then.has(name)) continue;
    const order = compareVersions(version, then.get(name));
    if (order < 0) problems.push(`${name}'s version went down, from ${then.get(name)} to ${version}.`);
    else if (order === 0 && touched.has(name)) {
      problems.push(`${name} has changed, but its version is still ${version}. Raise it in ${MARKETPLACE}, as installed copies are only updated when it goes up.`);
    }
  }
  return problems;
}

/** The marketplace and the changed files, from where HEAD left ref to the working tree, with git. */
function sinceRef(root, ref) {
  const git = (...args) => execFileSync("git", args, { cwd: root, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  const base = git("merge-base", ref, "HEAD").trim();
  const changed = git("diff", "--name-only", base).split("\n").filter(Boolean);
  let before = null;
  try {
    before = JSON.parse(git("show", `${base}:${MARKETPLACE}`));
  } catch {
    // It didn't exist then.
  }
  return { before, changed };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = fileURLToPath(new URL("..", import.meta.url));
  const { values } = parseArgs({ options: { since: { type: "string" } } });
  const problems = checkMarketplace(root);
  if (values.since && !problems.length) {
    let since;
    try {
      since = sinceRef(root, values.since);
    } catch (error) {
      console.error(`Couldn't compare with ${values.since}: ${error.stderr?.trim() || error.message}`);
      process.exit(2);
    }
    problems.push(...versionProblems(since.before, JSON.parse(readFileSync(join(root, MARKETPLACE), "utf8")), since.changed));
  }
  if (problems.length) {
    console.error(`${problems.length} ${problems.length === 1 ? "problem" : "problems"}:`);
    for (const problem of problems) console.error(`- ${problem}`);
    process.exitCode = 1;
  } else {
    const count = skillFolders(root).length;
    console.log(`All ${count} ${count === 1 ? "skill is" : "skills are"} in the marketplace${values.since ? `, and each one changed since ${values.since} has a higher version` : ""}.`);
  }
}
