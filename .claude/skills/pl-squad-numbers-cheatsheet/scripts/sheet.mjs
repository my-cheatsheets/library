// Turns the season's players into a My CheatSheets sheet, and reads a sheet back.

export const TITLE = "Premier League Squad Numbers";
export const DESCRIPTION = "Premier League squad numbers and player details, by club.";
/** The sheet's own tags: search words for the sheet as a whole. */
export const SHEET_TAGS = ["football"];
export const POSITIONS = ["goalkeeper", "defender", "midfielder", "forward"];
export const REGISTRATION = { squad: "PL Squad", under21: "PL U21" };

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

/** A date of birth, "YYYY-MM-DD", as the sheet shows it: "Born 15 September 1995". */
export function bornText(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso ?? "");
  if (!m) throw new Error(`A date of birth must be YYYY-MM-DD: ${iso}`);
  const [y, mo, d] = m.slice(1).map(Number);
  const date = new Date(Date.UTC(y, mo - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== mo - 1 || date.getUTCDate() !== d) throw new Error(`A date of birth is not a real date: ${iso}`);
  return `Born ${d} ${MONTHS[mo - 1]} ${y}`;
}

/** Reads "Born 15 September 1995" back as "1995-09-15". */
function bornIso(text) {
  const m = /^Born (\d{1,2}) (\w+) (\d{4})$/.exec(text);
  const month = m ? MONTHS.indexOf(m[2]) + 1 : 0;
  if (!month) return null;
  return `${m[3]}-${String(month).padStart(2, "0")}-${m[1].padStart(2, "0")}`;
}

/** A club's section id: "Brighton & Hove Albion" → "brighton-and-hove-albion". */
export const slug = (s) =>
  s.toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

/** Clubs in A–Z order, ignoring a leading "AFC ", as the Premier League lists them. */
const sortName = (club) => club.replace(/^AFC /, "");
export const sortClubs = (clubs) => [...clubs].sort((a, b) => sortName(a).localeCompare(sortName(b), "en-GB"));

/**
 * Builds the sheet. `clubs` maps each club to its players, each
 * { number, name, position, country, born, list, alt }, where list is "squad", "under21" or null.
 * The country, then the date of birth, are text parts above the tags, each left out when null.
 */
export function makeSheet(clubs) {
  return {
    schemaVersion: 1,
    title: TITLE,
    description: DESCRIPTION,
    tags: SHEET_TAGS,
    sections: sortClubs(Object.keys(clubs)).map((club) => {
      const id = slug(club);
      return {
        id,
        title: club,
        entries: [...clubs[club]]
          .sort((a, b) => a.number - b.number)
          .map((p) => {
            const tags = [club];
            if (p.position) tags.push(p.position);
            if (p.list) tags.push(REGISTRATION[p.list]);
            const entry = { id: `${id}-${p.number}`, label: `${p.number}. ${p.name}` };
            if (p.alt?.length) entry.alt = p.alt;
            entry.answer = [];
            if (p.country) entry.answer.push({ text: p.country });
            if (p.born) entry.answer.push({ text: bornText(p.born) });
            entry.answer.push({ tags });
            return entry;
          })
      };
    })
  };
}

/** Reads a sheet this skill made back into players: { club, number, name, position, country, born, list, alt }. */
export function readSheet(sheet) {
  const lists = Object.fromEntries(Object.entries(REGISTRATION).map(([k, v]) => [v, k]));
  return sheet.sections.flatMap((section) =>
    section.entries.map((e) => {
      const m = /^(\d+)\.\s*(.+)$/.exec(e.label);
      if (!m) throw new Error(`Not "<number>. <name>": ${e.label}`);
      const parts = e.answer ?? [];
      const tags = parts.find((x) => x.tags)?.tags ?? [];
      const texts = parts.filter((x) => typeof x.text === "string").map((x) => x.text);
      const born = texts.find((t) => t.startsWith("Born "));
      return {
        club: section.title,
        number: Number(m[1]),
        name: m[2],
        position: tags.find((t) => POSITIONS.includes(t)) ?? null,
        country: texts.find((t) => t !== born) ?? null,
        born: born ? bornIso(born) : null,
        list: lists[tags.find((t) => t in lists)] ?? null,
        alt: e.alt ?? []
      };
    })
  );
}
