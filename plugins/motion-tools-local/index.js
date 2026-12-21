import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const PACKAGES = ["numpy", "cv2", "skia", "uharfbuzz"];
const SHEET_BASE = "/tmp/opencode";
const MAX_BUFFER = 16 * 1024 * 1024;

function run(command, args, timeout = 30000) {
  const result = spawnSync(command, args, {
    encoding: "utf8",
    timeout,
    maxBuffer: MAX_BUFFER,
  });
  return {
    ok: !result.error && result.status === 0,
    status: result.status,
    stdout: result.stdout ?? "",
    stderr: result.stderr ?? "",
    error: result.error ? String(result.error.message) : null,
  };
}

function commandInfo(name) {
  const flag = ["ffmpeg", "ffprobe"].includes(name) ? "-version" : "--version";
  const result = run(name, [flag], 10000);
  if (!result.ok && !result.stdout && !result.stderr) {
    return { found: false, version: null };
  }
  const line = (result.stdout || result.stderr).split("\n")[0]?.trim() ?? "";
  return { found: result.status === 0, version: line.slice(0, 160) || null };
}

function pythonPackages(python) {
  const code =
    "import importlib.util,json\n" +
    `names=${JSON.stringify(PACKAGES)}\n` +
    "print(json.dumps({n: importlib.util.find_spec(n) is not None for n in names}))";
  const result = run(python, ["-B", "-c", code], 20000);
  if (!result.ok) return Object.fromEntries(PACKAGES.map(name => [name, false]));
  try {
    return JSON.parse(result.stdout);
  } catch {
    return Object.fromEntries(PACKAGES.map(name => [name, false]));
  }
}

function existsExecutable(file) {
  try {
    fs.accessSync(file, fs.constants.X_OK);
    return fs.statSync(file).isFile();
  } catch {
    return false;
  }
}

function memoryAvailableGiB() {
  try {
    const line = fs.readFileSync("/proc/meminfo", "utf8").split("\n")
      .find(item => item.startsWith("MemAvailable:"));
    if (!line) return null;
    return Math.round((Number(line.split(/\s+/)[1]) / 1024 / 1024) * 100) / 100;
  } catch {
    return null;
  }
}

function diskFreeGiB(dir) {
  try {
    const stat = fs.statfsSync(dir);
    return Math.round(((stat.bavail * stat.bsize) / 1024 ** 3) * 100) / 100;
  } catch {
    return null;
  }
}

