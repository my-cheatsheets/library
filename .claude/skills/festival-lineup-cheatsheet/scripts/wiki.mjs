// Reads what the sheet needs from a band's Wikipedia wikitext: its infobox and its members section.

/** A name for matching: lower case, no accents, letters and digits only. "Mötley Crüe" → "motleycrue". */
export const norm = (s) =>
  String(s ?? "")
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/&/g, "and")
    .replace(/[^a-z0-9]/g, "");

/** A Wikipedia title without its "(band)"-like ending: "Down (band)" → "Down". */
export const titleBase = (title) => title.replace(/\s*\([^)]*\)\s*$/, "");

/** The index just after the "}}" or "]]" closing the brackets that open at `start`, or -1. */
function closing(s, start) {
  let depth = 0;
  for (let i = start; i < s.length - 1; i++) {
    const two = s.slice(i, i + 2);
    if (two === "{{" || two === "[[") {
      depth++;
      i++;
    } else if (two === "}}" || two === "]]") {
      depth--;
      i++;
      if (depth === 0) return i + 1;
    }
  }
  return -1;
}

/** Splits text on "|" outside any {{ }} or [[ ]]. */
function splitTop(s) {
  const parts = [];
  let depth = 0;
  let from = 0;
  for (let i = 0; i < s.length; i++) {
    const two = s.slice(i, i + 2);
    if (two === "{{" || two === "[[") {
      depth++;
      i++;
    } else if (two === "}}" || two === "]]") {
      depth--;
      i++;
    } else if (s[i] === "|" && depth === 0) {
      parts.push(s.slice(from, i));
      from = i + 1;
    }
  }
  parts.push(s.slice(from));
  return parts;
}

/** Removes comments, references and footnote templates. */
export function stripRefs(s) {
  let out = String(s ?? "")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<ref[^>]*\/>/gi, "")
    .replace(/<ref[^>]*>[\s\S]*?<\/ref>/gi, "");
  const noise = /^\{\{\s*(efn|refn|sfn|r|citation needed|cn|better source|according to whom|when|by whom|dubious|clarify)\s*[|}]/i;
  for (let i = out.indexOf("{{"); i !== -1; i = out.indexOf("{{", i)) {
    if (noise.test(out.slice(i, i + 40))) {
      const end = closing(out, i);
      if (end === -1) break;
      out = out.slice(0, i) + out.slice(end);
    } else i += 2;
  }
  return out;
}

const LIST_TEMPLATES = /^(hlist|flatlist|flat list|ubl|unbulleted list|plainlist|plain list|nowrap|bulleted list|blist|nobold|small)$/i;

/** Replaces list templates with their items, one a line, and drops every other template. */
function unwrapTemplates(s) {
  let out = "";
  let i = 0;
  while (i < s.length) {
    const at = s.indexOf("{{", i);
    if (at === -1) {
      out += s.slice(i);
      break;
    }
    out += s.slice(i, at);
    const end = closing(s, at);
    if (end === -1) {
      out += s.slice(at);
      break;
    }
    const [name, ...params] = splitTop(s.slice(at + 2, end - 2));
    if (LIST_TEMPLATES.test(name.trim())) {
      out += `\n${params.filter((p) => !/^\s*[a-z_]+\s*=/i.test(p)).map(unwrapTemplates).join("\n")}\n`;
    }
    i = end;
  }
  return out;
}

/** Wiki markup to plain text: links to their shown text, no bold, italics or HTML. */
export function plain(s) {
  return String(s ?? "")
    .replace(/\[\[(?:[^|\]]*\|)?([^\]]*)\]\]/g, "$1")
    .replace(/\[https?:\/\/\S+\s+([^\]]*)\]/g, "$1")
    .replace(/'{2,}/g, "")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/&ndash;/g, "–")
    .replace(/&amp;/g, "&")
    .replace(/[ \t]+/g, " ")
    .trim();
}

