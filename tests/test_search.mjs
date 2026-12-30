// The search box and the indexer have to read a Bible reference the same way. Each line of refs.json is a reference and the places it stands for;
// tests/test_refs.py checks the same file against scripts/refs.py.   Run: python scripts/pages.py && node --test tests/test_search.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";

const at = p => new URL(p, import.meta.url), lib = JSON.parse(fs.readFileSync(at("../site/library.json"), "utf8"));
const code = fs.readFileSync(at("../site/app.js"), "utf8").split("/* ---------- text matching ---------- */")[1].split("/* ---------- address bar ---------- */")[0];
const { parseQuery, refHit } = new Function("L", `let REF; ${code}; REF = refPattern(L.names); return { parseQuery, refHit };`)(lib);
const found = (query, place) => { const { refs, words } = parseQuery(query); return refs.length === 1 && !words.length && refHit({ r: [place] }, refs[0]) > 0; };

for (const [query, ...places] of JSON.parse(fs.readFileSync(at("refs.json"), "utf8"))) test(query, () => {
  for (const [b, c, v, end] of places) {
    assert.ok(found(query, [b, c, v, end]), "finds its own place");
    assert.ok(!found(query, [b === 1 ? 2 : 1, c, v, end]), "not another book");
    if (v > 1) assert.ok(!found(query, [b, c, v - 1, v - 1]), "not the verse before");
    if (v && end < 999) assert.ok(!found(query, [b, c, end + 1, end + 1]), "not the verse after");
  }
});
test("a verse in the second chapter of a longer passage", () => {
  const long = [[1, 3, 1, 999], [1, 4, 1, 12]], { refs } = parseQuery("Genesis 4:2");
  assert.ok(refHit({ r: long }, refs[0]) > 0);
});
test("a whole letter of one chapter", () => assert.ok(found("Jude", [65, 1, 3, 3]) && found("Jude 1", [65, 1, 20, 21])));
test("short names count before a number, and only there", () => {
  for (const [query, place] of [["Jn 3:16", [43, 3, 16, 16]], ["Mt 5", [40, 5, 3, 3]], ["Мт. 5:3", [40, 5, 3, 3]], ["Ів 3:16", [43, 3, 16, 16]], ["1 Ів. 4:8", [62, 4, 8, 8]], ["1 Кор 13", [46, 13, 1, 1]], ["Рим. 8:28", [45, 8, 28, 28]], ["Іс 53", [23, 53, 5, 5]]]) assert.ok(found(query, place), query);
  for (const query of ["як молитися", "як", "is", "суд", "song"]) assert.equal(parseQuery(query).refs.length, 0, query);
});
