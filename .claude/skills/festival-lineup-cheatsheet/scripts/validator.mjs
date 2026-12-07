// The My CheatSheets sheet validator, fetched from the website, so a build
// always follows the format's current rules and limits.
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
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

/** The validator's problems with a sheet, one line each, or none if it's valid. */
export function sheetProblems(validator, sheet) {
  const { lines, code } = validator.report(JSON.stringify(sheet));
  return code === 0 ? [] : lines.slice(1);
}
