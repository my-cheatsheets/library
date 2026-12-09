// Wikipedia: the page named by the term, which for an acronym is often a list of what it can stand for,
// and a full-text search. No credential is needed. See wikipedia.md.

export const needsCredential = false;

export function check(source) {
  return /^https:\/\/[^/]+$/.test((source.root ?? "").replace(/\/+$/, ""))
    ? []
    : ['"root" must be the wiki\'s https address with no path, such as https://en.wikipedia.org.'];
}

const api = (source) => `${source.root.replace(/\/+$/, "")}/w/api.php?format=json&formatversion=2&`;

async function get(query, source, ctx) {
  const res = await fetch(api(source) + query, { headers: { "User-Agent": ctx.userAgent, Accept: "application/json" } });
  if (!res.ok) throw new Error(`HTTP ${res.status} from ${new URL(source.root).host}`);
  return res.json();
}

const strip = (s) => (s ?? "").replace(/<[^>]+>/g, "").replace(/&quot;/g, '"').replace(/&amp;/g, "&").replace(/\s+/g, " ").trim();

/** The page with this title, following redirects: its intro, or all of it for a disambiguation page, which lists the meanings. */
async function page(title, source, ctx) {
  const props = "prop=extracts|pageprops|info&ppprop=disambiguation&inprop=url&explaintext=1&redirects=1";
  let j = await get(`action=query&${props}&exintro=1&titles=${encodeURIComponent(title)}`, source, ctx);
  let p = j.query?.pages?.[0];
  if (!p || p.missing || p.invalid) return null;
  const disambiguation = p.pageprops && "disambiguation" in p.pageprops;
  if (disambiguation) {
    j = await get(`action=query&${props}&titles=${encodeURIComponent(p.title)}`, source, ctx);
    p = j.query.pages[0];
  }
  const redirect = j.query?.redirects?.[0];
  return { title: p.title, url: p.fullurl, disambiguation, redirectedFrom: redirect?.from, text: (p.extract ?? "").trim() };
}

export async function find({ term, phrase, limit = 10 }, source, ctx) {
  const out = [];
  for (const q of [term, phrase].filter(Boolean)) {
    const p = await page(q, source, ctx);
    out.push({
      query: `page titled "${q}"`,
      total: p ? 1 : 0,
      results: p
        ? [{
            title: p.title + (p.disambiguation ? " (disambiguation page: the meanings are listed)" : "") + (p.redirectedFrom ? ` (redirected from ${p.redirectedFrom})` : ""),
            ref: p.title,
            url: p.url,
            excerpt: p.text.slice(0, p.disambiguation ? 3000 : 600)
          }]
        : []
    });
    const j = await get(`action=query&list=search&srlimit=${limit}&srsearch=${encodeURIComponent(q === phrase ? `"${q}"` : q)}`, source, ctx);
    out.push({
      query: `search for ${q === phrase ? `"${q}"` : q}`,
      total: j.query?.searchinfo?.totalhits,
      results: (j.query?.search ?? []).map((r) => ({
        title: r.title,
        ref: r.title,
        url: `${source.root.replace(/\/+$/, "")}/wiki/${encodeURIComponent(r.title.replace(/ /g, "_"))}`,
        excerpt: strip(r.snippet)
      }))
    });
  }
  return out;
}

/** A page, by its title: the intro, or the whole of a disambiguation page. */
export async function read(ref, source, ctx) {
  const p = await page(ref, source, ctx);
  if (!p) throw new Error(`There's no page titled "${ref}".`);
  return { title: p.title, url: p.url, text: p.text };
}
