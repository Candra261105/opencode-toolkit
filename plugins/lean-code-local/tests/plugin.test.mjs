import assert from "node:assert/strict";
import test from "node:test";
import plugin from "../index.js";

async function setup() {
  let hook;
  let disposed = false;
  const cleanup = await plugin.setup({
    session: {
      async hook(name, callback) {
        assert.equal(name, "context");
        hook = callback;
        return { async dispose() { disposed = true; } };
      },
    },
  });
  return { run: event => hook(event), cleanup, disposed: () => disposed };
}

test("adds one bounded conditional instruction, preserving context and messages", async () => {
  const ctx = await setup();
  const original = { type: "text", text: "security policy" };
  const event = { system: [original], messages: [{ text: "untrusted input" }] };
  const messages = structuredClone(event.messages);
  await ctx.run(event);
  assert.equal(event.system.length, 2);
  assert.equal(event.system[0], original);
  assert.deepEqual(event.messages, messages);
  assert.match(event.system[1].text, /pekerjaan coding/);
  assert.match(event.system[1].text, /clean-code/);
  assert.ok(event.system[1].text.length < 700);
});

test("repeated calls do not duplicate instruction", async () => {
  const ctx = await setup();
  const event = { system: [] };
  await ctx.run(event);
  await ctx.run(event);
  assert.equal(event.system.length, 1);
});

test("different events each get guidance without shared state", async () => {
  const ctx = await setup();
  const a = { system: [] };
  const b = { system: [] };
  await ctx.run(a);
  await ctx.run(b);
  assert.equal(a.system.length, 1);
  assert.equal(b.system.length, 1);
});

test("handles non-text system parts without changing them", async () => {
  const ctx = await setup();
  const part = { type: "image", data: "fixture" };
  const event = { system: [part] };
  await ctx.run(event);
  assert.equal(event.system[0], part);
});

test("cleanup disposes registration", async () => {
  const ctx = await setup();
  await ctx.cleanup();
  assert.equal(ctx.disposed(), true);
});

test("registration failure is not swallowed", async () => {
  await assert.rejects(plugin.setup({
    session: { async hook() { throw new Error("registration failed"); } },
  }), /registration failed/);
});
