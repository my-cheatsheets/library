// Adds dates of birth to a season's players.json, from Fantasy Premier League's data.
//   node born.mjs --season 2026-27 [--fpl <bootstrap-static.json>] [--data <folder>]
// Without --fpl it fetches the data from FPL_URL. Its squad numbers were empty in 2026,
// so it matches players by club and name.
// Exit codes: 0 written, every match sure or settled; 1 nothing written, as there's a
// problem, such as a club it can't map; 2 written, with matches to check.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { fold, words } from "./match.mjs";

export const FPL_URL = "https://fantasy.premierleague.com/api/bootstrap-static/";

/** Fantasy Premier League's short club names that differ from the Premier League's. Add any new ones. */
export const FPL_CLUBS = {
  Bournemouth: "AFC Bournemouth",
  Brighton: "Brighton & Hove Albion",
  Coventry: "Coventry City",
  Hull: "Hull City",
  Ipswich: "Ipswich Town",
  Leeds: "Leeds United",
  Leicester: "Leicester City",
  Luton: "Luton Town",
  "Man City": "Manchester City",
  "Man Utd": "Manchester United",
  Newcastle: "Newcastle United",
  Norwich: "Norwich City",
  "Nott'm Forest": "Nottingham Forest",
  "Sheffield Utd": "Sheffield United",
  Spurs: "Tottenham Hotspur",
  "West Brom": "West Bromwich Albion",
  "West Ham": "West Ham United",
  Wolves: "Wolverhampton Wanderers"
};

/** Maps each FPL team id to our club name. `missing` lists our clubs with no team. */
export function clubMap(teams, clubs) {
  const map = {};
  for (const t of teams) {
    const name = FPL_CLUBS[t.name] ?? t.name;
    if (clubs.includes(name)) map[t.id] = name;
  }
  const mapped = Object.values(map);
  return { map, missing: clubs.filter((c) => !mapped.includes(c)) };
}

const fullName = (e) => `${e.first_name} ${e.second_name}`;
const namesOf = (e) => [e.known_name, fullName(e), e.web_name].filter(Boolean);

/**
 * Matches every player to FPL's players at his club. Each result has a status:
 * sure (every word of his name is in one of its names), weak (surname and first
 * initial only, taken but to check), override, rejected, ambiguous, none or no date.
 */
export function matchBorn(players, fpl, overrides = {}) {
  const clubs = Object.keys(players.clubs);
  const { map, missing } = clubMap(fpl.teams, clubs);
  const problems = missing.map((c) => `No Fantasy Premier League team for ${c}: add its FPL name to FPL_CLUBS in born.mjs.`);
  const settled = overrides.bornMatch ?? {};
  const rejected = new Set(overrides.bornNoMatch ?? []);
  const used = new Set();
  const results = [];
  const picked = new Map();
  for (const club of clubs) {
    const pool = fpl.elements.filter((e) => map[e.team] === club);
    for (const p of players.clubs[club].players) {
      const key = `${club}|${p.name}`;
      const result = { club, number: p.number, name: p.name, born: null, candidates: [] };
      results.push(result);
      let hits;
      if (rejected.has(key)) {
        used.add(key);
        result.status = "rejected";
        continue;
      } else if (key in settled) {
        used.add(key);
        hits = pool.filter((e) => fold(fullName(e)) === fold(settled[key]));
        if (hits.length !== 1) {
          problems.push(`${key}: no "${settled[key]}" at ${club} in Fantasy Premier League. Fix or remove it in overrides.bornMatch.`);
          continue;
        }
        result.status = "override";
      } else {
        const w = words(p.name);
        hits = pool.filter((e) => namesOf(e).some((n) => w.every((x) => words(n).includes(x))));
        result.status = "sure";
        if (!hits.length && w.length > 1) {
          hits = pool.filter((e) => {
            const f = words(fullName(e));
            return f.includes(w.at(-1)) && f[0]?.[0] === w[0][0];
          });
          result.status = "weak";
        }
        if (hits.length !== 1) {
          result.status = hits.length ? "ambiguous" : "none";
          result.candidates = hits.map(fullName);
          continue;
        }
      }
      const [e] = hits;
      result.candidates = [fullName(e)];
      picked.set(e, [...(picked.get(e) ?? []), result]);
      if (e.birth_date) result.born = e.birth_date;
      else result.status = "no date";
    }
  }
  const twice = [...picked].filter(([, r]) => r.length > 1).map(([e, r]) => `${r[0].club}: ${fullName(e)} ← ${r.map((x) => x.name).join(", ")}`);
  const unused = [...Object.keys(settled), ...rejected].filter((k) => !used.has(k));
  return { results, problems, twice, unused };
}

