import test from "node:test";
import assert from "node:assert/strict";
import {buildIndex,rankSkills} from "../skill-router.js";
const idx=buildIndex(["100x","100x-cook","100x-overnight","100x-status","100x-report","100x-solo","bug-hunter"].map(id=>({id})));
const ids=q=>rankSkills(idx,q).map(row=>row.id);
test("adaptive 100x keeps specialist and excludes heavy modes",()=>{
  assert.ok(ids("perbaiki bug login").includes("100x"));
  assert.deepEqual(ids("buat aplikasi overnight oats"),["100x"]);
  assert.deepEqual(ids("100x"),["100x"]);
  assert.deepEqual(ids("@100x-cook"),["100x-cook"]);
});
test("100x opt out and explanations",()=>{
  for(const q of ["apa itu bug","perbaiki bug tanpa 100x","jangan gunakan 100x-cook","status laporan"])
    assert.ok(!ids(q).some(id=>id.startsWith("100x")));
});
