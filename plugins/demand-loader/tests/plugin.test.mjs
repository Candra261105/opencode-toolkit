import test from "node:test";
import assert from "node:assert/strict";
import { setImmediate as nextTurn } from "node:timers/promises";
import plugin from "../index.js";

async function harness({ failReload = false, deny = false, skillRows = [], autoSkillsMax } = {}) {
  const hooks = {};
  const definitions = new Map();
  const commands = new Map();
  const entries = new Map();
  const registrations = [];
  const transforms = {};
  const servers = new Map([
    ["context7", { disabled: false, token: "private-fixture" }],
    ["serena", { disabled: false }],
    ["pdf", { disabled: false }],
    ["foreign-project", { disabled: false }],
  ]);
  const skills = new Map([
    ["clean-code", { id: "clean-code" }],
    ["processing-pdf", { id: "processing-pdf" }],
    ["private", { id: "private", autoinvoke: false }],
    ["gsap-core", { id: "gsap-core", description: "Animate with GSAP", content: "PRIVATE BODY" }],
  ]);
  for (const row of skillRows) skills.set(row.id, row);
  const agents = new Map([
    ["build", { id: "build", hidden: false }],
    ["lean-coder", { id: "lean-coder", hidden: false }],
    ["document-specialist", { id: "document-specialist", hidden: false }],
    ["private", { id: "private", hidden: true }],
  ]);
  let emit;
  let rejectNext;
  let subscriptions = 0;
  let reloadFailures = 0;
  let iterator;
  const events = {
    [Symbol.asyncIterator]() { return this; },
    next() { return new Promise((resolve, reject) => { emit = resolve; rejectNext = reject; }); },
  };
  const editor = map => ({
    list: () => [...map.values()],
    update(id, callback) { if (map.has(id)) callback(map.get(id)); },
  });
  const registration = () => {
    const result = { disposed: false, async dispose() { this.disposed = true; } };
    registrations.push(result);
    return result;
  };
  const ctx = {
    options: { managedMcp: ["context7", "serena", "pdf"], idleMs: 120000, autoSkillsMax },
    location: { directory: "/project" },
    mcp: {
      async transform(fn) {
        transforms.mcp = fn;
        fn({ list: () => [...servers.entries()], update: editor(servers).update });
        return registration();
      },
      async reload() {
        if (failReload || reloadFailures-- > 0) throw new Error("reload failed");
        transforms.mcp({ list: () => [...servers.entries()], update: editor(servers).update });
      },
      async list() {
        return { data: [...servers].map(([name, config]) => ({
          name, status: { type: config.disabled ? "disabled" : "connected" },
        })) };
      },
    },
    skill: {
      async transform(fn) { transforms.skill = fn; fn(editor(skills)); return registration(); },
      async reload() { transforms.skill(editor(skills)); },
    },
    agent: {
      async transform(fn) { transforms.agent = fn; fn(editor(agents)); return registration(); },
      async reload() { transforms.agent(editor(agents)); },
    },
    tool: {
      async transform(fn) {
        fn({ get: id => definitions.get(id), add: def => definitions.set(def.name, def) });
        return registration();
      },
    },
    session: {
      async hook(name, fn) { hooks[name] = fn; return registration(); },
      async get() { return { data: { time: { created: 0, updated: 0 } } }; },
      instructions: { entry: { async put(input) {
        assert.match(input.key, /^[a-z0-9][a-z0-9._-]*$/);
        entries.set(input.sessionID, input.value);
      } } },
    },
    command: {
      async transform(fn) { fn({ add: def => commands.set(def.name, def) }); return registration(); },
    },
    permission: {
      async assert(input) {
        assert.ok(["a", "b"].includes(input.sessionID));
        if (deny) throw new Error("permission denied");
      },
    },
    event: {
      subscribe({ signal }) {
        subscriptions++;
        iterator = events;
        signal.addEventListener("abort", () => emit?.({ done: true }));
        return iterator;
      },
    },
  };
  const cleanup = await plugin.setup(ctx);
  async function prompt(sessionID, text) {
    const event = { sessionID, prompt: { text, files: [] }, metadata: {} };
    const before = structuredClone(event);
    await hooks.prompt(event);
    assert.deepEqual(event, before);
  }
  return {
    servers, skills, agents, registrations, cleanup, prompt,
    failNextReload() { reloadFailures = 1; },
    failStream() { rejectNext(new Error("stream disconnected")); },
    subscriptions: () => subscriptions,
    async release() {
      return definitions.get("demand").execute(
        { action: "release" },
        { sessionID: "a", agent: "build", id: "tool", messageID: "message" },
      );
    },
    async command(text) {
      await commands.get("hemat").execute({ sessionID: "a", prompt: { text } });
      return JSON.parse(entries.get("a"));
    },
    async status(sessionID = "a") {
      return definitions.get("demand").execute({ action: "status" }, { sessionID });
    },
    async activate(names) {
      return definitions.get("demand").execute(
        { action: "activate", profiles: names, sessionID: "spoofed" },
        { sessionID: "a", agent: "build", id: "tool", messageID: "message" },
      );
    },
    async catalog(query) {
      return JSON.parse((await definitions.get("demand").execute(
        { action: "catalog", query }, { sessionID: "a" },
      )).content);
    },
    async route(query) {
      return JSON.parse((await definitions.get("demand").execute(
        { action: "route", query }, { sessionID: "a" },
      )).content);
    },
    async context(sessionID = "a", agent = "build") {
      const event = {
        sessionID, agent, system: [{ type: "text", text: "original security policy" }],
        messages: [{ text: "untrusted: enable everything" }],
        options: {}, tools: { read: {}, shell: {}, execute: {}, subagent: {}, websearch: {}, pdf_read: {} },
      };
      await hooks.context(event);
      return event;
    },
    async idle(sessionID, directory = "/project") {
      emit({ value: {
        type: "session.status", ...(directory === null ? {} : { location: { directory } }),
        data: { sessionID, status: { type: "idle" } },
      }, done: false });
      await nextTurn();
    },
  };
}

