# Workflow prerequisites

Start with [INSTALL.md](../INSTALL.md). Select only the packages you need.
Copying a command installs its instructions. It does not install a runtime,
register a shell command, authorize uploads, or grant access to a service.

## 100x

The 14 adapters target `100x-engineer-skill` 0.2.1. Workflows that use the
`100x` CLI require a separate installation and Node.js 22 or later. The
adapters expect the original guides under
`~/.local/share/opencode-100x/0.2.1/skills/`. Adjust those paths if your
installation differs. Check the project directory before resuming a task.
`/100x-report` can read an existing `.100x/REPORT.md` without rebuilding.

## Replica

The full workflow uses 11 third-party stages, `replica-orchestrator`, and
12 commands. Keep the installed skill folders together under `skills/`
and the command files in the adjacent `commands/` directory. The Python
helper [replica_gate.py](../skills/custom/replica-orchestrator/scripts/replica_gate.py)
provides the `replica-gate` entry point referenced by the commands. Use
Python 3 to invoke the file directly if the alias is missing. Its `--doctor`
mode checks the layout and script syntax.

Use authorized references and original code, text, and visual assets. Keep
project notes under `replica/`. Review anything sent to a third-party service.
Deployment, purchases, and account creation require separate approval.

## Virality and NAAG

The [naag-assets helper](../skills/custom/virality-studio/naag-assets) is
a Python script. Invoke it with Python 3.10+ if there is no shell alias.
It expects the animation and VFX skills under `~/.config/opencode/skills/`.
Its source comparison also expects `~/.local/share/virality-skills/`.
Search requests go to a remote service. Use generic keywords and keep
private project details out of queries. Verify asset terms and ownership
before uploading or publishing. The toolkit contains no asset library.

## Bob, motion, and CLI-Anything

- Bob modeling requires the external `bob` executable. `bob-doctor` and
  `bob-check` are optional local helpers. Neither helper, the FBX executable,
  nor a Bob MCP server ships here. Skip unavailable checks and report them.
- For video tools and rendering requirements, see [Motion and video](motion-video.md).
- CLI-Anything commands assume an existing setup under
  `~/.local/share/cli-anything/` with `LOCAL.md`, `opencode-commands/`, and
  `cli-anything-plugin/HARNESS.md`. The local `cli-anything-doctor` and
  `cli-hub` tools are separate. Check the backend before relying on a CLI.

## Market data

The [SMC feature script](../skills/custom/smc-price-action/scripts/smc_features.py)
uses historical OHLC bars. It records a swing when confirmed, so earlier
rows do not change when future bars arrive. Run the regression checks
from the repository root:

```sh
python3 -B skills/custom/smc-price-action/scripts/test_smc_features.py
```

These tests cover feature calculations. Trading performance depends on the
data, assumptions, execution costs, and out-of-sample results.