/** The season's players with `born` set from the results, after the country (or position). */
export function withBorn(players, { results }) {
  const born = new Map(results.map((r) => [`${r.club}|${r.number}`, r.born]));
  const clubs = {};
  for (const [club, c] of Object.entries(players.clubs)) {
    clubs[club] = {
      ...c,
      players: c.players.map((p) => {
        const after = "country" in p ? "country" : "position";
        const out = {};
        for (const [k, v] of Object.entries(p)) {
          if (k === "born") continue;
          out[k] = v;
          if (k === after) out.born = born.get(`${club}|${p.number}`) ?? null;
        }
        return out;
      })
    };
  }
  return { ...players, clubs };
}

function printReport(r) {
  const by = (s) => r.results.filter((x) => x.status === s);
  const dated = r.results.filter((x) => x.born).length;
  console.log(`${dated} of ${r.results.length} players have a date of birth.`);
  const list = (title, items) => {
    if (items.length) console.log(`\n${title} (${items.length}):\n${items.map((x) => `  ${x}`).join("\n")}`);
  };
  list("TO CHECK: weak matches, taken. Add each to overrides.bornMatch if right, or overrides.bornNoMatch if not", by("weak").map((x) => `${x.club}|${x.name} → ${x.candidates[0]}`));
  list("TO CHECK: more than one candidate, so no date. Choose in overrides.bornMatch", by("ambiguous").map((x) => `${x.club}|${x.name} → ${x.candidates.join(" / ")}`));
  list("TO CHECK: one of its players matched to two on the sheet", r.twice);
  list("Not in Fantasy Premier League, so no date", by("none").map((x) => `${x.club}: ${x.number}. ${x.name}`));
  list("In Fantasy Premier League with no date of birth", by("no date").map((x) => `${x.club}: ${x.number}. ${x.name}`));
  list("Overrides not used: tidy them up", r.unused);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { values } = parseArgs({ options: { season: { type: "string" }, fpl: { type: "string" }, data: { type: "string" } } });
  if (!values.season) {
    console.error("Usage: node born.mjs --season 2026-27 [--fpl <bootstrap-static.json>] [--data <folder>]");
    process.exit(1);
  }
  const data = values.data ?? fileURLToPath(new URL("../data", import.meta.url));
  const playersFile = join(data, values.season, "players.json");
  const overridesFile = join(data, "overrides.json");
  try {
    const players = JSON.parse(readFileSync(playersFile, "utf8"));
    let overrides = {};
    try {
      overrides = JSON.parse(readFileSync(overridesFile, "utf8"));
    } catch (e) {
      if (e.code !== "ENOENT") throw e;
    }
    let fpl;
    if (values.fpl) fpl = JSON.parse(readFileSync(values.fpl, "utf8"));
    else {
      const res = await fetch(FPL_URL);
      if (!res.ok) throw new Error(`Couldn't fetch ${FPL_URL}: HTTP ${res.status}`);
      fpl = await res.json();
    }
    const r = matchBorn(players, fpl, overrides);
    if (r.problems.length) throw new Error(`Nothing written:\n  ${r.problems.join("\n  ")}`);
    printReport(r);
    writeFileSync(playersFile, `${JSON.stringify(withBorn(players, r), null, 2)}\n`);
    console.log(`\nWrote the dates of birth to ${playersFile}`);
    const toCheck = r.results.some((x) => x.status === "weak" || x.status === "ambiguous") || r.twice.length;
    process.exit(toCheck ? 2 : 0);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