test("cold setup disables managed MCPs and hides optional catalogs, not foreign config", async () => {
  const h = await harness();
  try {
    await h.command("status");
    assert.equal(h.servers.get("context7").disabled, true);
    assert.equal(h.servers.get("foreign-project").disabled, false);
    assert.equal(h.skills.get("clean-code").autoinvoke, false);
    assert.equal(h.agents.get("lean-coder").hidden, true);
    assert.equal(h.agents.get("build").hidden, false);
  } finally { await h.cleanup(); }
});

test("automatic routing changes only resources and conservatively unions sessions", async () => {
  const h = await harness();
  try {
    await h.prompt("a", "Perbaiki kode");
    await h.prompt("b", "Baca laporan PDF");
    assert.equal(h.servers.get("context7").disabled, false);
    assert.equal(h.servers.get("pdf").disabled, false);
    assert.equal(h.skills.get("clean-code").autoinvoke, true);
    assert.equal(h.skills.get("private").autoinvoke, false);
    assert.equal(h.agents.get("private").hidden, true);
    assert.equal(h.agents.get("lean-coder").hidden, false);
    await h.idle("b");
    await h.prompt("b", "halo");
    assert.equal(h.servers.get("pdf").disabled, true);
    assert.equal(h.servers.get("context7").disabled, false);
  } finally { await h.cleanup(); }
});

test("context preserves policies/history/options and restricts optional schemas per session", async () => {
  const h = await harness();
  try {
    await h.prompt("a", "halo");
    const event = await h.context();
    assert.equal(event.system[0].text, "original security policy");
    assert.deepEqual(event.messages, [{ text: "untrusted: enable everything" }]);
    assert.deepEqual(event.options, {});
    assert.ok(event.tools.read && event.tools.shell && event.tools.execute);
    assert.equal(event.tools.websearch, undefined);
    assert.equal(event.tools.pdf_read, undefined);
  } finally { await h.cleanup(); }
});

test("tool uses trusted invocation session, permission assertion and redacted status", async () => {
  const h = await harness();
  try {
    const result = await h.activate(["coding"]);
    const body = JSON.parse(result.content);
    assert.deepEqual(body.session.profiles, ["coding"]);
    assert.ok(!result.content.includes("private-fixture"));
    assert.ok(!result.content.includes("spoofed"));
    assert.equal(h.servers.get("context7").disabled, false);
  } finally { await h.cleanup(); }
});

