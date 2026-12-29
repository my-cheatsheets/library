// Reads and checks the library's sheets (spec 18). Plain Node, with no
// packages, so it runs the same here and in the library's own repository.
//
// The validator is the website's own, validate.mjs, passed in as a module, so
// the sheets are checked by exactly the rules the website uses.
import { createHash } from "node:crypto";
import { mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

/** The licences a library sheet may use, by their SPDX names. */
export const LICENCES = ["CC-BY-4.0", "CC0-1.0", "CC-BY-SA-4.0"];

const ABOUT_FIELDS = ["group", "licence", "credits", "preview"];

/** The most entries a preview may show, and the fewest (website spec 60). It may show at most a quarter of the sheet, too. */
const PREVIEW_MAX = 20;
const PREVIEW_MIN = 3;
/** How many sections a preview's entries must come from, or every section if the sheet has fewer. */
const PREVIEW_SECTIONS = 3;
/** The most the app downloads, which the website's build holds a preview to. */
const PREVIEW_BYTES = 1_000_000;

const SHEET_FILE = "sheet.json";
const ABOUT_FILE = "about.json";
const GROUPS_FILE = "groups.json";

/** Loads validate.mjs from a path, or says how to get it. */
export async function loadValidator(path) {
  try {
    statSync(path);
  } catch {
    throw new Error(`No validator at ${path}. Download it with:\n  curl -o validate.mjs https://my-cheatsheets.com/validate.mjs`);
  }
  return import(pathToFileURL(path).href);
}

/**
 * Checks every sheet folder in `<root>/sheets`. Returns the problems, each
 * starting with the file it's about, and the sheets that passed, sorted by ID.
 */
export function checkLibrary(root, validator) {
  const problems = [];
  const sheets = [];
  let groups = null;
  try {
    const found = checkGroups(readFileSync(join(root, GROUPS_FILE), "utf8"));
    for (const problem of found.problems) problems.push(`${GROUPS_FILE}: ${problem}`);
    groups = found.groups ?? null;
  } catch {
    problems.push(`${GROUPS_FILE} is missing. It lists the library's groups.`);
  }
  const folder = join(root, "sheets");
  // Each sheet's ID, by the folder of the first sheet to have it, as each needs one of its own (spec 75).
  const owners = new Map();
  let names;
  try {
    names = readdirSync(folder).filter((name) => !name.startsWith("."));
  } catch {
    return { problems: ["There's no sheets folder."], sheets };
  }
  for (const id of names.sort()) {
    const place = `sheets/${id}`;
    if (!statSync(join(folder, id)).isDirectory()) {
      problems.push(`${place}: isn't a folder. Each sheet has a folder, named by its ID.`);
      continue;
    }
    const before = problems.length;
    if (!validator.ID_PATTERN.test(id)) {
      problems.push(`${place}: the folder's name isn't a valid ID. Use lowercase letters, numbers and hyphens, starting with a letter or number, ${validator.ID_MAX_LENGTH} characters at most.`);
    }
    const files = readdirSync(join(folder, id)).filter((name) => !name.startsWith("."));
    for (const file of files) {
      if (file !== SHEET_FILE && file !== ABOUT_FILE) problems.push(`${place}/${file}: isn't allowed. A sheet's folder holds only ${SHEET_FILE} and ${ABOUT_FILE}.`);
    }
    for (const file of [SHEET_FILE, ABOUT_FILE]) {
      if (!files.includes(file)) problems.push(`${place}: ${file} is missing.`);
    }

    let raw;
    let sheet;
    if (files.includes(SHEET_FILE)) {
      raw = readFileSync(join(folder, id, SHEET_FILE));
      const text = raw.toString("utf8");
      const result = validator.validate(text);
      if (result.valid) {
        sheet = result.sheet;
        // The validator checks an ID's form. The library needs one in every sheet, and each its own.
        if (sheet.id === undefined) {
          problems.push(`${place}/${SHEET_FILE}: the ID is missing. Add an "id" straight after the "schemaVersion", with a UUID made with: node -p "crypto.randomUUID()"`);
        } else if (owners.has(sheet.id)) {
          problems.push(`${place}/${SHEET_FILE}: the ID is the same as in sheets/${owners.get(sheet.id)}/${SHEET_FILE}. Each sheet needs an ID of its own, so give whichever of the two isn't in the library yet a new one, made with: node -p "crypto.randomUUID()"`);
        } else {
          owners.set(sheet.id, id);
        }
      } else {
        let parsed = null;
        try {
          parsed = JSON.parse(text);
        } catch {
          // The validator's error says it doesn't parse.
        }
        for (const error of result.errors) {
          const described = validator.describeError(error, parsed);
          problems.push(`${place}/${SHEET_FILE}: ${described.where ? `${described.where}: ` : ""}${described.message}`);
        }
      }
    }

    let about;
    if (files.includes(ABOUT_FILE)) {
      const found = checkAbout(readFileSync(join(folder, id, ABOUT_FILE), "utf8"));
      for (const problem of found.problems) problems.push(`${place}/${ABOUT_FILE}: ${problem}`);
      about = found.about;
      if (about) {
        const problem = groupProblem(about.group, groups);
        if (problem) problems.push(`${place}/${ABOUT_FILE}: ${problem}`);
        if (sheet) for (const problem of previewProblems(about.preview, sheet)) problems.push(`${place}/${ABOUT_FILE}: ${problem}`);
      }
    }

    if (problems.length === before) sheets.push({ id, raw, sheet, about });
  }
  if (names.length === 0) problems.push("There are no sheets.");
  return { problems, sheets };
}

/**
 * What's wrong with the sheets' IDs, compared with the IDs they had at `ref`, such as
 * origin/main, as a sheet's ID never changes (spec 75). `sheets` are the sheets that
 * passed checkLibrary, and `before` holds their IDs then, by folder. A sheet new since
 * then, or one with no ID then, isn't in it, so has nothing to differ from.
 */
export function changedIdProblems(sheets, before, ref) {
  return sheets
    .filter(({ id, sheet }) => before.has(id) && before.get(id) !== sheet.id)
    .map(({ id, sheet }) => `sheets/${id}/${SHEET_FILE}: the ID was ${before.get(id)} at ${ref}, and is now ${sheet.id}. A sheet's ID never changes, as the website and the app know the sheet by it, so put ${before.get(id)} back.`);
}

/**
 * Checks groups.json's text: a list of group names, each with something in
 * it, and none twice. Returns the problems, and the names if there are none.
 */
export function checkGroups(text) {
  let groups;
  try {
    groups = JSON.parse(text);
  } catch {
    return { problems: ["isn't valid JSON."] };
  }
  if (!Array.isArray(groups)) return { problems: ['must be a list of group names, such as ["Computing", "Geography"].'] };
  const problems = [];
  const seen = new Set();
  groups.forEach((group, index) => {
    const place = `group ${index + 1}`;
    if (typeof group !== "string" || group.trim() === "") problems.push(`${place} must be a name with something in it.`);
    else if (group !== group.trim()) problems.push(`${place}: "${group}" has spaces at its start or end.`);
    else if (seen.has(group)) problems.push(`${place}: "${group}" is listed twice.`);
    else seen.add(group);
  });
  if (groups.length === 0) problems.push("there are no groups.");
  return problems.length ? { problems } : { problems, groups };
}

/**
 * Why a sheet's group isn't allowed, or null if it is. With no good list of
 * groups, only its presence is checked, as groups.json's own problems say the rest.
 */
function groupProblem(group, groups) {
  const names = groups ? ` Use one of the names in ${GROUPS_FILE}: ${groups.join(", ")}.` : "";
  if (group === undefined) return `the group is missing.${names}`;
  if (typeof group !== "string" || group.trim() === "") return `the group must be a name with something in it.${names}`;
  if (groups && !groups.includes(group)) return `the group "${group}" isn't in ${GROUPS_FILE}.${names} A sheet that needs a new group adds it there.`;
  return null;
}

/**
 * What's wrong with a sheet's preview: the IDs of the entries people see before
 * they add the sheet (website spec 60). It shows enough to choose the sheet by,
 * but not enough to use it. Whether they're good ones is for a person to judge.
 */
export function previewProblems(preview, sheet) {
  if (preview === undefined) return ["the preview is missing. List the IDs of the entries people see before they add the sheet. CONTRIBUTING.md says how to choose them."];
  if (!Array.isArray(preview) || preview.some((id) => typeof id !== "string")) return ['the preview must be a list of entry IDs, such as ["bowline", "clove-hitch"].'];
  const problems = [];
  const chosen = new Set();
  const ids = new Set(sheet.sections.flatMap((section) => section.entries.map((entry) => entry.id)));
  for (const id of preview) {
    if (!ids.has(id)) problems.push(`the preview lists "${id}", but the sheet has no entry with that ID.`);
    else if (chosen.has(id)) problems.push(`the preview lists "${id}" twice.`);
    chosen.add(id);
  }
  if (problems.length) return problems;
  if (preview.length < PREVIEW_MIN) problems.push(`the preview has ${preview.length} of the sheet's entries, but must have at least ${PREVIEW_MIN}.`);
  const most = Math.max(PREVIEW_MIN, Math.min(PREVIEW_MAX, Math.floor(ids.size / 4)));
  if (preview.length > most) problems.push(`the preview has ${preview.length} of the sheet's ${ids.size} entries, but may have at most ${most}: ${PREVIEW_MAX}, or a quarter of the sheet if that's fewer.`);
  const used = sheet.sections.filter((section) => section.entries.some((entry) => chosen.has(entry.id)));
  const sections = Math.min(PREVIEW_SECTIONS, sheet.sections.length);
  if (used.length < sections) problems.push(`the preview's entries come from too few sections: ${used.length}, but at least ${sections} are needed.`);
  for (const section of used) {
    if (section.entries.length > 1 && section.entries.every((entry) => chosen.has(entry.id))) problems.push(`the preview has every entry in the section "${section.title}". Leave at least one out.`);
  }
  const bytes = Buffer.byteLength(previewFile(sheet, { preview }));
  if (bytes > PREVIEW_BYTES) problems.push(`the preview is ${bytes} bytes, but the app downloads at most ${PREVIEW_BYTES}. Leave out an entry with a big image.`);
  return problems;
}

/**
 * Checks an about.json's text: its group, licence, credits and preview, and
 * nothing else. The group isn't required here, as past versions read from the
 * history have none, nor is the preview. checkLibrary requires both of today's sheets.
 */
export function checkAbout(text) {
  const problems = [];
  let about;
  try {
    about = JSON.parse(text);
  } catch {
    return { problems: ["isn't valid JSON."] };
  }
  if (!isObject(about)) return { problems: ["must be a JSON object."] };

  for (const field of Object.keys(about)) {
    if (!ABOUT_FIELDS.includes(field)) problems.push(`"${field}" isn't allowed. Only "group", "licence", "credits" and "preview" are.`);
  }
  if (!("licence" in about)) problems.push(`the licence is missing. Use one of ${LICENCES.join(", ")}.`);
  else if (!LICENCES.includes(about.licence)) problems.push(`the licence must be one of ${LICENCES.join(", ")}.`);

  if (!("credits" in about)) problems.push(`the credits are missing. Use an empty list, [], when nothing needs a credit.`);
  else if (!Array.isArray(about.credits)) problems.push("the credits must be a list.");
  else {
    about.credits.forEach((credit, index) => {
      const place = `credit ${index + 1}`;
      if (!isObject(credit)) {
        problems.push(`${place} must be an object with "text", and an optional "url".`);
        return;
      }
      for (const field of Object.keys(credit)) {
        if (field !== "text" && field !== "url") problems.push(`${place}: "${field}" isn't allowed. Only "text" and "url" are.`);
      }
      if (typeof credit.text !== "string" || credit.text.trim() === "") problems.push(`${place}: the text is missing or empty.`);
      else if (credit.text !== credit.text.trim()) problems.push(`${place}: the text has spaces at its start or end.`);
      if ("url" in credit && !isWebAddress(credit.url)) problems.push(`${place}: the url must be a web address starting https://.`);
    });
  }
  return problems.length ? { problems } : { problems, about };
}

/** The published layout's version. A change the website couldn't read starts v2. */
export const LAYOUT = "v1";

export function sha256(data) {
  return createHash("sha256").update(data).digest("hex");
}

/**
 * A sheet's version file: its licence, its credits and the sheet itself, as
 * JSON with no spaces. `raw` is sheet.json's bytes. The website works this out
 * again from the index and the sheet, so it must stay exactly as it is.
 */
export function versionFile(raw, about) {
  return JSON.stringify({ licence: about.licence, credits: about.credits, sheet: JSON.parse(raw.toString("utf8")) });
}

/** A sheet's version: the SHA-256 of its version file. A change to the sheet, its licence or its credits changes it. */
export function versionOf(raw, about) {
  return sha256(versionFile(raw, about));
}

/**
 * A sheet's preview file (website spec 60), which the website and the app show
 * until the sheet is added: every section's title and count, and the sheet with
 * only the entries its about.json picks, and the images they show. As JSON with
 * no spaces.
 */
export function previewFile(sheet, about) {
  const picked = new Set(about.preview);
  const sections = sheet.sections
    .map((section) => ({ ...section, entries: section.entries.filter((entry) => picked.has(entry.id)) }))
    .filter((section) => section.entries.length > 0);
  const shown = new Set(sections.flatMap((s) => s.entries.flatMap((entry) => [...entry.answer, ...(entry.detail ?? [])].map((part) => part.image))));
  const { images, sections: _, ...rest } = sheet;
  const kept = images?.filter((image) => shown.has(image.id)) ?? [];
  return JSON.stringify({
    sections: sheet.sections.map(({ id, title, entries }) => ({ id, title, entries: entries.length })),
    sheet: { ...rest, ...(kept.length ? { images: kept } : {}), sections }
  });
}

/** A preview file's size and SHA-256, for the index. */
function previewDetails(sheet, about) {
  const bytes = Buffer.from(previewFile(sheet, about), "utf8");
  return { bytes: bytes.length, sha256: sha256(bytes) };
}

/**
 * The index for checked sheets, as spec 18's "The published folder" says.
 * `libraryHash` is the SHA-256 of the sheets list as JSON with no spaces, so
 * a change to any sheet, group, licence, credit or preview changes it. The
 * group and the preview aren't in the version, so moving a sheet, or changing
 * what its preview shows, doesn't make anyone's copy out of date.
 */
export function buildIndex(sheets) {
  const list = [...sheets]
    .sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0))
    .map(({ id, raw, sheet, about }) => ({
      id,
      title: sheet.title,
      ...(sheet.description === undefined ? {} : { description: sheet.description }),
      // The sheet's tags, which the website's and the app's searches of the library match (website spec 54).
      ...(sheet.tags === undefined ? {} : { tags: sheet.tags }),
      schemaVersion: sheet.schemaVersion,
      sections: sheet.sections.length,
      entries: sheet.sections.reduce((total, section) => total + section.entries.length, 0),
      images: sheet.images?.length ?? 0,
      bytes: raw.length,
      sha256: sha256(raw),
      version: versionOf(raw, about),
      group: about.group,
      licence: about.licence,
      credits: about.credits,
      preview: previewDetails(sheet, about)
    }));
  return { libraryHash: sha256(JSON.stringify(list)), sheets: list };
}

