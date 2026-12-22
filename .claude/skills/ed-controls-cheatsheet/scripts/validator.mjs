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
 * 75). A new sheet, or one whose file has no ID, gets a new one.
 */
export function withKeptId(sheet, file) {
  let id;
  try {
    id = JSON.parse(readFileSync(file, "utf8")).id;
  } catch {
    // There's no sheet there yet, or it can't be read.
  }
  const { schemaVersion, ...rest } = sheet;
  return { schemaVersion, id: typeof id === "string" ? id : randomUUID(), ...rest };
}

/** The validator's problems with a sheet, one line each, or none if it's valid. */
export function sheetProblems(validator, sheet) {
  const { lines, code } = validator.report(JSON.stringify(sheet));
  return code === 0 ? [] : lines.slice(1);
}
