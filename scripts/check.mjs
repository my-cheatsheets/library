// Checks every sheet in the library, with the website's own validator.
//   node scripts/check.mjs [path to validate.mjs] [--since <git ref>]
// The validator defaults to validate.mjs in the library's folder. Get it with:
//   curl -o validate.mjs https://my-cheatsheets.com/validate.mjs
// With --since, such as origin/main, it also checks that no sheet's ID has
// changed since then, as a sheet's ID never changes (spec 75).
// Exits with 1 if any sheet has a problem.
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";
import { parseArgs } from "node:util";
import { idsAt } from "./history.mjs";
import { changedIdProblems, checkLibrary, loadValidator } from "./library.mjs";

const root = fileURLToPath(new URL("..", import.meta.url));
const { values, positionals } = parseArgs({ allowPositionals: true, options: { since: { type: "string" } } });
const validatorPath = resolve(positionals[0] ?? `${root}validate.mjs`);

let validator;
try {
  validator = await loadValidator(validatorPath);
} catch (error) {
  console.error(error.message);
  process.exit(2);
}

const { problems, sheets } = checkLibrary(root, validator);
if (values.since) {
  let before;
  try {
    before = idsAt(root, values.since);
  } catch (error) {
    console.error(`Couldn't compare with ${values.since}: ${String(error.stderr ?? "").trim() || error.message}`);
    process.exit(2);
  }
  problems.push(...changedIdProblems(sheets, before, values.since));
}
if (problems.length) {
  console.error(`${problems.length} ${problems.length === 1 ? "problem" : "problems"}:`);
  for (const problem of problems) console.error(`- ${problem}`);
  process.exitCode = 1;
} else {
  console.log(`All ${sheets.length} ${sheets.length === 1 ? "sheet passes" : "sheets pass"}${values.since ? `, and no sheet's ID has changed since ${values.since}` : ""}.`);
}
