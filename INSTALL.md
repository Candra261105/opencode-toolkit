# Installing this toolkit

Two ways: manually (below) or by asking your AI agent (OpenCode etc.) to
install it — agents must follow the contract in `AGENTS.md`: show a plan,
ask your permission per category, back up `~/.config/opencode`, and only
then copy/merge.

## Manual install (skills / agents / commands)

1. Clone this repo somewhere temporary.
2. Back up first:

   ```bash
    (
      set -eu
      config="$HOME/.config/opencode"
      backup="$config/backup-toolkit-$(date +%Y%m%d-%H%M%S)"
      if [ -L "$config" ]; then
        printf 'Stop: the config root is a symlink; resolve it explicitly first.\n' >&2
        exit 1
      fi
      mkdir -p "$config"
      for item in skills agents commands opencode.json opencode.jsonc; do
        if [ -e "$config/$item" ] || [ -L "$config/$item" ]; then
          links=$(find "$config/$item" -type l -print -quit)
          if [ -n "$links" ]; then
            printf 'Stop: %s contains a symlink; resolve it explicitly first.\n' "$item" >&2
            exit 1
          fi
        fi
      done
      mkdir "$backup"
      for item in skills agents commands opencode.json opencode.jsonc; do
        if [ -e "$config/$item" ] || [ -L "$config/$item" ]; then
          cp -a -- "$config/$item" "$backup/$item"
        fi
      done
      printf 'Backup: %s\n' "$backup"
    )
    ```

   Keep the printed backup path. Only the listed categories/config files are
   copied; the backup directory is never copied into itself. If a directory
   with that timestamp already exists, the recipe stops instead of replacing it.
   Symlinked config roots, categories, files and nested entries are deliberately
   rejected before copying. A backup of a symlink is not a snapshot of its target.
   Do not follow or replace those links without a separate, explicit plan.

3. Copy only the categories/items you want, e.g.:

   ```bash
   cp -a skills/custom/<name> ~/.config/opencode/skills/
   cp -a agents/<name>.md ~/.config/opencode/agents/
   cp -a commands/<name>.md ~/.config/opencode/commands/
   ```

   Identical existing files are safe to overwrite; if you have your own
   edited version of a skill, diff before overwriting.

   Some items reference companion skills, so install them together rather
   than one folder at a time: `designing-user-experience` references
   `designing-frontend-interfaces/references/app-styles.md` and
   `layout-and-composition.md`; `designing-frontend-interfaces` references
   `scripts/check_contrast.py` from the `applying-themes` skill; and
   `commands/craft.md` is the command companion for the `craft-studio`
   skill. If a companion is missing, install it before using the item that
   references it.

## Quality workflows (instructions only)

The Toolbox, Bug Hunter, and Secure Build bundles are instruction files only.
Installing them does not install the Toolbox MCP backend, Bug Hunter MCP/CLI,
AppSec MCP/CLI, or the Superpowers skills referenced by those instructions.
Read [`docs/quality-workflows.md`](docs/quality-workflows.md), install each
bundle's skill, agents, and commands together, and inspect/adapt each agent's
permission frontmatter for your local OpenCode configuration before enabling
it. If a required backend is unavailable, stop that workflow instead of
installing software or bypassing permissions without separate approval. The
published permission declarations are not proof of runtime enforcement.
`execute` is not namespace-scoped in the published frontmatter; the published
`tool-operator` asks before Code Mode. Only enable it for trusted parents and inputs, or set `execute` to deny if your setup exposes Toolbox tools
directly without Code Mode.

## MCP servers

Pembaruan 2026-12-19: TradingView dan Video Analyzer dinonaktifkan di template
(`disabled: true`) karena paket ditarik/startup gagal. Jangan mengaktifkannya
sebelum ada versi yang dapat diverifikasi. Lihat `docs/refresh-2026-12-19.md`.

`mcp/opencode.mcp.example.json` is a sanitized **template** (published in
the accelerated H5 batch) containing the 18 MCP server shapes without local
credentials or absolute home paths.

- Merge its `mcp.servers` entries into your `opencode.json` — do not replace
  your whole config.
- Replace every literal `${HOME}` with your home directory, and binary-only
  commands (`uvx`, `npx`) rely on your `PATH`.
- The `sqlite` server's `--db-path ${HOME}/.local/share/opencode/data/capability.db`
  is an example value: point it at a database path you control and create the
  parent directory first, or the server cannot open its database.
- Tokens/secrets belong in environment variables or your local config only,
  never in a committed file.

## Plugins

See `plugins/README.md`: plugins are installed through OpenCode's own
configuration, never by copying npm caches.

## Rollback

Restore the touched files from
`~/.config/opencode/backup-toolkit-<timestamp>/` created before installing.
