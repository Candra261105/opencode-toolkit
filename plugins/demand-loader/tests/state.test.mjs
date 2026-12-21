import test from "node:test";
import assert from "node:assert/strict";
import { chooseProfiles, profiles, capabilities } from "../profiles.js";
import { createState } from "../state.js";

test("ordinary chat, explanation and negation do not start MCPs", () => {
  for (const text of ["halo", "Apa itu PDF?", "Jangan jalankan browser", ""]) {
    assert.deepEqual(chooseProfiles(text), []);
  }
});

test("requested work selects small profiles, not the entire collection", () => {
  assert.deepEqual(chooseProfiles("Perbaiki bug kode Python"), ["coding", "debug"]);
  assert.deepEqual(chooseProfiles("Baca laporan.pdf"), ["pdf"]);
  assert.deepEqual(chooseProfiles("Buat model dengan Bob"), ["bob"]);
  assert.deepEqual(capabilities(["bob"]).mcp, []);
  assert.deepEqual(chooseProfiles("Ambil screenshot dengan Playwright"), ["browser"]);
  assert.deepEqual(chooseProfiles("Buat gambar poster"), ["image"]);
  assert.ok(capabilities(["image"]).tools.includes("generate_image"));
  assert.ok(capabilities(["video"]).tools.includes("generate_video"));
  assert.deepEqual(chooseProfiles("Buat film motion graphics dengan Cinetic"), ["motion"]);
  const motion = capabilities(["motion"]);
  assert.deepEqual(motion.mcp, []);
  assert.ok(motion.skills.includes("motion-video-studio"));
  assert.ok(motion.skills.includes("cinetic-studio"));
  assert.ok(motion.skills.includes("openmotion-director"));
  assert.ok(motion.agents.includes("motion-video-director"));
  assert.ok(motion.tools.includes("generate_video"));
  assert.deepEqual(chooseProfiles("Jelaskan apa itu Cinetic"), []);
  const trading = chooseProfiles("Uji backtest strategi SMC order block EURUSD dengan biaya");
  assert.ok(trading.includes("trading"));
  assert.deepEqual(capabilities(["trading"]).mcp, []);
  assert.ok(capabilities(["trading"]).skills.includes("smc-price-action"));
  assert.ok(capabilities(["trading"]).skills.includes("quant-backtest"));
});

test("profile capabilities have no arbitrary commands or broken servers", () => {
  for (const profile of Object.values(profiles)) {
    assert.deepEqual(Object.keys(profile).sort(), ["agents", "mcp", "skills", "tools"]);
    assert.ok(!profile.mcp.includes("tradingview"));
    assert.ok(!profile.mcp.includes("video-analyzer"));
  }
});

test("unknown and prototype names are rejected before mutating state", () => {
  const state = createState();
  for (const name of ["unknown", "__proto__", "constructor"]) {
    assert.throws(() => state.request("a", [name]), /Unknown profile/);
  }
  assert.deepEqual(state.union(), []);
});

test("two overlapping sessions hold the union until individually released", () => {
  let now = 0;
  const state = createState({ now: () => now, idleMs: 10 });
  state.request("a", ["coding"]);
  state.request("b", ["pdf"]);
  state.idle("a");
  now = 11;
  state.sweep();
  assert.deepEqual(state.union(), ["pdf"]);
  assert.equal(state.view("b").busy, true);
});

test("busy and retrying sessions never expire", () => {
  let now = 0;
  const state = createState({ now: () => now, idleMs: 10 });
  state.request("a", ["coding"]);
  now = 1000;
  state.sweep();
  assert.deepEqual(state.union(), ["coding"]);
  state.idle("a");
  state.busy("a");
  now = 2000;
  state.sweep();
  assert.deepEqual(state.union(), ["coding"]);
});

test("steering a busy session adds resources; a new idle turn replaces them", () => {
  const state = createState();
  state.request("a", ["coding"]);
  state.request("a", ["pdf"]);
  assert.deepEqual(state.view("a").profiles, ["coding", "pdf"]);
  state.idle("a");
  state.request("a", ["browser"]);
  assert.deepEqual(state.view("a").profiles, ["browser"]);
});

test("release is deferred until idle rather than disconnecting in-flight work", () => {
  const state = createState();
  state.request("a", ["coding"]);
  state.release("a");
  assert.deepEqual(state.union(), ["coding"]);
  state.idle("a");
  assert.deepEqual(state.union(), []);
});

test("explicit hold survives idle expiry but not manual release", () => {
  let now = 0;
  const state = createState({ now: () => now, idleMs: 10 });
  state.request("a", ["exchange"], { hold: true });
  state.idle("a");
  now = 100;
  state.sweep();
  assert.deepEqual(state.union(), ["exchange"]);
  state.release("a");
  assert.deepEqual(state.union(), []);
});

test("state is bounded and does not evict someone else's active work", () => {
  const state = createState({ maxSessions: 1 });
  state.request("a", ["coding"]);
  assert.throws(() => state.request("b", ["pdf"]), /capacity/);
  assert.deepEqual(state.union(), ["coding"]);
});

test("views cannot mutate leases and unrelated status events are ignored", () => {
  const state = createState();
  state.busy("foreign");
  state.idle("foreign");
  state.request("a", ["coding"]);
  state.view("a").profiles.push("pdf");
  assert.deepEqual(state.union(), ["coding"]);
});