/**
 * Writes the published folder to `out`, replacing anything there: the index,
 * each sheet byte for byte, its preview, and a file for each version. `versions` holds the
 * version files of the past, by version. The sheets' own are always written.
 */
export function writePublished(out, sheets, versions = new Map()) {
  const index = buildIndex(sheets);
  rmSync(out, { recursive: true, force: true });
  mkdirSync(join(out, LAYOUT, "sheets"), { recursive: true });
  writeFileSync(join(out, LAYOUT, "index.json"), JSON.stringify(index, null, 2) + "\n");
  for (const { id, raw } of sheets) writeFileSync(join(out, LAYOUT, "sheets", `${id}.json`), raw);
  mkdirSync(join(out, LAYOUT, "previews"));
  for (const { id, sheet, about } of sheets) writeFileSync(join(out, LAYOUT, "previews", `${id}.json`), previewFile(sheet, about));
  mkdirSync(join(out, LAYOUT, "versions"));
  const current = sheets.map(({ raw, about }) => versionFile(raw, about));
  const all = new Map([...versions, ...current.map((text) => [sha256(text), text])]);
  for (const [version, text] of all) writeFileSync(join(out, LAYOUT, "versions", `${version}.json`), text);
  return index;
}

export function isObject(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isWebAddress(value) {
  if (typeof value !== "string") return false;
  try {
    return new URL(value).protocol === "https:";
  } catch {
    return false;
  }
}
