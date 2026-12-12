# Attribution & licenses

Every third-party item published in this repo keeps its original license.
Items are classified by evidence (exact hash match against the upstream
clone, presence of a license file, upstream metadata), never by guesswork —
see `manifest.yaml`, field `origin`.

## Copied with license (skills/third-party/)

| Upstream | License | Skills |
|---|---|---|
| [osmontero/opencode-skills](https://github.com/osmontero/opencode-skills) | MIT — Copyright © 2026 Osmany Montero (root `LICENSE` of upstream, copied into each skill folder at publish time when the local copy lacks one) | applying-themes, building-accessible-interfaces, building-finetuning-datasets, building-mcp-servers, building-web-artifacts, coauthoring-docs, creating-algorithmic-art, designing-canvas-art, designing-frontend-interfaces, designing-user-experience, evolving-apis-and-schemas, investigating-performance, processing-pdf, reviewing-interface-quality, reviewing-security, testing-webapps, writing-release-notes |
| [jpeggdev/humanize-writing](https://github.com/jpeggdev/humanize-writing) | MIT — Copyright © 2025 jpeggdev | humanize-writing |

Audit basis (2026-12-12): local `SKILL.md` files are byte-for-byte identical
(SHA-256 prefix match) to the upstream files above.

## Link-only (not copied — upstream has no license granting reuse)

The upstream repository does not contain a license, so this repo publishes
only a name, description, and link for these skills. Install them from
upstream under upstream's terms:

- composition-patterns, react-best-practices, react-native-skills,
  react-view-transitions, web-design-guidelines, writing-guidelines —
  [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)

## Held (excluded from this repo)

- `frontend-design` — the local copy's license file contains only the text
  `404: Not Found` (a broken download) and no upstream source could be
  confirmed locally. Excluded until a valid source/license is confirmed.

## Original to this repo (MIT, root LICENSE)

- `skills/custom/` (10 skills declared and confirmed by the repo owner as
  their own work on 2026-12-12), `agents/` (12), `commands/` (6), scripts,
  and docs.
- MCP server definitions in `mcp/` and plugin references in `plugins/` are
  configuration templates pointing at third-party projects; those projects
  keep their own licenses (see `manifest.yaml`, `origin: external`).
