import { test } from "node:test";
import assert from "node:assert/strict";
import { firstYear, infobox, listOf, memberRoles, norm, readBandPage, textOf, tidyRoles, titleBase } from "./wiki.mjs";

const PAGE = `{{Short description|American rock band}}
{{Infobox musical artist
| name = Example
| origin = [[Poway, California]], U.S.
| genre = {{hlist|[[Pop-punk]]<ref>A source</ref>|[[Punk rock|punk]]|[[skate punk]] (early)}}
| years_active = 1992–2005, 2009–present
| members = {{flatlist|
* [[Mark Hoppus]]
* Tom DeLonge
}}
| past_members = [[Scott Raynor]]<br />Matt Skiba
}}
'''Example''' is a band.

== Members ==
=== Current members ===
* [[Mark Hoppus]] – vocals, bass (1992–2005, 2009–present) ; keyboards (2003)
* Tom DeLonge – guitars, vocals<ref>x</ref>
=== Former members ===
* [[Scott Raynor]] – drums (1992–1998)

== Discography ==
* ''Cheshire Cat'' (1995)
`;

test("norm and titleBase", () => {
  assert.equal(norm("Mötley Crüe"), "motleycrue");
  assert.equal(norm("Heaven’s Basement"), norm("Heaven's Basement"));
  assert.equal(titleBase("Down (band)"), "Down");
});

test("reads the infobox", () => {
  const box = infobox(PAGE);
  assert.equal(textOf(box.origin), "Poway, California, U.S.");
  assert.deepEqual(listOf(box.genre), ["Pop-punk", "punk", "skate punk"]);
  assert.equal(firstYear(box.years_active), 1992);
  assert.deepEqual(listOf(box.past_members), ["Scott Raynor", "Matt Skiba"]);
  assert.equal(infobox("no box here"), null);
});

test("reads plain comma lists", () => {
  assert.deepEqual(listOf("[[Heavy metal music|Heavy metal]], [[thrash metal]], [[Hardcore punk]]"), ["Heavy metal", "thrash metal", "Hardcore punk"]);
});

test("members get their roles, without years", () => {
  assert.deepEqual(memberRoles(PAGE).map((r) => [r.name, r.roles, r.group]), [
    ["Mark Hoppus", "vocals, bass, keyboards", "Current members"],
    ["Tom DeLonge", "guitars, vocals", "Current members"],
    ["Scott Raynor", "drums", "Former members"]
  ]);
  assert.equal(tidyRoles("drums, percussion (1998–2005, 2009–present; touring member 1998) ; occasional vocals (2003) , keyboards"), "drums, percussion, occasional vocals, keyboards");
});

test("readBandPage puts it together", () => {
  const p = readBandPage(PAGE);
  assert.deepEqual(p.members, [
    { name: "Mark Hoppus", roles: "vocals, bass, keyboards" },
    { name: "Tom DeLonge", roles: "guitars, vocals" }
  ]);
  assert.equal(p.formed, 1992);
  assert.equal(readBandPage("{{Infobox album}}"), null);
});
