# Demand loader

This OpenCode V2 plugin starts optional MCP servers only when a task needs them. It selects from registered profiles and capabilities without adding packages, models, or services. Existing MCP commands such as `npx` and `uvx` may still download dependencies. Pin versions and prepare caches for offline use.

## How it works

- Task prompts select profiles for coding, debugging, web browsing, data, documents, PDFs, audio, research, finance, and other work. Trading (backtesting, forex, SMC) and motion (Cinetic, OpenMotion, web video) use no MCP servers by default.
- If a prompt misses a profile, the assistant can search `demand` with `action: "catalog", query: "GSAP"` and select `skill/gsap-core`. Each search returns up to 20 metadata entries without skill contents or private configuration.
- Individual IDs use `skill/<id>`, `agent/<id>`, or `mcp/<name>`. Only registered components are eligible. The plugin rejects arbitrary commands, URLs, and paths.
- Skills stay registered. The plugin hides unselected descriptions and optional agents until needed. Visibility does not grant access.
- Sessions at the same location share active selections. Releasing one session preserves components needed by another. Busy and retrying sessions stay active. Idle sessions expire after 120 seconds, plus up to 30 seconds for the next check.
- Child sessions started without a normal prompt inherit active selections conservatively. Conversation history stays intact.
- Core permissions and local recovery tools remain available. Optional tools are filtered for the current request.

## Automatic skill selection

The plugin ranks registered skill IDs and descriptions in memory. It recognizes
common English and Indonesian terms. The matcher does not send prompts to a
remote service or read skill bodies. Skills with `autoinvoke: false` stay out
of the automatic index.

By default, the plugin suggests up to six additional skills per prompt.
Set `autoSkillsMax` to an integer from 0 to 12. Zero disables these suggestions
while leaving profile matching and manual selections available.

Use `action: "route"` with a short `query` to inspect up to 12 ranked candidates
without activating them. `action: "status"` reports the index size and limit.
An activation still requires `demand.activate` permission. Selecting a skill
does not install any of its external tools.

## Manual controls

```text
/hemat status
/hemat aktif coding
/hemat aktif skill/gsap-core
/hemat aktif agent/code-reviewer
/hemat aktif mcp/sculta
/hemat tahan exchange
/hemat lepas
/hemat semua
```

Use `aktif` to activate a profile or individual capability, `lepas` to release it, and `semua` to select all standard profiles. These commands leave plugin configuration unchanged. Use `tahan` to keep a stream or server job alive between turns. Release it manually when the job finishes. The loader cannot detect every internal MCP job.

The command runs without a model call. It writes status to the `demand-status` context entry. For a chat response, ask the assistant to check `demand` status. Release requests wait for busy sessions to become idle. Manual selections survive follow-up prompts that do not match a profile until release or idle expiry.

## Configuration

Follow the category approval and backup instructions in `../../AGENTS.md`. Keep your existing configuration, credentials, models, and permissions. This example manages **an MCP server you have already configured**:

```jsonc
{
  "plugins": [
    {
      "package": "./plugins/demand-loader",
      "options": {
        "managedMcp": ["context7"],
        "idleMs": 120000
      }
    }
  ],
  "mcp": {
    "servers": {
      "context7": {
        "type": "remote",
        "url": "https://mcp.context7.com/mcp",
        "disabled": true
      }
    }
  }
}
```

Keep all existing server fields when setting `disabled: true`. Only entries in `managedMcp` are managed. The loader skips withdrawn or broken servers (`tradingview`, `video-analyzer`). The remote `openmotion` server stays disabled pending approval for login or OAuth. The `motion` profile does not start it automatically. Bob is a skill. Its engine is separate and must already be available.

The tested version loads user configuration after plugin setup. Catalog filtering starts once configuration sources are available, before the next request or command. The UI may still show registered definitions before the first request. This does not mean those agents are running.

If you disable Superpowers to remove its always-on startup instructions, you can retain its workflow skills through `skills: ["<existing Superpowers skills directory>"]`. Use an existing source directory. Do not download a cache or source tree automatically. Missing skills are unavailable until a source is configured.

## Other plugins and permissions

**The loader cannot start or stop other plugins per session.** The plugin API uses global or location configuration. The author disabled seven optional plugins with `-<id>` selectors while keeping authentication, model discovery, AppSec, Bug Hunter, and core features active. Choose exclusions carefully to preserve provider access. Restore disabled plugins through configuration. Neither `demand` nor `/hemat semua` can restore them.

Both manual and automatic activation check `demand.activate`. OpenCode still checks subsequent tool calls. Profiles do not sandbox tasks or isolate permissions. Skill and agent catalogs and MCP connections reflect the combined needs of sessions at the same location. Simple questions and negations generally keep the default selection small. Use the catalog if keyword matching misses a task.

If an update fails, later events still run and the next interval retries the update. A disconnected status stream retries after one second. Sessions with uncertain busy status retain their selections. `lepas` checks session timestamps before treating a session as idle, even before the first model call.

Avoid reloading or replacing the loader during an MCP task. Reloading clears in-memory leases. Hiding catalog entries leaves earlier instructions in existing session histories.

## Tests and measurements

```sh
node --test plugins/demand-loader/tests/*.test.mjs
python3 -B -m unittest discover -s plugins/demand-loader/tests -p 'test_*.py'
python3 -B plugins/demand-loader/measure.py
```

On the author’s Linux Mint machine, three baseline snapshots each showed **19 MCP processes and 720.46 MiB PSS**. Three idle snapshots after installation showed **zero matching MCP processes and 0 MiB PSS**. Measurements exclude the OpenCode core process. Results depend on the machine and workload. The script counts only known MCP markers and their descendants, reports unreadable PSS values, and omits command lines, tokens, and process IDs.

In a two-session test, Sculta stayed connected after the first session released it and switched to disabled after the final release. The test used no model tokens. At startup, the tested environment had 186 registered skills with none advertised and 62 registered agents with four visible.

To roll back, compare the current configuration with your private backup and restore only the affected fields. Keep any later edits. The loader leaves skill and agent definition files unchanged.

MIT. See LICENSE in this directory.
