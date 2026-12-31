import test from "node:test";
import assert from "node:assert/strict";
import { buildIndex, rankSkills } from "../skill-router.js";

const fixtures = [
  { id: "roblox-animations", description: "Cari animasi Roblox NAAG Studio untuk rig R6 R15 sprint creature." },
  { id: "intelfy-vfx", description: "Cari efek visual Roblox native3D particle flipbook." },
  { id: "roblox-gameplay", description: "Analisis gameplay tuning progresi Roblox CSV ekonomi." },
  { id: "gsap-core", description: "GSAP React web animation timeline." },
  { id: "processing-pdf", description: "Read extract PDF document." },
  ...Array.from({ length: 30 }, (_, i) => ({
    id: `unrelated-${i}`, description: "separate capability",
  })),
];
const index = buildIndex(fixtures);

test("Indonesian animation and rig select Roblox without slash commands", () => {
  assert.equal(rankSkills(index, "cari animasi sprint R15")[0].id, "roblox-animations");
});
test("Indonesian VFX query selects intelfy", () => {
  assert.equal(rankSkills(index, "cari efek pukulan es")[0].id, "intelfy-vfx");
});
test("progression query selects gameplay", () => {
  assert.equal(rankSkills(index, "bantu perbaiki progresi game saya")[0].id, "roblox-gameplay");
});
test("web motion excludes Roblox-only candidates", () => {
  const rows = rankSkills(index, "buat animasi website React GSAP");
  assert.equal(rows[0].id, "gsap-core");
  assert.ok(!rows.some(row => row.id.startsWith("roblox-")));
});
test("PDF and greetings do not select unrelated capabilities", () => {
  assert.equal(rankSkills(index, "baca PDF")[0].id, "processing-pdf");
  assert.deepEqual(rankSkills(index, "halo terima kasih"), []);
});
test("skill bodies never enter the searchable index", () => {
  const bodyOnly = buildIndex([{ id: "minimal", description: "", content: "secretcanary" }]);
  assert.deepEqual(rankSkills(bodyOnly, "secretcanary", { minScore: 0.01 }), []);
  assert.ok(!JSON.stringify(bodyOnly).includes("secretcanary"));
});
test("explicitly disabled skills and agents are not auto candidates", () => {
  const filtered = buildIndex([
    { id: "disabled-pdf", description: "PDF", autoinvoke: false },
    { id: "agent-pdf", kind: "agents", description: "PDF" },
  ]);
  assert.equal(filtered.docs.length, 0);
});
test("new metadata works without hand-registering a profile", () => {
  const dynamic = buildIndex([...fixtures, { id: "custom-zebra", description: "zebraengine" }]);
  assert.equal(rankSkills(dynamic, "custom zebraengine")[0].id, "custom-zebra");
});
test("candidate count is bounded and stable", () => {
  const repeated = buildIndex(Array.from({ length: 20 }, (_, i) => ({
    id: `gsap-${i}`, description: "GSAP",
  })));
  assert.equal(rankSkills(repeated, "GSAP", { limit: 3, minScore: 0.1 }).length, 3);
  assert.deepEqual(rankSkills(index, "R15 sprint"), rankSkills(index, "R15 sprint"));
  assert.throws(() => rankSkills(index, "x", { limit: 100 }));
});
