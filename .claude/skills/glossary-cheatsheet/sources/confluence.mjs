// Confluence: finds where a term is spelled out in a Confluence site's pages, and reads a page.
// Works with Confluence Data Center or Server (a personal access token) and Confluence Cloud (an email and
// an API token). See confluence.md for setting one up.

export const needsCredential = true;

export function check(source) {
  const problems = [];
  if (!/^https:\/\/[^/]+/.test(source.root ?? "")) problems.push('"root" must be the site\'s https address, such as https://confluence.example.com or https://example.atlassian.net/wiki.');
  if (source.spaces && !Array.isArray(source.spaces)) problems.push('"spaces" must be a list of space keys.');
  return problems;
}

const base = (source) => source.root.replace(/\/+$/, "");

function headers(source, ctx) {
  const secret = ctx.secret();
  // Cloud signs in with an email and an API token; Data Center and Server with a personal access token.
  const auth = source.user ? `Basic ${Buffer.from(`${source.user}:${secret}`).toString("base64")}` : `Bearer ${secret}`;
  return { Authorization: auth, Accept: "application/json" };
}

async function get(url, source, ctx) {
  const res = await fetch(url, { headers: { ...headers(source, ctx), "User-Agent": ctx.userAgent } });
  if (res.status === 401 || res.status === 403) throw new Error(`Confluence refused the credential (HTTP ${res.status}). It may have expired.`);
  if (!res.ok) throw new Error(`HTTP ${res.status} from ${new URL(url).pathname}`);
  return res.json();
}

const unhighlight = (s) => (s ?? "").replace(/@@@(end)?hl@@@/g, "").replace(/\s+/g, " ").trim();
const quote = (s) => s.replace(/["\\]/g, " ").trim();

async function search(cql, limit, source, ctx) {
  const spaces = source.spaces?.length ? ` AND space in (${source.spaces.map((k) => `"${quote(k)}"`).join(",")})` : "";
  const query = `(${cql})${spaces}`;
  const url = `${base(source)}/rest/api/search?limit=${limit}&excerpt=highlight&expand=content.space&cql=${encodeURIComponent(query)}`;
  const r = await get(url, source, ctx);
  return {
    query,
    total: r.totalSize,
    results: (r.results ?? []).map((x) => ({
      title: unhighlight(x.title),
      ref: x.content?.id,
      url: x.url ? base(source) + x.url : undefined,
      where: x.content?.space?.key ?? x.resultGlobalContainer?.title,
      excerpt: unhighlight(x.excerpt).slice(0, 300)
    }))
  };
}

/** Pages where the term sits next to a bracket, which is usually where it's spelled out: "Xyz (ABC)" or "ABC (Xyz". */
export async function find({ term, phrase, limit = 10 }, source, ctx) {
  const out = [];
  if (term) {
    const t = quote(term);
    out.push(await search(`text ~ "\\"${t} (\\"" OR text ~ "\\"(${t})\\""`, limit, source, ctx));
  }
  // A guessed expansion: a high total, with excerpts that use it the same way, confirms it.
  if (phrase) out.push(await search(`text ~ "\\"${quote(phrase)}\\""`, limit, source, ctx));
  return out;
}

const text = (html) =>
  html
    .replace(/<(br|\/p|\/h[1-6]|\/li|\/tr)[^>]*>/gi, "\n")
    .replace(/<\/t[dh]>/gi, " | ")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/[ \t]+/g, " ")
    .replace(/\n\s*\n+/g, "\n")
    .trim();

/** A page, by the id `find` gave as its ref. */
export async function read(ref, source, ctx) {
  if (!/^\d+$/.test(ref)) throw new Error("A Confluence page's ref is its numeric id, as find shows it.");
  const p = await get(`${base(source)}/rest/api/content/${ref}?expand=body.storage,space`, source, ctx);
  return {
    title: p.title,
    where: p.space?.key,
    url: p._links?.webui ? base(source) + p._links.webui : undefined,
    text: text(p.body?.storage?.value ?? "")
  };
}
