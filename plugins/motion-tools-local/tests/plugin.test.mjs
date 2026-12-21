import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import plugin from "../index.js";

async function loadTools() {
  const defined = new Map();
  const registration = { disposed: false, async dispose() { this.disposed = true; } };
  const ctx = {
    tool: {
      async transform(fn) {
        fn({
          get: id => defined.get(id),
          add: definition => defined.set(definition.name, definition),
        });
        return registration;
      },
    },
  };
  const cleanup = await plugin.setup(ctx);
  return { defined, cleanup, registration };
}

async function callTool(definition, input) {
  const result = await definition.execute(input, { sessionID: "test" });
  return JSON.parse(result.content);
}

test("plugin registers two local tools and disposes cleanly", async () => {
  assert.equal(plugin.id, "motion-tools-local");
  const { defined, cleanup, registration } = await loadTools();
  assert.deepEqual([...defined.keys()].sort(), ["motion_preflight", "video_qa"]);
  assert.equal(defined.get("motion_preflight").options.codemode, false);
  await cleanup();
  assert.equal(registration.disposed, true);
});

test("motion_preflight reports read-only environment data", async () => {
  const { defined, cleanup } = await loadTools();
  try {
    const data = await callTool(defined.get("motion_preflight"), {});
    assert.ok(data.commands.ffmpeg);
    assert.ok(data.motion_venv);
    assert.ok(Array.isArray(data.warnings));
    assert.equal(typeof data.disk_free_gib, "number");
  } finally { await cleanup(); }
});

test("video_qa validates absolute paths and missing files", async () => {
  const { defined, cleanup } = await loadTools();
  try {
    const tool = defined.get("video_qa");
    assert.equal((await callTool(tool, { path: "relative.mp4" })).ok, false);
    const missing = await callTool(tool, { path: "/tmp/opencode/does-not-exist-video-qa.mp4" });
    assert.equal(missing.ok, false);
    assert.match(missing.issues[0], /tidak ditemukan/);
  } finally { await cleanup(); }
});

test("video_qa inspects a small generated video and sheet", { skip: spawnSync("ffmpeg", ["-version"]).status !== 0 || spawnSync("ffprobe", ["-version"]).status !== 0 }, async () => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), "motion-plugin-test-"));
  const video = path.join(folder, "sample.mp4");
  try {
    const made = spawnSync("ffmpeg", [
      "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=24:duration=1.5",
      "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5",
      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", video,
    ], { encoding: "utf8" });
    assert.equal(made.status, 0, made.stderr);
    const { defined, cleanup } = await loadTools();
    try {
      const data = await callTool(defined.get("video_qa"), {
        path: video, accurate: true, loudness: true, sheet: true, frames: 4,
      });
      assert.equal(data.ok, true, JSON.stringify(data.issues));
      assert.equal(data.video.width, 320);
      assert.equal(data.video.height, 180);
      assert.equal(data.audio.channels, 1);
      assert.equal(data.loudness.available, true);
      assert.equal(data.sheet.ok, true);
      assert.ok(fs.existsSync(data.sheet.path));
      fs.rmSync(data.sheet.path, { force: true });
      const mismatch = await callTool(defined.get("video_qa"), { path: video, expect: "1920x1080" });
      assert.equal(mismatch.ok, false);
    } finally { await cleanup(); }
  } finally {
    fs.rmSync(folder, { recursive: true, force: true });
  }
});