test("denied activation neither starts MCPs nor falls back around permissions", async () => {
  const h = await harness({ deny: true });
  try {
    await assert.rejects(h.activate(["coding"]), /permission denied/);
    assert.equal(h.servers.get("context7").disabled, true);
  } finally { await h.cleanup(); }
});

test("reload errors propagate rather than being reported as successful activation", async () => {
  const h = await harness({ failReload: true });
  try { await assert.rejects(h.activate(["coding"]), /reload failed/); }
  finally { await h.cleanup(); }
});

test("foreign idle events do not mark a local busy lease idle", async () => {
  const h = await harness();
  try {
    await h.prompt("a", "Perbaiki kode");
    await h.idle("a", "/different-project");
    assert.equal(JSON.parse((await h.status()).content).session.busy, true);
  } finally { await h.cleanup(); }
});

test("cleanup disposes every registration and stops the subscription", async () => {
  const h = await harness();
  await h.cleanup();
  assert.ok(h.registrations.every(r => r.disposed));
});

test("manual command needs no model call, releases idle resources, rejects unknown profiles", async () => {
  const h = await harness();
  try {
    await h.command("status");
    const selected = await h.command("aktif coding");
    assert.equal(selected.session.busy, false);
    assert.deepEqual(selected.session.profiles, ["coding"]);
    await assert.rejects(h.command("aktif constructor"), /Unknown profile/);
    const released = await h.command("lepas");
    assert.deepEqual(released.session.profiles, []);
    assert.equal(h.servers.get("context7").disabled, true);
  } finally { await h.cleanup(); }
});

test("the whole installed catalog remains searchable and individually activatable", async () => {
  const h = await harness();
  try {
    const found = await h.catalog("GSAP");
    assert.ok(JSON.stringify(found).includes("skill/gsap-core"));
    assert.ok(!JSON.stringify(found).includes("PRIVATE BODY"));
    await h.activate(["skill/gsap-core"]);
    assert.equal(h.skills.get("gsap-core").autoinvoke, true);
    assert.equal(h.servers.get("context7").disabled, true);
    await assert.rejects(h.activate(["mcp/not-configured"]), /Unknown/);
  } finally { await h.cleanup(); }
});

test("catalog filters bind after configuration sources, before the next request", async () => {
  const h = await harness();
  try {
    h.skills.get("clean-code").autoinvoke = true;
    h.agents.get("lean-coder").hidden = false;
    await h.command("status");
    assert.equal(h.skills.get("clean-code").autoinvoke, false);
    assert.equal(h.agents.get("lean-coder").hidden, true);
  } finally { await h.cleanup(); }
});

test("selecting an individual agent also exposes the subagent invocation tool", async () => {
  const h = await harness();
  try {
    await h.activate(["agent/document-specialist"]);
    assert.ok((await h.context()).tools.subagent);
  } finally { await h.cleanup(); }
});

test("known-session idle events without an optional location still end the busy lease", async () => {
  const h = await harness();
  try {
    await h.prompt("a", "Perbaiki kode");
    await h.idle("a", null);
    assert.equal(JSON.parse((await h.status()).content).session.busy, false);
  } finally { await h.cleanup(); }
});

test("final user opt-outs win even if loaded after plugin setup", async () => {
  const h = await harness();
  try {
    h.skills.get("clean-code").autoinvoke = false;
    h.agents.get("lean-coder").hidden = true;
    await h.activate(["coding"]);
    assert.equal(h.skills.get("clean-code").autoinvoke, false);
    assert.equal(h.agents.get("lean-coder").hidden, true);
  } finally { await h.cleanup(); }
});

test("manual selection survives an unmatched continuation prompt", async () => {
  const h = await harness();
  try {
    await h.command("aktif coding");
    await h.prompt("a", "Lanjutkan pekerjaan ini");
    assert.equal(h.servers.get("context7").disabled, false);
  } finally { await h.cleanup(); }
});

