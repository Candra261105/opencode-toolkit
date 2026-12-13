# Instructions for AI agents installing this toolkit

If you are an AI agent (OpenCode or another agent harness) and the user asked
you to install skills/agents/commands/MCP config from this repository into
their local OpenCode setup, follow this contract exactly. **Do not install
anything before step 3.**

## 1. Read first, change nothing

- Read `manifest.yaml` (source of truth for every item: origin, license,
  destination, publish mode) and `INSTALL.md`.
- Items with `publish_mode: link-only` are **not** in this repo. Do not copy
  them from anywhere; if the user wants them, show the upstream link from
  `docs/attribution.md` and let the user decide.
- Items with `status: held` are intentionally excluded. Do not install them.

## 2. Show the plan

Present, per category (skills / agents / commands / MCP / plugins):

- which items would be installed, and to which destination
  (default `~/.config/opencode/skills/<name>/`, `agents/`, `commands/`);
- conflicts: destination files that already exist **and differ**;
- config changes: MCP entries to merge, plugin lines to add.

## 3. Ask permission — then stop without it

Ask for explicit permission per category. No permission = no changes.
Permission to install skills is **not** permission to overwrite a differing
existing file; ask again for each overwrite.

## 4. Backup before copying

Inspect destination paths without following symlinks first. If the config root,
an approved category, a touched file, or a nested destination is a symlink,
stop and ask the user to resolve it explicitly. Do not follow, unlink, or
overwrite the link. Copying a symlink does not snapshot the target's contents.

Create `~/.config/opencode/backup-toolkit-<YYYYMMDD-HHMMSS>/` and copy every
destination file/folder that will be touched into it, preserving relative
paths. State the backup path in your plan and final report (it is the
rollback source).

## 5. Install conservatively

- Copy only approved items. Skip files that are already identical.
- Never overwrite a differing file without the separate overwrite permission
  from step 3.
- MCP: **merge** entries from `mcp/opencode.mcp.example.json` into the user's
  `opencode.json` under `mcp.servers` (keep `mcp.timeout` and all other keys).
  Never replace the whole config file. Replace the literal `${HOME}`
  placeholder in template values with the user's real home directory first;
  `${HOME}` is **not** auto-expanded by OpenCode.
- Plugins: only add the documented plugin entries to the user's config.
  Never copy npm caches (`~/.cache/opencode/npm`).
- Scripts inside skills are copied as static files when their skill is
  installed. **Never execute them** as part of installation.

## 6. Verify and report

- Run `scripts/validate.sh` from a clone of this repo when available.
- Report per item: installed / skipped-identical / skipped-conflict / failed,
  plus the backup path and the exact rollback instruction:
  “restore from `~/.config/opencode/backup-toolkit-<timestamp>/`”.
- If anything failed, say so plainly and stop; do not improvise fixes in the
  user's config beyond what was approved.