function preflight() {
  const commands = Object.fromEntries(
    ["ffmpeg", "ffprobe", "node", "npm", "python3", "git", "uv"].map(name => [name, commandInfo(name)]),
  );
  const home = os.homedir();
  const skills = path.join(home, ".config/opencode/skills");
  const venvPy = path.join(home, ".local/share/opencode-motion/venv/bin/python");
  const venvAvailable = existsExecutable(venvPy);
  const coreScripts = {
    stage: path.join(skills, "cinetic-studio/scripts/stage.py"),
    sound: path.join(skills, "cinetic-studio/scripts/sound.py"),
    review: path.join(skills, "cinetic-studio/scripts/review.py"),
    newFilm: path.join(skills, "cinetic/kit/scripts/new-film.mjs"),
  };
  let openmotionSkills = [];
  try {
    openmotionSkills = fs.readdirSync(skills)
      .filter(name => name.startsWith("openmotion") &&
        fs.existsSync(path.join(skills, name, "SKILL.md")))
      .sort();
  } catch {
    openmotionSkills = [];
  }
  const warnings = [];
  const nodeMajor = Number((commands.node.version ?? "").replace(/^v/, "").split(".")[0]);
  if (!commands.ffmpeg.found || !commands.ffprobe.found) {
    warnings.push("ffmpeg/ffprobe tidak ditemukan; render dan QA video tidak lengkap.");
  }
  if (!commands.node.found) warnings.push("Node.js tidak ditemukan; Remotion kit tidak dapat dipakai.");
  else if (Number.isFinite(nodeMajor) && nodeMajor < 22) warnings.push(`Node.js major ${nodeMajor} < 22; Remotion kit butuh Node 22+.`);
  if (!venvAvailable) warnings.push("Venv motion belum ada; buat dengan uv atau gunakan python sistem.");
  const venvPackages = venvAvailable
    ? pythonPackages(venvPy)
    : Object.fromEntries(PACKAGES.map(name => [name, false]));
  const missing = Object.entries(venvPackages).filter(([, ok]) => !ok).map(([name]) => name);
  if (venvAvailable && missing.length) warnings.push(`Paket venv motion kurang: ${missing.join(", ")}`);
  const scriptStatus = Object.fromEntries(Object.entries(coreScripts).map(([k, file]) => [k, fs.existsSync(file)]));
  if (Object.values(scriptStatus).some(ok => !ok)) warnings.push("Sebagian skrip inti Cinetic tidak ditemukan.");
  if (!openmotionSkills.length) warnings.push("Skill OpenMotion tidak ditemukan.");
  const disk = diskFreeGiB(home);
  if (disk != null && disk < 5) warnings.push(`Ruang disk tersisa ${disk} GiB (< 5 GiB).`);
  return {
    platform: `${os.platform()} ${os.release()}`,
    cpus: os.cpus().length,
    mem_available_gib: memoryAvailableGiB(),
    disk_free_gib: disk,
    commands,
    motion_venv: { path: venvPy, available: venvAvailable, packages: venvPackages },
    system_python3_packages: pythonPackages("python3"),
    cinetic_scripts: scriptStatus,
    openmotion_skills: openmotionSkills,
    warnings,
  };
}

function parseRate(value) {
  if (!value || value === "0/0" || value === "N/A") return null;
  const [a, b] = String(value).split("/").map(Number);
  if (!Number.isFinite(a) || !Number.isFinite(b) || b === 0) return null;
  return a / b;
}

function probe(video, accurate) {
  const args = ["-v", "error", "-print_format", "json", "-show_format", "-show_streams"];
  if (accurate) args.unshift("-count_frames");
  const result = run("ffprobe", [...args, video], 180000);
  if (!result.ok) return { error: (result.stderr || result.error || "ffprobe gagal").trim().slice(0, 400) };
  try {
    return { data: JSON.parse(result.stdout) };
  } catch (error) {
    return { error: `output ffprobe tidak valid: ${error.message}` };
  }
}

function loudness(video) {
  const result = run("ffmpeg", [
    "-hide_banner", "-nostats", "-i", video,
    "-filter_complex", "ebur128=peak=true", "-f", "null", "-",
  ], 300000);
  if (!result.ok) return { available: false, reason: "pengukuran loudness gagal" };
  const err = result.stderr;
  const tail = err.includes("Summary:") ? err.slice(err.lastIndexOf("Summary:")) : err;
  const grab = pattern => {
    const match = tail.match(pattern);
    return match ? Number(match[1]) : null;
  };
  const integrated = grab(/I:\s*(-?\d+(?:\.\d+)?)\s*LUFS/);
  return {
    available: integrated != null,
    integrated_lufs: integrated,
    lra_lu: grab(/LRA:\s*(-?\d+(?:\.\d+)?)\s*LU/),
    true_peak_dbfs: grab(/Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS/),
  };
}