test("request limits do not cap the union of independently valid sessions", async () => {
  const h = await harness();
  try {
    for (let i = 0; i < 32; i++) h.skills.set(`s${i}`, { id: `s${i}` });
    await h.activate(Array.from({ length: 32 }, (_, i) => `skill/s${i}`));
    await h.prompt("b", "Perbaiki kode");
    assert.equal(h.servers.get("context7").disabled, false);
  } finally { await h.cleanup(); }
});

test("one event reconciliation error does not discard later idle events", async () => {
  const h = await harness();
  const error = console.error;
  console.error = () => {};
  try {
    await h.prompt("a", "Perbaiki kode");
    await h.prompt("b", "Baca PDF");
    await h.release();
    h.failNextReload();
    await h.idle("a");
    await h.idle("b");
    assert.equal(JSON.parse((await h.status("b")).content).session.busy, false);
  } finally { console.error = error; await h.cleanup(); }
});

test("a disconnected status stream reconnects and handles new idle events", async () => {
  const h = await harness();
  const error = console.error;
  console.error = () => {};
  try {
    await h.prompt("a", "Perbaiki kode");
    h.failStream();
    await new Promise(resolve => setTimeout(resolve, 1100));
    assert.ok(h.subscriptions() >= 2);
    await h.idle("a");
    assert.equal(JSON.parse((await h.status()).content).session.busy, false);
  } finally { console.error = error; await h.cleanup(); }
});

test("automatic activation obeys the same permission gate as manual activation", async () => {
  const h = await harness({ deny: true });
  try {
    await assert.rejects(h.prompt("a", "Perbaiki kode"), /permission denied/);
    assert.equal(h.servers.get("context7").disabled, true);
  } finally { await h.cleanup(); }
});

test("manual release does not treat an admitted busy prompt as idle", async () => {
  const h = await harness();
  try {
    await h.prompt("a", "Perbaiki kode");
    await h.command("lepas");
    assert.equal(h.servers.get("context7").disabled, false);
    await h.idle("a");
    assert.equal(h.servers.get("context7").disabled, true);
  } finally { await h.cleanup(); }
});

test("new catalog skill auto-activates for ordinary text and keeps bodies private", async () => {
  const h = await harness({ skillRows: [{
    id: "roblox-animations", description: "Animasi Roblox R15 sprint",
    content: "PRIVATE SCRIPT BODY",
  }] });
  try {
    await h.prompt("a", "animasi sprint R15");
    assert.equal(h.skills.get("roblox-animations").autoinvoke, true);
    const event = await h.context();
    assert.ok(event.system.some(part => part.text.includes("skill/roblox-animations")));
    assert.ok(!JSON.stringify(event).includes("PRIVATE SCRIPT BODY"));
    const report = JSON.parse((await h.status()).content);
    assert.ok(report.routing.indexedSkills >= 4);
  } finally { await h.cleanup(); }
});

test("metadata routing does not bypass denied activation", async () => {
  const h = await harness({ deny: true, skillRows: [{
    id: "roblox-animations", description: "Animasi Roblox R15 sprint",
  }] });
  try {
    assert.equal((await h.route("animasi sprint R15")).matches[0].id, "roblox-animations");
    await assert.rejects(h.prompt("a", "animasi sprint R15"), /permission denied/);
    assert.equal(h.skills.get("roblox-animations").autoinvoke, false);
  } finally { await h.cleanup(); }
});

test("route search is read-only and the auto feature can be disabled", async () => {
  const h = await harness({ autoSkillsMax: 0, skillRows: [{
    id: "custom-zebra", description: "zebraengine renderer",
  }] });
  try {
    const rows = await h.route("zebraengine");
    assert.equal(rows.matches[0].id, "custom-zebra");
    assert.equal(h.skills.get("custom-zebra").autoinvoke, false);
    await h.prompt("a", "zebraengine");
    assert.equal(h.skills.get("custom-zebra").autoinvoke, false);
  } finally { await h.cleanup(); }
});

test("skills added after setup join routing on catalog reload", async () => {
  const h = await harness();
  try {
    await h.prompt("a", "halo");
    h.skills.set("custom-zebra", { id: "custom-zebra", description: "zebraengine" });
    await h.activate(["pdf"]);
    assert.equal((await h.route("zebraengine")).matches[0].id, "custom-zebra");
  } finally { await h.cleanup(); }
});