/** The parameters of the page's {{Infobox musical artist}}, as raw wikitext, or null if it has none. */
export function infobox(wikitext) {
  const m = /\{\{\s*Infobox[ _]musical[ _]artist/i.exec(wikitext ?? "");
  if (!m) return null;
  const end = closing(wikitext, m.index);
  if (end === -1) return null;
  const params = {};
  for (const part of splitTop(wikitext.slice(m.index + 2, end - 2)).slice(1)) {
    const eq = part.indexOf("=");
    if (eq === -1) continue;
    params[part.slice(0, eq).trim().toLowerCase().replace(/\s+/g, "_")] = part.slice(eq + 1).trim();
  }
  return params;
}

/** An infobox value as a list: "{{hlist|[[Pop punk]]|[[skate punk]]}}" → ["Pop punk", "skate punk"]. */
export function listOf(value) {
  const text = unwrapTemplates(stripRefs(value));
  return text
    .split(/\n|<br\s*\/?>|,(?![^[]*\]\])|•|·/i)
    .map((x) => plain(x.replace(/^\s*\*+\s*/, "")))
    .map((x) => x.replace(/\s*\([^)]*\)\s*$/, "").trim())
    .filter((x) => x && !/^(and|or)$/i.test(x));
}

/** An infobox value as one line of text: "[[Poway, California]], U.S." → "Poway, California, U.S." */
export function textOf(value) {
  return listOf(value).join(", ") || null;
}

/** The first year in an infobox "years_active": "1992–2005, 2009–present" → 1992. */
export function firstYear(value) {
  const m = /\b(1[89]\d\d|20\d\d)\b/.exec(stripRefs(value ?? ""));
  return m ? Number(m[1]) : null;
}

/** The text of the page's members section, up to the next top-level heading, or "". */
function membersSection(wikitext) {
  const m = /^==\s*(?:band |group )?(?:members|personnel|line-?up)\s*==\s*$/im.exec(wikitext ?? "");
  if (!m) return "";
  const rest = wikitext.slice(m.index + m[0].length);
  const next = /^==[^=].*==\s*$/m.exec(rest);
  return next ? rest.slice(0, next.index) : rest;
}

/** Roles without their years: "vocals, bass (1992–2005) ; keyboards (2003)" → "vocals, bass, keyboards". */
export function tidyRoles(s) {
  return s
    .replace(/\s*\([^)]*\d{4}[^)]*\)/g, "")
    .replace(/\s*\(\s*\)/g, "")
    .split(/\s*[;,]\s*/)
    .map((x) => x.trim())
    .filter((x, i, all) => x && all.indexOf(x) === i)
    .join(", ");
}

/**
 * The roles each member plays, from bullet lines in the members section such as
 * "* [[Mark Hoppus]] – bass, lead vocals (1992–2005, 2009–present)". Returns
 * [{ name, roles, group }], where group is the subheading it's under, such as "Current members".
 */
export function memberRoles(wikitext) {
  const out = [];
  let group = "";
  for (const raw of stripRefs(membersSection(wikitext)).split("\n")) {
    const heading = /^===+\s*(.*?)\s*===+\s*$/.exec(raw);
    if (heading) {
      group = plain(heading[1]);
      continue;
    }
    const line = /^\*+\s*(.+)$/.exec(raw);
    if (!line) continue;
    const text = plain(unwrapTemplates(line[1]).replace(/\n/g, " "));
    const parts = text.split(/\s+[–—-]\s+|\s*:\s+/);
    if (parts.length < 2) continue;
    const name = parts[0].replace(/\s*\([^)]*\)\s*$/, "").trim();
    const roles = tidyRoles(parts.slice(1).join(", "));
    if (name && roles && name.length < 60) out.push({ name, roles, group });
  }
  return out;
}

/**
 * What the sheet uses from a band's page: genres, origin, first year, and current and past
 * members, each current member with roles where the members section gives them.
 */
export function readBandPage(wikitext) {
  const box = infobox(wikitext);
  if (!box) return null;
  const roles = memberRoles(wikitext);
  const roleOf = new Map(roles.map((r) => [norm(r.name), r.roles]));
  const current = listOf(box.members ?? box.current_members ?? "");
  const past = listOf(box.past_members ?? box.former_members ?? "");
  return {
    // A person's infobox has a birth date or birth name; a band's doesn't.
    solo: !!(box.birth_date || box.birth_name || box.born) || /^\s*(solo_singer|non_vocal_instrumentalist|singer)\s*$/i.test(box.background ?? ""),
    genres: listOf(box.genre ?? box.genres ?? ""),
    origin: textOf(box.origin ?? box.birth_place ?? "") ?? null,
    formed: firstYear(box.years_active),
    members: current.map((name) => ({ name, roles: roleOf.get(norm(name)) ?? null })),
    pastMembers: past
  };
}
