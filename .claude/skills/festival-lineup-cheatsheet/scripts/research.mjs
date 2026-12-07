// Looks up each band in a festival's lineup on Wikipedia, MusicBrainz and Deezer, and saves what
// it finds to research.json, beside lineup.json.
//   node research.mjs --festival download-2027 [--refresh] [--band "<name>"]... [--data <folder>]
// Without --refresh, only bands with no research yet are looked up.
// Exit codes: 0 done, every match sure or settled in overrides.json; 1 error, nothing written;
// 2 written, but some matches need checking.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { norm, readBandPage, titleBase } from "./wiki.mjs";

const UA = "festival-lineup-cheatsheet/1.0 (a personal cheat sheet builder)";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// The least time between two requests to each site, as Wikipedia and MusicBrainz refuse bursts (HTTP 429).
const GAP = { "en.wikipedia.org": 1000, "musicbrainz.org": 1100, "api.deezer.com": 150 };
const last = {};

async function getJson(url, tries = 5) {
  const host = new URL(url).host;
  for (let i = 1; ; i++) {
    const wait = (last[host] ?? 0) + (GAP[host] ?? 0) - Date.now();
    if (wait > 0) await sleep(wait);
    last[host] = Date.now();
    const res = await fetch(url, { headers: { "User-Agent": UA, Accept: "application/json" } });
    if (res.ok) return res.json();
    if (i >= tries || ![429, 500, 502, 503, 504].includes(res.status)) throw new Error(`HTTP ${res.status} from ${url}`);
    const after = Number(res.headers.get("retry-after"));
    await sleep(Number.isFinite(after) && after > 0 ? after * 1000 : 5000 * i);
  }
}

// --- Wikipedia --------------------------------------------------------------------------------

const WIKI = "https://en.wikipedia.org/w/api.php?format=json&formatversion=2&";

// Each page's wikitext and plain-text intro, in one request, as Wikipedia throttles many requests.
const PAGE_PROPS = "prop=revisions|extracts&rvprop=content&rvslots=main&exintro=1&explaintext=1&exlimit=max&redirects=1";

async function wikiPages(query) {
  const j = await getJson(`${WIKI}action=query&${PAGE_PROPS}&${query}`);
  return (j.query?.pages ?? [])
    .filter((p) => !p.missing && p.revisions?.[0])
    .map((p) => ({ title: p.title, text: p.revisions[0].slots.main.content, intro: p.extract?.trim() || null }));
}

/** The band's page: an override's title, or the one search result whose title is the band's name and has a musical artist infobox. */
async function findWikipedia(name, override) {
  if (override === null) return { page: null, status: "none by override" };
  // Search first, then fetch only the titles that are the band's name: a search that fetches every
  // result's content gets cut short when the pages are long, and leaves some pages out.
  let titles = [override];
  if (!override) {
    const j = await getJson(`${WIKI}action=query&list=search&srlimit=15&srsearch=${encodeURIComponent(`${name} band music`)}`);
    titles = (j.query?.search ?? []).map((r) => r.title).filter((t) => norm(titleBase(t)) === norm(name));
  }
  const pages = [];
  for (const t of titles) pages.push(...(await wikiPages(`titles=${encodeURIComponent(t)}`)));
  const found = pages.map((p) => ({ title: p.title, intro: p.intro, data: readBandPage(p.text) })).filter((p) => p.data);
  const unique = [...new Map(found.map((f) => [f.title, f])).values()];
  if (override) {
    if (!unique.length) throw new Error(`${name}: overrides.wikipedia names "${override}", which has no musical artist infobox.`);
    return { page: unique[0], status: "override" };
  }
  if (unique.length === 1) return { page: unique[0], status: "sure" };
  if (unique.length > 1) return { page: null, status: "ambiguous", candidates: unique.map((u) => u.title) };
  return { page: null, status: "not found" };
}

// --- MusicBrainz, for bands Wikipedia doesn't have -------------------------------------------

const MB = "https://musicbrainz.org/ws/2/";
const mb = (path) => getJson(`${MB}${path}${path.includes("?") ? "&" : "?"}fmt=json`);

