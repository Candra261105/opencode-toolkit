import test from "node:test";
import assert from "node:assert/strict";
import {chooseProfiles,capabilities} from "../profiles.js";
test("Bob CLI ringan, MCP hanya saat iterasi",()=>{
  for(const q of ["buat dudukan HP untuk dicetak","buat model 3D dengan Bob","buatkan model GLB","ekspor FBX dengan Bob"]) {
    assert.deepEqual(chooseProfiles(q),["bob"]);
  }
  assert.deepEqual(capabilities(chooseProfiles("edit model Bob berulang")).mcp,["bob"]);
  assert.deepEqual(capabilities(chooseProfiles("ubah Bob tanpa MCP")).mcp,[]);
  assert.deepEqual(chooseProfiles("buat model 3d Sculta"),["threeD"]);
  assert.deepEqual(chooseProfiles("jangan gunakan MCP Bob"),[]);
});
