// Copies the data this skill comes with, in its data/ folder, into another data folder, leaving out any
// file the folder already has. A skill installed as a plugin keeps its data in the plugin's own data
// folder, as each update replaces the skill's folder. See SKILL.md.
//   node data.mjs <folder>
// Exit codes: 0 done, even when there was nothing to copy; 1 error.
import { copyFileSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const OWN_DATA = fileURLToPath(new URL("../data", import.meta.url));

/** Copies each file in from that to lacks, and returns their paths, relative to the folders. */
export function copyMissing(from, to) {
  if (!existsSync(from) || resolve(from) === resolve(to)) return [];
  const copied = [];
  for (const f of readdirSync(from, { recursive: true, withFileTypes: true })) {
    if (!f.isFile()) continue;
    const path = relative(from, join(f.parentPath, f.name));
    const target = join(to, path);
    if (existsSync(target)) continue;
    mkdirSync(dirname(target), { recursive: true });
    copyFileSync(join(from, path), target);
    copied.push(path.replaceAll("\\", "/"));
  }
  return copied.sort();
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const to = process.argv[2];
  if (!to) {
    console.error("Usage: node data.mjs <folder>");
    process.exit(1);
  }
  try {
    const copied = copyMissing(OWN_DATA, to);
    console.log(copied.length ? `Copied into ${resolve(to)}:\n  ${copied.join("\n  ")}` : `${resolve(to)} has all the data this skill comes with.`);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
