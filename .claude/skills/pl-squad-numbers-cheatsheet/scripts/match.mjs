// Matches a club's players to its Premier League squad lists, by name.
// The lists give legal names, surname first, such as "Raya Martin, David",
// while the sheet uses the names players are known by, such as "David Raya".

/** Folds accents and a few letters so "Ødegaard" matches "Odegaard". */
export const fold = (s) =>
  s.normalize("NFD").replace(/\p{M}/gu, "").replace(/[øØ]/g, "o").replace(/[đĐ]/g, "d").replace(/[łŁ]/g, "l").replace(/ı/g, "i").replace(/æ/g, "ae").replace(/ß/g, "ss").toLowerCase();

export const words = (s) => fold(s).split(/[^a-z0-9']+/).filter(Boolean);

/** The listed players of one club, as { name, list, surname, forenames, all }. */
export function listed(lists) {
  return [
    ...lists.squad.map((name) => ({ name, list: "squad" })),
    ...lists.under21.map((name) => ({ name, list: "under21" }))
  ].map((p) => {
    const [surname, forenames = ""] = p.name.split(",").map((x) => x.trim());
    return { ...p, surname: words(surname), forenames: words(forenames), all: words(p.name) };
  });
}

/**
 * The candidates on the lists for one player's name, and how strong the match is:
 * - strong: the last name is in the listed surname and the first in the forenames
 * - all words: every word of the name is in the listed name, as for "Joao Pedro"
 * - surname only: the last name is in the listed surname
 * - single name: a player known by one name, found anywhere in the listed name
 */
export function candidates(name, people) {
  const w = words(name);
  const first = w[0];
  const last = w.at(-1);
  if (w.length === 1) return { strength: "single name", found: people.filter((p) => p.all.includes(first)) };
  let found = people.filter((p) => p.surname.includes(last) && p.forenames.includes(first));
  if (found.length) return { strength: "strong", found };
  found = people.filter((p) => w.every((x) => p.all.includes(x)));
  if (found.length) return { strength: "all words", found };
  return { strength: "surname only", found: people.filter((p) => p.surname.includes(last)) };
}

/**
 * Matches each of a club's players to its lists. `overrides` has
 * `match` ({ "Club|Name": "Listed, Name" }) and `noMatch` (["Club|Name"]).
 * Each result has `list` ("squad", "under21" or null) and a `status`:
 * - matched: one strong or all-words candidate
 * - override: chosen in overrides.match
 * - rejected: in overrides.noMatch, so not registered
 * - weak: one surname-only or single-name candidate, taken but to be checked by eye
 * - ambiguous: more than one candidate, so not registered until overrides.match chooses
 * - none: on neither list
 * Also returns the overrides used, and the listed players no one matched.
 */
export function matchClub(club, players, lists, overrides = {}) {
  const people = listed(lists);
  const byName = new Map(people.map((p) => [p.name, p]));
  const noMatch = new Set(overrides.noMatch ?? []);
  const used = new Set();
  const results = players.map((player) => {
    const key = `${club}|${player.name}`;
    const row = { club, name: player.name, number: player.number, list: null, listed: null, candidates: [] };
    if (noMatch.has(key)) {
      used.add(key);
      return { ...row, status: "rejected" };
    }
    const chosen = overrides.match?.[key];
    if (chosen && byName.has(chosen)) {
      used.add(key);
      return { ...row, status: "override", list: byName.get(chosen).list, listed: chosen };
    }
    const { strength, found } = candidates(player.name, people);
    const names = found.map((p) => `${p.name} (${p.list})`);
    if (found.length === 1) {
      const status = strength === "strong" || strength === "all words" ? "matched" : "weak";
      return { ...row, status, strength, list: found[0].list, listed: found[0].name, candidates: names };
    }
    if (found.length > 1) return { ...row, status: "ambiguous", strength, candidates: names };
    return { ...row, status: "none" };
  });
  const taken = new Map();
  for (const r of results) if (r.listed) taken.set(r.listed, [...(taken.get(r.listed) ?? []), r.name]);
  const twice = [...taken].filter(([, who]) => who.length > 1).map(([name, who]) => ({ club, listed: name, players: who }));
  const unmatched = people.filter((p) => !taken.has(p.name)).map((p) => ({ club, name: p.name, list: p.list }));
  return { results, used, twice, unmatched };
}
