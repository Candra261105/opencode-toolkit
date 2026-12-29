# motion-tools-local

This local OpenCode plugin adds two tools for checking a motion setup and inspecting video files. It uses the Node.js standard library and the system `ffmpeg` and `ffprobe` executables. It leaves packages, models, credentials, and permissions unchanged and keeps files on your machine.

## Tools

- `motion_preflight` checks ffmpeg, ffprobe, Node, npm, python3, git, and uv. It also checks `~/.local/share/opencode-motion/venv` for NumPy, OpenCV, Skia, and HarfBuzz, locates core Cinetic scripts, counts OpenMotion skills, and reports free disk space and RAM. This check is read-only.
- `video_qa` reports the codec, resolution, frame rate, frame count, pixel format, color tags, and audio streams. It can check the expected resolution and measure EBU R128 loudness. Supply an absolute `path`. With `sheet: true`, the tool saves a new JPG contact sheet in `/tmp/opencode` and returns its path. The input file stays intact.

## Installation

After approval and backup, add the plugin directory to the OpenCode `plugins` array:

```jsonc
{
  "package": "~/.local/share/opencode-motion-tools",
  "options": {}
}
```

Replace the example path with the absolute path to your local copy. OpenCode does not expand `~` here. Leave npm caches in place and reload the session or application to discover the tools.

Run the tests without extra dependencies:

```sh
node --test tests/plugin.test.mjs
```

## Limitations

- The checks cover technical properties. Watch the video and inspect individual frames or a contact sheet to judge visual quality.
- `accurate` and `loudness` decode the entire file. Longer videos take more time and computing resources.
- The plugin does not read private settings or MCP credentials.