function makeSheet(video, duration, frames = 12) {
  const ffmpegCheck = commandInfo("ffmpeg");
  if (!ffmpegCheck.found) return { ok: false, message: "ffmpeg tidak ditemukan" };
  const count = Math.max(2, Math.min(24, Math.round(Number(frames) || 12)));
  const cols = Math.min(4, count);
  const rows = Math.ceil(count / cols);
  const interval = duration / (count + 1);
  const base = fs.existsSync(SHEET_BASE) ? SHEET_BASE : os.tmpdir();
  let tempDir;
  try {
    tempDir = fs.mkdtempSync(path.join(base, "video-qa-"));
  } catch (error) {
    return { ok: false, message: `tidak dapat membuat folder sementara: ${error.message}` };
  }
  const hash = Math.random().toString(36).slice(2, 10);
  const out = path.join(base, `video-qa-${hash}.jpg`);
  try {
    for (let i = 0; i < count; i += 1) {
      const t = interval * (i + 1);
      const target = path.join(tempDir, `f${String(i).padStart(2, "0")}.jpg`);
      const frame = run("ffmpeg", [
        "-v", "error", "-ss", t.toFixed(3), "-i", video,
        "-frames:v", "1", "-q:v", "3", "-vf", "scale=480:-2", target,
      ], 60000);
      if (!frame.ok || !fs.existsSync(target)) {
        return { ok: false, message: `gagal ekstrak frame ${i + 1}` };
      }
    }
    const pattern = path.join(tempDir, "f%02d.jpg");
    const tile = run("ffmpeg", [
      "-v", "error", "-y", "-framerate", "1", "-i", pattern,
      "-vf", `tile=${cols}x${rows}:padding=4:margin=4:color=black`,
      "-frames:v", "1", "-update", "1", out,
    ], 120000);
    if (!tile.ok || !fs.existsSync(out)) return { ok: false, message: "gagal menyusun contact sheet" };
    return { ok: true, path: out };
  } finally {
    try { fs.rmSync(tempDir, { recursive: true, force: true }); } catch { /* ignore */ }
  }
}

function videoQa(input) {
  const video = String(input?.path ?? "");
  if (!video || !path.isAbsolute(video)) {
    return { ok: false, error: "path wajib berupa path absolut ke file video" };
  }
  if (!fs.existsSync(video) || !fs.statSync(video).isFile()) {
    return { ok: false, file: video, issues: ["file tidak ditemukan"], warnings: [] };
  }
  if (!commandInfo("ffprobe").found) {
    return { ok: false, file: video, issues: ["ffprobe tidak ditemukan"], warnings: [] };
  }
  const accurate = Boolean(input?.accurate);
  const probed = probe(video, accurate);
  if (probed.error) return { ok: false, file: video, issues: [probed.error], warnings: [] };
  const info = probed.data;
  const fmt = info.format ?? {};
  const streams = info.streams ?? [];
  const videoStreams = streams.filter(s => s.codec_type === "video");
  const audioStreams = streams.filter(s => s.codec_type === "audio");
  const issues = [];
  const warnings = [];
  const duration = Number(fmt.duration) || null;
  const result = {
    file: video,
    ok: true,
    size_bytes: fs.statSync(video).size,
    duration_s: duration,
    video: null,
    audio: null,
    issues,
    warnings,
  };
  if (!videoStreams.length) issues.push("tidak ada stream video");
  else {
    const v = videoStreams[0];
    const fps = parseRate(v.avg_frame_rate) ?? parseRate(v.r_frame_rate);
    let frames = v.nb_frames;
    if (accurate && v.nb_read_frames != null) frames = v.nb_read_frames;
    let frameCount = frames && /^\d+$/.test(String(frames)) ? Number(frames) : null;
    if (frameCount == null && fps && duration) frameCount = Math.round(fps * duration);
    result.video = {
      codec: v.codec_name ?? null,
      profile: v.profile ?? null,
      width: v.width ?? null,
      height: v.height ?? null,
      pix_fmt: v.pix_fmt ?? null,
      fps: fps == null ? null : Math.round(fps * 10000) / 10000,
      frame_count: frameCount,
      frames_accurate: Boolean(accurate && v.nb_read_frames != null),
      duration_s: v.duration == null ? null : Number(v.duration),
      bit_rate: v.bit_rate ?? null,
      color_range: v.color_range ?? null,
      color_space: v.color_space ?? null,
      color_transfer: v.color_transfer ?? null,
      color_primaries: v.color_primaries ?? null,
    };
    if ((v.width ?? 0) % 2 || (v.height ?? 0) % 2) warnings.push("dimensi tidak genap; codec yuv420p bisa gagal");
    if (input?.expect) {
      const match = /^(\d+)[xX](\d+)$/.exec(String(input.expect).trim());
      if (!match) warnings.push("expect harus berformat WxH");
      else if (v.width !== Number(match[1]) || v.height !== Number(match[2])) {
        issues.push(`resolusi ${v.width}x${v.height} != ${match[1]}x${match[2]}`);
      }
    }
    if (v.codec_name === "h264" && String(fmt.format_name ?? "").includes("mp4")) {
      const tags = [v.color_range, v.color_space, v.color_transfer, v.color_primaries].join(" ");
      if (!tags.includes("bt709")) warnings.push("tag warna H.264/MP4 belum eksplisit bt709");
    }
  }
  if (!audioStreams.length) {
    if (input?.requireAudio) issues.push("tidak ada stream audio");
  } else {
    const a = audioStreams[0];
    result.audio = {
      codec: a.codec_name ?? null,
      sample_rate: a.sample_rate == null ? null : Number(a.sample_rate),
      channels: a.channels ?? null,
      channel_layout: a.channel_layout ?? null,
      duration_s: a.duration == null ? null : Number(a.duration),
    };
    if (input?.loudness) result.loudness = loudness(video);
  }
  if (input?.loudness && !audioStreams.length) result.loudness = { available: false, reason: "tidak ada audio" };
  if (input?.sheet && videoStreams.length && duration) {
    const sheet = makeSheet(video, duration, input.frames ?? 12);
    result.sheet = sheet;
    if (!sheet.ok) warnings.push(`contact sheet gagal: ${sheet.message}`);
  }
  if (duration != null && duration <= 0) issues.push("durasi <= 0");
  result.ok = issues.length === 0;
  return result;
}

