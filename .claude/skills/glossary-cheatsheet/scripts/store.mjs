// The glossary itself, and the cheat sheet made from it. No files or network here, so it can be tested.
//
// The glossary maps each term to the sources it has an entry from, and each of those to its meanings:
//   { "<term>": { "<source>": { id, section?, meanings: [{ stands_for, synopsis, ref?, url?, context?, added }] } } }
// A term has one record per source, which is one entry on the cheat sheet. A record's id is set when it's
// first saved and never changes, as people's copies of the sheet are updated by matching ids.

export const SOURCE_NAME = /^[a-z0-9][a-z0-9-]{0,29}$/;
const MAX_ID = 40;

export function slug(s) {
  return s
    .normalize("NFKD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[’']/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

/** Compares terms ignoring case, spaces, hyphens, underscores and dots, so "Windows11" finds "Windows 11" and "e.g." finds "EG". */
export const norm = (s) => s.toLowerCase().replace(/[\s\-_.]/g, "");

/** The glossary's terms that match `term`. Usually one, but "MOPS" and "MOPs" are both found by "mops". */
export function matchingTerms(g, term) {
  return Object.keys(g).filter((k) => norm(k) === norm(term));
}

function distance(a, b) {
  const d = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    let prev = d[0];
    d[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const t = d[j];
      d[j] = Math.min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
      prev = t;
    }
  }
  return d[b.length];
}

/** Terms spelled close to `term`, closest first. */
export function closeTerms(g, term, n = 5) {
  const t = norm(term);
  const most = t.length <= 4 ? 1 : 2;
  return Object.keys(g)
    .map((k) => [k, distance(t, norm(k))])
    .filter(([, d]) => d > 0 && d <= most)
    .sort((a, b) => a[1] - b[1] || a[0].localeCompare(b[0]))
    .slice(0, n)
    .map(([k]) => k);
}

/**
 * What the glossary holds for a term, from each of `sources` (names, in order).
 * Returns { terms, found: [{ term, source, record }], have: [source], missing: [source], other: [...] },
 * where `other` holds entries from sources that aren't in `sources`, such as one no longer configured.
 */
export function lookupState(g, term, sources) {
  const terms = matchingTerms(g, term);
  const found = [];
  const other = [];
  for (const t of terms) {
    for (const [source, record] of Object.entries(g[t])) {
      (sources.includes(source) ? found : other).push({ term: t, source, record });
    }
  }
  const have = sources.filter((s) => found.some((f) => f.source === s));
  return { terms, found, have, missing: sources.filter((s) => !have.includes(s)), other };
}

/** A new entry id for a term from a source, unlike every id in the glossary. */
export function newId(g, term, source) {
  const used = new Set(Object.values(g).flatMap((r) => Object.values(r).map((x) => x.id)));
  const s = slug(source);
  const base = (slug(term).slice(0, MAX_ID - s.length - 1).replace(/-+$/, "") || "term") + "-" + s;
  if (!used.has(base)) return base;
  for (let n = 2; ; n++) {
    const id = `${base.slice(0, MAX_ID - String(n).length - 1).replace(/-+$/, "")}-${n}`;
    if (!used.has(id)) return id;
  }
}

/**
 * Adds a meaning of a term from a source, or replaces the one with the same stands_for.
 * `section` is kept from the record, then from the term's other sources, when not given.
 * Returns { term, record, replaced }.
 */
export function addMeaning(g, { term, source, section, meaning }) {
  const key = matchingTerms(g, term).find((k) => k === term) ?? Object.keys(g).find((k) => k.toLowerCase() === term.toLowerCase()) ?? term;
  const records = (g[key] ??= {});
  const record = (records[source] ??= { id: newId(g, key, source), meanings: [] });
  const sec = section ?? record.section ?? Object.values(records).find((r) => r.section)?.section;
  if (sec) record.section = sec;
  const before = record.meanings.length;
  record.meanings = record.meanings.filter((m) => m.stands_for.toLowerCase() !== meaning.stands_for.toLowerCase());
  const replaced = record.meanings.length < before;
  record.meanings.push(meaning);
  return { term: key, record, replaced };
}

/** Removes a term's meanings from a source: the one given, or all. Returns how many were removed. */
export function removeMeanings(g, term, source, standsFor) {
  let n = 0;
  for (const k of matchingTerms(g, term)) {
    const r = g[k][source];
    if (!r) continue;
    const keep = standsFor ? r.meanings.filter((m) => m.stands_for.toLowerCase() !== standsFor.toLowerCase()) : [];
    n += r.meanings.length - keep.length;
    r.meanings = keep;
    if (!keep.length) delete g[k][source];
    if (!Object.keys(g[k]).length) delete g[k];
  }
  return n;
}

/** The glossary with its terms in order, ready to save. */
export function sorted(g) {
  return Object.fromEntries(
    Object.keys(g)
      .sort((a, b) => a.toLowerCase().localeCompare(b.toLowerCase()) || a.localeCompare(b))
      .map((k) => [k, Object.fromEntries(Object.keys(g[k]).sort().map((s) => [s, g[k][s]]))])
  );
}

// --- The cheat sheet -----------------------------------------------------------------------------

const cut = (s, n) => {
  const a = Array.from(s.trim());
  return a.length <= n ? a.join("") : a.slice(0, n - 1).join("").trimEnd() + "…";
};
const sentence = (s) => (/[.!?)"”]$/.test(s) ? s : s + ".");

/** The sections, in order: the configured ones then "Other terms", or else one per first letter. */
export function sheetSections(config) {
  if (config.sections?.length) {
    const list = config.sections.map((s) => ({ id: s.id, title: s.title }));
    if (!list.some((s) => s.id === "other")) list.push({ id: "other", title: "Other terms" });
    return list;
  }
  return [{ id: "0-9", title: "0–9 and symbols" }, ..."ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("").map((c) => ({ id: c.toLowerCase(), title: c }))];
}

function sectionOf(term, record, config, ids) {
  if (config.sections?.length) return ids.has(record.section) ? record.section : "other";
  const c = slug(term)[0];
  return c && c >= "a" && c <= "z" ? c : "0-9";
}

/** One entry: the term, what it stands for from this source, and the source as a tag. */
export function makeEntry(term, source, record, tag) {
  const ms = record.meanings;
  const answer = ms.slice(0, 4).map((m) => ({ text: cut(m.stands_for, 120) }));
  answer.push({ tags: [cut(tag, 30)] });
  const many = ms.length > 1;
  const detail = ms.map((m) => {
    const lines = [];
    const syn = m.synopsis?.trim() ?? "";
    const same = syn.replace(/\.$/, "").toLowerCase() === m.stands_for.trim().toLowerCase();
    if (syn && !same) lines.push(many ? `${m.stands_for.trim()}: ${syn}` : syn);
    else if (many) lines.push(m.stands_for.trim());
    if (m.context?.trim()) lines.push(sentence(m.context.trim()));
    const from = [m.ref?.trim(), m.url?.trim()].filter(Boolean).join(", ");
    if (from) lines.push(`From ${tag}: ${from}`);
    return lines.join("\n");
  }).filter(Boolean);
  // A detail holds up to 10 parts: run any past that into the last.
  if (detail.length > 10) detail.splice(9, detail.length, detail.slice(9).join("\n\n"));
  const entry = { id: record.id, label: cut(term, 120), answer };
  if (detail.length) entry.detail = detail.map((t) => ({ text: cut(t, 1000) }));
  return entry;
}

/** The whole glossary as a My CheatSheets sheet: one entry per term per source. */
export function makeSheet(g, config) {
  const sections = sheetSections(config);
  const ids = new Set(sections.map((s) => s.id));
  const bySection = new Map(sections.map((s) => [s.id, []]));
  for (const [term, records] of Object.entries(g)) {
    for (const [source, record] of Object.entries(records)) {
      if (!record.meanings?.length) continue;
      const tag = config.sources?.[source]?.tag ?? source;
      bySection.get(sectionOf(term, record, config, ids)).push(makeEntry(term, source, record, tag));
    }
  }
  const s = config.sheet ?? {};
  const sheet = { schemaVersion: 1, title: s.title || "Glossary" };
  if (s.description) sheet.description = s.description;
  if (s.tags?.length) sheet.tags = s.tags;
  sheet.sections = sections
    .filter((sec) => bySection.get(sec.id).length)
    .map((sec) => ({
      id: sec.id,
      title: sec.title,
      entries: bySection.get(sec.id).sort((a, b) => a.label.toLowerCase().localeCompare(b.label.toLowerCase()) || a.id.localeCompare(b.id))
    }));
  return sheet;
}

/** What changed between two versions of the sheet, by entry id. */
export function sheetChanges(before, after) {
  const entries = (sheet) => new Map((sheet?.sections ?? []).flatMap((s) => s.entries.map((e) => [e.id, e])));
  const a = entries(before);
  const b = entries(after);
  const name = (e) => `${e.label} [${e.answer.find((p) => p.tags)?.tags[0] ?? "?"}]`;
  return {
    added: [...b.values()].filter((e) => !a.has(e.id)).map(name),
    changed: [...b.values()].filter((e) => a.has(e.id) && JSON.stringify(a.get(e.id)) !== JSON.stringify(e)).map(name),
    removed: [...a.values()].filter((e) => !b.has(e.id)).map(name)
  };
}