async function findMusicBrainz(name, override) {
  if (override === null) return { artist: null, status: "none by override" };
  let id = override;
  let status = "override";
  if (!id) {
    const j = await mb(`artist?limit=10&query=${encodeURIComponent(`artist:"${name}"`)}`);
    const exact = (j.artists ?? []).filter((a) => a.score >= 90 && [a.name, ...(a.aliases ?? []).map((x) => x.name)].some((n) => norm(n) === norm(name)));
    if (!exact.length) return { artist: null, status: "not found" };
    if (exact.length > 1) {
      return { artist: null, status: "ambiguous", candidates: exact.map((a) => `${a.id} ${a.name}${a.disambiguation ? ` (${a.disambiguation})` : ""}${a.area ? `, ${a.area.name}` : ""}`) };
    }
    id = exact[0].id;
    status = "sure";
  }
  const a = await mb(`artist/${id}?inc=genres+tags+artist-rels`);
  const members = (a.relations ?? []).filter((r) => r.type === "member of band" && r.direction === "backward");
  const roles = (r) => (r.attributes ?? []).filter((x) => !["original", "founder"].includes(x)).join(", ") || null;
  const genres = (a.genres?.length ? a.genres : (a.tags ?? []).filter((t) => t.count > 0))
    .sort((x, y) => y.count - x.count)
    .map((g) => g.name);
  return {
    status,
    artist: {
      id,
      url: `https://musicbrainz.org/artist/${id}`,
      name: a.name,
      disambiguation: a.disambiguation || null,
      solo: a.type === "Person",
      genres,
      origin: [a["begin-area"]?.name, a.area?.name].filter((x, i, all) => x && all.indexOf(x) === i).join(", ") || null,
      // A person's begin date is their birth, not when they started.
      formed: a.type !== "Person" && a["life-span"]?.begin ? Number(a["life-span"].begin.slice(0, 4)) : null,
      members: members.filter((r) => !r.ended).map((r) => ({ name: r.artist.name, roles: roles(r) })),
      pastMembers: members.filter((r) => r.ended).map((r) => r.artist.name)
    }
  };
}

// --- Deezer: similar artists and top tracks ----------------------------------------------------

const DEEZER = "https://api.deezer.com/";

async function findDeezer(name, override) {
  if (override === null) return { artist: null, status: "none by override" };
  let pick;
  let status;
  let candidates;
  if (override) {
    pick = await getJson(`${DEEZER}artist/${override}`);
    if (pick.error) throw new Error(`${name}: overrides.deezer names ${override}, which Deezer doesn't have.`);
    status = "override";
  } else {
    const j = await getJson(`${DEEZER}search/artist?limit=15&q=${encodeURIComponent(name)}`);
    const exact = (j.data ?? []).filter((a) => norm(a.name) === norm(name)).sort((a, b) => b.nb_fan - a.nb_fan);
    if (!exact.length) return { artist: null, status: "not found", candidates: (j.data ?? []).slice(0, 3).map((a) => `${a.id} ${a.name} (${a.nb_fan} fans)`) };
    pick = exact[0];
    // Two acts with the same name and a similar following: take the bigger, but check it.
    status = exact.length > 1 && exact[1].nb_fan * 4 >= exact[0].nb_fan ? "weak" : "sure";
    if (status === "weak") candidates = exact.slice(0, 4).map((a) => `${a.id} ${a.name} (${a.nb_fan} fans)`);
  }
  const related = await getJson(`${DEEZER}artist/${pick.id}/related?limit=25`);
  const top = await getJson(`${DEEZER}artist/${pick.id}/top?limit=10`);
  const titles = [...new Set((top.data ?? []).map((t) => t.title_short ?? t.title))].slice(0, 5);
  return {
    status,
    candidates,
    artist: {
      id: pick.id,
      url: `https://www.deezer.com/artist/${pick.id}`,
      name: pick.name,
      fans: pick.nb_fan,
      related: (related.data ?? []).map((a) => a.name),
      top: titles
    }
  };
}

// --- Putting it together -----------------------------------------------------------------------