const toolDefinitions = [
  {
    name: "motion_preflight",
    description: "Cek baca-saja kesiapan stack video/motion lokal: ffmpeg, Node, venv motion, skill Cinetic/OpenMotion, disk/RAM. Tidak memasang paket.",
    options: { codemode: false },
    input: { type: "object", properties: {}, additionalProperties: false },
    async execute() {
      return { content: JSON.stringify(preflight()) };
    },
  },
  {
    name: "video_qa",
    description: "QA teknis file video lokal via ffprobe/ffmpeg: metadata, fps, frame count, resolusi, audio, loudness EBU R128, dan contact sheet opsional.",
    options: { codemode: false },
    input: {
      type: "object",
      properties: {
        path: { type: "string", minLength: 1, maxLength: 4096, description: "Path absolut file video lokal" },
        accurate: { type: "boolean", description: "Hitung frame dengan decode penuh (lebih lambat)" },
        loudness: { type: "boolean", description: "Ukur integrated LUFS dan true peak" },
        requireAudio: { type: "boolean", description: "Tandai gagal bila tidak ada audio" },
        expect: { type: "string", maxLength: 20, description: "Resolusi diharapkan, mis. 1920x1080" },
        sheet: { type: "boolean", description: "Buat contact sheet di /tmp/opencode" },
        frames: { type: "integer", minimum: 2, maximum: 24, description: "Jumlah frame sheet" },
      },
      required: ["path"],
      additionalProperties: false,
    },
    async execute(input) {
      try {
        return { content: JSON.stringify(videoQa(input)) };
      } catch (error) {
        return { content: JSON.stringify({ ok: false, error: String(error?.message ?? error) }) };
      }
    },
  },
];

export default {
  id: "motion-tools-local",
  async setup(ctx) {
    const registration = await ctx.tool.transform(editor => {
      for (const definition of toolDefinitions) {
        if (editor.get(definition.name)) throw new Error(`Tool ${definition.name} already exists`);
        editor.add(definition);
      }
    });
    return async () => { await registration.dispose(); };
  },
};

export { preflight, videoQa };
