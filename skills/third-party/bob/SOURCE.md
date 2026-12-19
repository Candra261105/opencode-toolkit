# Bob — source and runtime status

- Upstream: https://github.com/Bndrwe/bob
- Commit: `05ad343f6241bc3533fc1c696c31ecfd5e895051`
- Skill: `skills/bob/SKILL.md`, copied unchanged.
- License: MIT; upstream LICENSE included.
- Installed: 2026-12-19.

Only the skill is installed. The Bob CLI/engine is NOT installed.
Before using the skill's CLI examples, check that `bob` exists.
If absent, report that the engine is unavailable; do not claim a model was
generated or silently substitute Sculta/Blender.

No GitHub release binary was available when checked. Building from source
requires Rattle and Bazel. Rattle's documented bootstrap requires 32 GiB RAM
and 4–6 hours; no heavy toolchain was installed on this laptop.
