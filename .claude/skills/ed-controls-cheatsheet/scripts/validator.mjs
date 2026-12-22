// The My CheatSheets sheet validator, fetched from the website, so a build
// always follows the format's current rules and limits, and the sheet's ID,
// kept from one build to the next.
import { randomUUID } from "node:crypto";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

export const VALIDATOR_URL = "https://my-cheatsheets.com/validate.mjs";

/** Fetches the validator to a file, and returns the file's path. */
export async function fetchValidator(dir) {
  const res = await fetch(VALIDATOR_URL);
  if (!res.ok) throw new Error(`Couldn't fetch the validator from ${VALIDATOR_URL}: HTTP ${res.status}`);
  const file = join(dir, "validate.mjs");
  writeFileSync(file, await res.text());
  return file;
}

/** Loads the validator: from `file` if given, such as a copy already fetched, or else from the website. */
export async function loadValidator(file) {
  if (file) return import(pathToFileURL(resolve(file)).href);
  const dir = mkdtempSync(join(tmpdir(), "my-cheatsheets-"));
  try {
    return await import(pathToFileURL(await fetchValidator(dir)).href);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

/**
 * The sheet with an ID straight after its schemaVersion: the ID of the sheet in `file`, which
 * this build writes over, so importing the new sheet offers to replace that one (website spec
 * 75). A new sheet, with no file given or none there yet, or one whose file has no ID, gets a
 * new one. A file that's there but can't be read as a sheet stops the build, as a new ID would
 * make the new sheet a second copy.
 */
export function withKeptId(sheet, file) {
  let text;
  if (file !== undefined) {
    try {
      text = readFileSync(file, "utf8");
    } catch (error) {
      if (error.code !== "ENOENT") throw new Error(`Couldn't read ${file}, to keep its sheet's ID, so the sheet isn't written: ${error.message}`);
    }
  }
  let id;
  if (text !== undefined) {
    try {
      // A Windows editor may start the file with a byte order mark, which JSON doesn't allow.
      id = JSON.parse(text.replace(/^\uFEFF/, "")).id;
    } catch {
      throw new Error(`${file} isn't a sheet that can be read, so its ID can't be kept, and the sheet isn't written. Fix the file, or delete it to make a new sheet with a new ID.`);
    }
  }
  const { schemaVersion, ...rest } = sheet;
  return { schemaVersion, id: typeof id === "string" ? id : randomUUID(), ...rest };
}

/** The validator's problems with a sheet, one line each, or none if it's valid. */
export function sheetProblems(validator, sheet) {
  const { lines, code } = validator.report(JSON.stringify(sheet));
  return code === 0 ? [] : lines.slice(1);
}
