# Plugin documentation

This page documents seven third-party plugin entries used by the toolkit author's
OpenCode setup. Those entries are **configuration examples only**:
do not copy a plugin installation from `~/.cache/opencode/npm`, and do not
install from cache. Install plugins through OpenCode's normal plugin
configuration so the package manager can resolve, version, and remove them.

The separate `lean-code-local/` folder contains an original dependency-free
local plugin and its tests (MIT, root LICENSE). It adds one conditional coding
hint; it does not edit user messages, change models, or replace security checks.
After permission and backup, configure its directory as a local plugin.
See [the refresh notes](../docs/refresh-2026-12-19.md).

`demand-loader/` is a second original local plugin (MIT). It starts configured
optional MCPs cold and selects capability catalogs on demand. It does not
hot-load/unload other plugins or change permissions. See its
[configuration, controls, tests and limits](demand-loader/README.md).

`motion-tools-local/` is a third original local plugin (MIT), dependency-free
and using Node.js stdlib plus system `ffmpeg`/`ffprobe`. It adds two local
read/QA tools only: `motion_preflight` (read-only environment check for the
Cinetic/OpenMotion stack) and `video_qa` (ffprobe metadata, audio/loudness,
optional contact sheet; absolute input path and never overwrites the input).
It does not install packages, upload files, change models, or alter
permissions. See [its README](motion-tools-local/README.md) and
[`docs/motion-video.md`](../docs/motion-video.md).

## Plugin entries

| Manifest name | Example entry |
|---|---|
| `superpowers` | `superpowers@git+https://github.com/obra/superpowers.git` |
| `opencode-agent-memory` | `opencode-agent-memory@0.3.1` |
| `opencode-snip` | `opencode-snip@3.0.1` |
| `opencode-dir-tree-tui` | `opencode-dir-tree-tui@1.0.6` |
| `opencode-gemini-auth` | `opencode-gemini-auth@2.0.1` |
| `opencode-models-discovery` | `opencode-models-discovery@2.4.2` |
| `opencode-skills-tui` | `opencode-skills-tui@1.2.3` |

Example configuration fragment:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": [
    "opencode-agent-memory@0.3.1",
    "opencode-gemini-auth@2.0.1",
    "superpowers@git+https://github.com/obra/superpowers.git",
    "opencode-snip@3.0.1",
    "opencode-skills-tui@1.2.3",
    "opencode-dir-tree-tui@1.0.6",
    "opencode-models-discovery@2.4.2"
  ]
}
```

Merge these entries with your existing OpenCode configuration; do not replace
your whole config file. Versions above are the author's recorded snapshot, not
a recommendation to pin old releases. Check each upstream project's current
release and license before installing.

## MCP template placeholders

`../mcp/opencode.mcp.example.json` is a sanitized template. Values such as
`${HOME}/.local/bin/uvx` are literal placeholders for readers to replace with
their own home directory—the placeholder is **not** automatically expanded by
OpenCode. Binary-only commands such as `uvx` and `npx` rely on your `PATH`.

Do not commit tokens or local credentials into the template. Put secrets in
environment variables or your local configuration only. For remote servers,
complete any OAuth sign-in flow offered by OpenCode instead of copying another
user's authorization state.

## Safety rules

- Do not copy npm caches or extracted plugin directories into this repository.
- Do not run plugin code as part of installing skills from this toolkit.
- Back up `~/.config/opencode` before merging MCP or plugin configuration.
- If a destination is a symlink, stop and resolve it explicitly; this
  toolkit's installer contract rejects symlinked config paths.