/** Looks a band up everywhere. `o` is overrides.json. Returns its research and anything to check. */
export async function researchBand(band, o = {}) {
  const name = band.name;
  const lookup = band.searchAs ?? name;
  const check = [];
  const has = (table) => Object.hasOwn(o[table] ?? {}, name);
  const w = await findWikipedia(lookup, has("wikipedia") ? o.wikipedia[name] : undefined);
  let wikipedia = null;
  if (w.page) {
    wikipedia = { title: w.page.title, url: `https://en.wikipedia.org/wiki/${encodeURIComponent(w.page.title.replace(/ /g, "_"))}`, match: w.status, ...w.page.data, intro: w.page.intro };
  } else if (w.status === "ambiguous") check.push(`Wikipedia: more than one page could be ${name}: ${w.candidates.join(" / ")}. Choose in overrides.wikipedia, or null for none.`);
  let musicbrainz = null;
  if (!wikipedia || !wikipedia.genres.length || !wikipedia.members.length) {
    const m = await findMusicBrainz(lookup, has("musicbrainz") ? o.musicbrainz[name] : undefined);
    musicbrainz = m.artist ? { match: m.status, ...m.artist } : null;
    if (m.status === "ambiguous") check.push(`MusicBrainz: more than one artist could be ${name}: ${m.candidates.join(" / ")}. Choose in overrides.musicbrainz, or null for none.`);
  }
  const d = await findDeezer(lookup, has("deezer") ? o.deezer[name] : undefined);
  const deezer = d.artist ? { match: d.status, ...d.artist } : null;
  if (d.status === "weak") check.push(`Deezer: more than one artist is called ${name}, so the one with most fans was taken: ${d.candidates.join(" / ")}. Its related artists: ${deezer.related.slice(0, 6).join(", ")}. Settle it in overrides.deezer.`);
  return { research: { fetched: new Date().toISOString().slice(0, 10), wikipedia, musicbrainz, deezer }, check };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { values } = parseArgs({
    options: {
      festival: { type: "string" },
      refresh: { type: "boolean", default: false },
      band: { type: "string", multiple: true },
      data: { type: "string" }
    }
  });
  if (!values.festival) {
    console.error('Usage: node research.mjs --festival <id> [--refresh] [--band "<name>"]... [--data <folder>]');
    process.exit(1);
  }
  const dir = join(values.data ?? fileURLToPath(new URL("../data", import.meta.url)), values.festival);
  const read = (f, fallback) => (existsSync(join(dir, f)) ? JSON.parse(readFileSync(join(dir, f), "utf8")) : fallback);
  try {
    const lineup = read("lineup.json", null);
    if (!lineup) throw new Error(`No lineup.json in ${dir}`);
    const overrides = read("overrides.json", {});
    const research = read("research.json", {});
    const names = new Set(lineup.bands.map((b) => b.name));
    for (const b of values.band ?? []) if (!names.has(b)) throw new Error(`"${b}" isn't in lineup.json.`);
    const todo = lineup.bands.filter((b) => (values.band ? values.band.includes(b.name) : values.refresh || !research[b.name]));
    const toCheck = [];
    for (const [i, band] of todo.entries()) {
      try {
        const { research: r, check } = await researchBand(band, overrides);
        research[band.name] = r;
        toCheck.push(...check);
        const got = [r.wikipedia && "Wikipedia", r.musicbrainz && "MusicBrainz", r.deezer && "Deezer"].filter(Boolean);
        console.log(`${i + 1}/${todo.length} ${band.name}: ${got.length ? got.join(", ") : "nothing found"}`);
      } catch (e) {
        toCheck.push(`${band.name}: the lookup failed, so it's kept as it was: ${e.message}`);
        console.log(`${i + 1}/${todo.length} ${band.name}: FAILED ${e.message}`);
      }
      // Save as we go, so a failure late on loses nothing.
      writeFileSync(join(dir, "research.json"), `${JSON.stringify(sortKeys(research, lineup), null, 2)}\n`);
    }
    const gone = Object.keys(research).filter((n) => !names.has(n));
    if (gone.length) console.log(`\nIn research.json but not lineup.json, so not on the sheet: ${gone.join(", ")}`);
    if (toCheck.length) console.log(`\nTO CHECK (${toCheck.length}):\n${toCheck.map((x) => `  ${x}`).join("\n")}`);
    process.exit(toCheck.length ? 2 : 0);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}

/** research.json in lineup order, so its diffs are easy to read. */
function sortKeys(research, lineup) {
  const order = lineup.bands.map((b) => b.name);
  const rank = (n) => (order.includes(n) ? order.indexOf(n) : order.length);
  return Object.fromEntries(Object.entries(research).sort(([a], [b]) => rank(a) - rank(b) || a.localeCompare(b)));
}
