# Installing this toolkit

Two ways: manually (below) or by asking your AI agent (OpenCode etc.) to
install it — agents must follow the contract in `AGENTS.md`: show a plan,
ask your permission per category, back up `~/.config/opencode`, and only
then copy/merge.

## Manual install (skills / agents / commands)

1. Clone this repo somewhere temporary.
2. Back up first:

   ```bash
   cp -a ~/.config/opencode ~/.config/opencode/backup-toolkit-$(date +%Y%m%d-%H%M%S)
   ```

3. Copy only the categories/items you want, e.g.:

   ```bash
   cp -a skills/custom/<name> ~/.config/opencode/skills/
   cp -a agents/<name>.md ~/.config/opencode/agents/
   cp -a commands/<name>.md ~/.config/opencode/commands/
   ```

   Identical existing files are safe to overwrite; if you have your own
   edited version of a skill, diff before overwriting.

## MCP servers

`mcp/opencode.mcp.example.json` is a **template** (published H5 of the
7-day roadmap; may still be a placeholder before that).

- Merge its `mcp.servers` entries into your `opencode.json` — do not replace
  your whole config.
- Replace every literal `${HOME}` with your home directory, and binary-only
  commands (`uvx`, `npx`) rely on your `PATH`.
- Tokens/secrets belong in environment variables or your local config only,
  never in a committed file.

## Plugins

See `plugins/README.md`: plugins are installed through OpenCode's own
configuration, never by copying npm caches.

## Rollback

Restore the touched files from
`~/.config/opencode/backup-toolkit-<timestamp>/` created before installing.
