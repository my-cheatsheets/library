// Turns a festival's lineup, research and notes into a My CheatSheets sheet.
import { norm } from "./wiki.mjs";

const ANSWER_TEXT = 120;
const DETAIL_TEXT = 1000;
const MAX_GENRES = 5;
const ON_THE_BILL = 4;

/** The sections before days are announced: headliners, then the rest by the first letter of their name. */
export const LETTER_SECTIONS = [
  { id: "a-c", title: "0–9, A–C", to: "c" },
  { id: "d-g", title: "D–G", to: "g" },
  { id: "h-l", title: "H–L", to: "l" },
  { id: "m-p", title: "M–P", to: "p" },
  { id: "q-s", title: "Q–S", to: "s" },
  { id: "t-z", title: "T–Z", to: "z" }
];

/** Without accents: "Mötley Crüe" → "Motley Crue". */
export const fold = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[‘’]/g, "'");

/** An id from a name: "Mötley Crüe" → "motley-crue". */
export const slug = (s) =>
  fold(s).toLowerCase().replace(/&/g, " and ").replace(/['’]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40).replace(/-$/, "");

/** How a band sorts: no accents, case or leading "The". */
export const sortKey = (name) => fold(name).toLowerCase().replace(/^the\s+/, "");

const GENRE_NAMES = { "pop-punk": "pop punk", "nu-metal": "nu metal", "hip-hop": "hip hop", "post hardcore": "post-hardcore", "alt-rock": "alternative rock", "alternative": "alternative rock" };

/** Genres as tags: lower case, one name for each, up to five. */
export function genreTags(genres) {
  const tags = [];
  for (const g of genres ?? []) {
    let t = fold(g).toLowerCase().replace(/\s+music$/, "").replace(/\s+/g, " ").trim();
    t = GENRE_NAMES[t] ?? t;
    if (t && t.length <= 30 && !tags.includes(t)) tags.push(t);
    if (tags.length === MAX_GENRES) break;
  }
  return tags;
}

/** "Prefix: a, b, c" with as many items as fit in `max` characters, or null if none do. */
export function fit(prefix, items, max = ANSWER_TEXT, sep = ", ") {
  let text = null;
  for (const item of items) {
    const next = text === null ? `${prefix}${item}` : `${text}${sep}${item}`;
    if (next.length > max) break;
    text = next;
  }
  return text;
}

/** One line a member: MusicBrainz lists a member once per instrument. "drums (drum set)" → "drums"; its "task" role means nothing here. */
export function mergeMembers(members) {
  const byName = new Map();
  for (const { name, roles } of members) {
    const entry = byName.get(name) ?? { list: [], onlyTask: true };
    if (roles !== "task") entry.onlyTask = false;
    for (const r of (roles ?? "").split(/,\s*/)) {
      const role = r.replace(/\s*\((drum set|electric guitar)\)$/, "").trim();
      if (role && role !== "task" && !entry.list.includes(role)) entry.list.push(role);
    }
    byName.set(name, entry);
  }
  // Someone credited only with a "task" isn't a performer.
  return [...byName].filter(([, e]) => !e.onlyTask).map(([name, e]) => ({ name, roles: e.list.length ? e.list.join(", ") : null }));
}

/** Everything known about a band, from its notes first, then Wikipedia, then MusicBrainz, then Deezer. */
export function bandInfo(band, research = {}, notes = {}) {
  const w = research.wikipedia;
  const m = research.musicbrainz;
  const d = research.deezer;
  const first = (...xs) => xs.find((x) => (Array.isArray(x) ? x.length : x != null && x !== ""));
  const members = mergeMembers(first(notes.members, w?.members, m?.members) ?? []);
  const sources = [];
  if (w) sources.push(`Wikipedia: ${w.url}`);
  if (m) sources.push(`MusicBrainz: ${m.url}`);
  if (d) sources.push(`Deezer: ${d.url}`);
  for (const s of notes.sources ?? []) sources.push(s);
  return {
    genres: genreTags(first(notes.genres, w?.genres, m?.genres?.slice(0, MAX_GENRES))),
    origin: first(notes.origin, w?.origin, m?.origin) ?? null,
    formed: first(notes.formed, w?.formed, m?.formed) ?? null,
    members,
    // Not anyone also in the current lineup, who left once and came back.
    pastMembers: [...new Set(first(notes.pastMembers, w?.pastMembers, m?.pastMembers) ?? [])].filter((p) => !members.some((x) => x.name === p)),
    similar: first(notes.similar, d?.related) ?? [],
    top: d?.top ?? [],
    style: notes.style ?? null,
    solo: notes.solo ?? w?.solo ?? m?.solo ?? false,
    sources
  };
}

/** For each band, the others on the bill like it: related either way on Deezer, or else sharing genres. */
export function onTheBill(bands, infos) {
  const byNorm = new Map(bands.map((b) => [norm(b.searchAs ?? b.name), b.name]));
  for (const b of bands) byNorm.set(norm(b.name), b.name);
  const related = new Map(bands.map((b) => [b.name, infos.get(b.name).similar.map((s) => byNorm.get(norm(s))).filter((n) => n && n !== b.name)]));
  const out = new Map();
  for (const b of bands) {
    const list = [...related.get(b.name)];
    for (const o of bands) if (o.name !== b.name && related.get(o.name).includes(b.name) && !list.includes(o.name)) list.push(o.name);
    if (!list.length) {
      const mine = infos.get(b.name).genres;
      const need = Math.min(2, mine.length);
      const scored = bands
        .filter((o) => o.name !== b.name && need)
        .map((o) => ({ name: o.name, shared: infos.get(o.name).genres.filter((g) => mine.includes(g)).length }))
        .filter((x) => x.shared >= need)
        .sort((x, y) => y.shared - x.shared || sortKey(x.name).localeCompare(sortKey(y.name)));
      list.push(...scored.map((x) => x.name));
    }
    out.set(b.name, list.slice(0, ON_THE_BILL));
  }
  return out;
}

/** An entry for one band. */
export function makeEntry(band, info, bill, onBillNames) {
  const entry = { id: band.id ?? slug(band.name), label: band.name };
  const alt = [...new Set([fold(band.name), ...(band.alt ?? [])])].filter((a) => a !== band.name);
  if (alt.length) entry.alt = alt.slice(0, 8);

  const answer = [];
  const status = [band.headliner && "Headliner", band.day, band.stage, band.official === false && "Not on the official list yet"].filter(Boolean).join(" · ");
  if (status) answer.push({ text: status });
  const where = [info.origin && `From ${info.origin}`, info.formed && `active since ${info.formed}`].filter(Boolean).join(", ");
  if (where) answer.push({ text: where.length > ANSWER_TEXT ? `From ${info.origin}`.slice(0, ANSWER_TEXT) : where });
  const outside = info.similar.filter((s) => !onBillNames.has(norm(s)));
  const like = fit("Sounds like: ", outside);
  if (like) answer.push({ text: like });
  const also = fit("Also on the bill: ", bill);
  if (also) answer.push({ text: also });
  if (info.genres.length) answer.push({ tags: info.genres });
  if (!answer.length) answer.push({ text: "Nothing found about this act yet" });
  entry.answer = answer;

  const detail = [];
  detail.push({ text: info.style ?? "No source found that describes this act's style yet." });
  if (info.members.length) {
    const lines = info.members.map((p) => (p.roles ? `${p.name} – ${p.roles}` : p.name));
    detail.push({ text: fit(info.solo ? "Band:\n" : "Lineup:\n", lines, DETAIL_TEXT, "\n") ?? "Lineup: too long to show" });
  } else if (info.solo) detail.push({ text: "Solo artist" });
  else detail.push({ text: "Lineup: not found in any source yet" });
  const past = fit("Former members: ", info.pastMembers, DETAIL_TEXT);
  if (past) detail.push({ text: past });
  const top = fit("Top tracks on Deezer: ", info.top, DETAIL_TEXT, "; ");
  if (top) detail.push({ text: top });
  const added = band.announced ? [`On the bill since ${longDate(band.announced)}`] : [];
  const sources = fit("", [...added, ...info.sources], DETAIL_TEXT, "\n");
  if (sources) detail.push({ text: sources });
  entry.detail = detail;
  return entry;
}

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
function longDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return `${d} ${MONTHS[m - 1]} ${y}`;
}

/** The sections: by day once any band has one, or else headliners then letters. Headliners lead each day. */
export function sectionsFor(lineup) {
  const byName = (a, b) => Number(!!b.headliner) - Number(!!a.headliner) || sortKey(a.name).localeCompare(sortKey(b.name), "en-GB");
  const bands = [...lineup.bands].sort(byName);
  if (bands.some((b) => b.day)) {
    const days = (lineup.days ?? []).map((day) => ({ id: slug(day), title: day, bands: bands.filter((b) => b.day === day) }));
    days.push({ id: "day-tba", title: "Day to be announced", bands: bands.filter((b) => !b.day) });
    return days.filter((s) => s.bands.length);
  }
  const sections = [{ id: "headliners", title: "Headliners", bands: bands.filter((b) => b.headliner) }];
  // A name starting with a digit or symbol goes in the first section.
  const sectionOf = (b) => {
    const c = sortKey(b.name)[0] ?? "";
    return LETTER_SECTIONS.find((x) => !/[a-z]/.test(c) || c <= x.to);
  };
  for (const s of LETTER_SECTIONS) {
    sections.push({ id: s.id, title: s.title, bands: bands.filter((b) => !b.headliner && sectionOf(b) === s) });
  }
  return sections.filter((s) => s.bands.length);
}

/** The whole sheet. `research` and `notes` map each band's name to its own. */
export function makeSheet(lineup, research, notes) {
  const infos = new Map(lineup.bands.map((b) => [b.name, bandInfo(b, research[b.name], notes[b.name])]));
  const bill = onTheBill(lineup.bands, infos);
  const onBillNames = new Set(lineup.bands.flatMap((b) => [norm(b.name), norm(b.searchAs ?? b.name)]));
  const s = lineup.sheet;
  return {
    schemaVersion: 1,
    title: s.title,
    description: s.description,
    tags: s.tags,
    sections: sectionsFor(lineup).map((sec) => ({
      id: sec.id,
      title: sec.title,
      entries: sec.bands.map((b) => makeEntry(b, infos.get(b.name), bill.get(b.name), onBillNames))
    }))
  };
}
