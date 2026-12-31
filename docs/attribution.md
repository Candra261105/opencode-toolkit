# Attribution & licenses

Every third-party item published in this repo keeps its original license.
Items are classified by evidence (exact hash match against the upstream
clone, presence of a license file, upstream metadata), never by guesswork —
see `manifest.yaml`, field `origin`.

## Copied with license (skills/third-party/)

| Upstream | License | Skills |
|---|---|---|
| [osmontero/opencode-skills](https://github.com/osmontero/opencode-skills) | Per-folder `LICENSE.txt` where present (Apache-2.0 or MIT); otherwise upstream root MIT — Copyright © 2026 Osmany Montero — added at publish time | applying-themes, building-accessible-interfaces, building-finetuning-datasets, building-mcp-servers, building-web-artifacts, coauthoring-docs, creating-algorithmic-art, designing-canvas-art, designing-frontend-interfaces, designing-user-experience, evolving-apis-and-schemas, investigating-performance, processing-pdf, reviewing-interface-quality, reviewing-security, testing-webapps, writing-release-notes |
| [jpeggdev/humanize-writing](https://github.com/jpeggdev/humanize-writing) | MIT — Copyright © 2025 jpeggdev | humanize-writing |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) components bundled inside `building-web-artifacts` | MIT — Copyright (c) 2023 shadcn; full notice in `skills/third-party/building-web-artifacts/scripts/shadcn-components.LICENSE.txt` | `shadcn-components.tar.gz` archive (49 component files) |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 — Copyright 2025 Paul Bakaus; original LICENSE included | impeccable (H2) |
| [microsoft/playwright](https://github.com/microsoft/playwright) | Apache-2.0 — Microsoft Corporation and contributors; original LICENSE and NOTICE included | playwright-cli, playwright-trace (H2) |

Audit basis (2026-12-12): local `SKILL.md` files are byte-for-byte identical
(SHA-256 prefix match) to the upstream files above. The osmontero folders in
H3–H4 were rechecked file-by-file against local clone commit
`3478280631435fcb9e2d85c5f053f8e8e64364b8` of `osmontero/opencode-skills`;
the only additions are the documented root-MIT `LICENSE.txt` files where a
folder had no license. Bundled components keep their own notices: the
shadcn/ui archive in `building-web-artifacts` carries the MIT notice above,
and every canvas font family in `designing-canvas-art` carries its family
SIL OFL text (including IBMPlexSerif and InstrumentSerif).

H3 accelerated copy (2026-12-13): the nine published folders were rechecked
file-by-file against the local `osmontero/opencode-skills` clone and are
byte-identical. Seven folders carry their own Apache-2.0 `LICENSE.txt`
(Copyright 2026 Anthropic, PBC), so the manifest now states Apache-2.0 for
those items instead of the blanket root-MIT label. The other two,
`building-accessible-interfaces` and `building-finetuning-datasets`, lacked a
folder license locally, so the upstream root MIT `LICENSE` was added as
`LICENSE.txt` in each folder. One reference properly points to
`scripts/check_contrast.py` in the sibling `applying-themes` skill, which is
packaged in the same batch.

H4 accelerated copy (2026-12-13): the eight remaining osmontero folders were
also byte-identical to the local clone. Six received the upstream root MIT
license as `LICENSE.txt`; `processing-pdf` already carries MIT, while
`testing-webapps` carries Apache-2.0 in its folder and its manifest license
was corrected accordingly. `humanize-writing` was completed from the pinned
upstream snapshot `da03340e5bb38cdf412f697aca66d113560f75b2`: the local copy
had only `SKILL.md`, so `references/ai-tells.md` and the MIT `LICENSE` were
added unchanged. No upstream credits were found in the 12 agents or
6 commands; they remain owner-declared custom content under the repo MIT
license, with no credential or absolute-home findings.

H2 correction (2026-12-13): the earlier owner declaration was not sufficient
evidence for Impeccable or the two Playwright skills. They are now packaged from
complete, pinned upstream snapshots as Apache-2.0 content, not MIT/custom.
Every downloaded file was checked against its upstream Git blob hash. Each
folder includes an `UPSTREAM.md` with its source commit and runtime caveats.
The Impeccable font-index JSON and bundled source files remain unchanged;
upstream copyright and license comments are retained.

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

## Licensed local backlog (2026-12-16)

Skills copied from the owner's local collection with their original in-folder
LICENSE retained intact (copyright holders are stated in each LICENSE):

- **MIT:** animate, baseline-ui, design-anatomy, design-taste-frontend, esphome, find-skills, gsap-core, hallmark, node-red, rust-architect, rust-best-practices, rust-port, rust-review, ui-ux-pro-max, zero-jank-scroll
- **BSD-3-Clause:** async-rust, idiomatic-rust, ownership-not-clone, port-from-c, port-from-cpp, port-from-go, port-from-java, port-from-python, port-from-typescript, port-to-rust, rust-api-design, rust-code-review, rust-concurrency, rust-docs, rust-errors, rust-ffi, rust-macros, rust-observability, rust-performance, rust-serde, rust-skills-map, rust-supply-chain, rust-testing, setup-rust-ci, setup-rust-pre-commit, setup-rust-skills, type-driven-design, unsafe-rust
- **Apache-2.0:** claude-api, docx, internal-comms, pptx, skill-creator, ui-styling, unsafe-rust-review, xlsx

- `ui-styling` canvas fonts: the three missing OFL texts (IBM Plex Serif,
  Instrument Serif, Outfit) were copied from the sibling
  `designing-canvas-art` folder, whose TTFs are identical.
- Publication adaptation: `reviewer` and `security-auditor` gained
  deny-by-default permission blocks (secret-file read/grep denials),
  mirroring the earlier workflow agents; their bodies are unchanged.
- `find-skills` is pinned in its `SOURCE.md` to vercel-labs/skills commit
  `48f4d097ff5bf9692d28d728c345356aecf85c25` (MIT, (c) 2026 Vercel, Inc.).
- Publication redaction: credential-shaped example placeholders in
  `claude-api` were shortened so the repo secret scan stays strict; no real
  credential was present. No other licensed file was edited.
- `amv-gmv-editor` is owner-declared custom content (MIT) published at the
  owner's explicit request; absolute toolkit paths were generalized to
  `~/amv-toolkit` and its external backend is not included in this repo.
- `slack-gif-creator` (Apache-2.0) is held despite its license because its
  unpinned `requirements.txt` trips 80 offline OSV advisories (38 blocking);
  pin patched versions and retest before copying.
- 76 local skills without any in-folder license, plus the `motion-director`
  agent (which references the external claude-motion project), are held
  in `manifest.yaml` and not copied until a valid license/source is confirmed.
- Local sync published 2026-12-16: `nothing-design` references were refreshed
  from the owner's local copy. The repaired published `create-migration`
  guide, the safety-guarded published `craft-studio` (the divergent local
  copy fails the craft safety tests), and the pinned Apache snapshots
  (`impeccable`, Playwright skills) were deliberately not overwritten by
  divergent local copies.

## Local quality-workflow instructions (MIT, root LICENSE)

- Skills: `toolbox-first`, `bug-hunter`, `secure-build`.
- Agents: `tool-operator`, `bug-hunter`, `bug-fixer`, `secure-build-review`.
- Commands: `alat`, `olah-batch`, `hemat-token`, `buru-bug`, `perbaiki-bug`,
  `verifikasi-bug`, `cek-keamanan`, `cek-rilis`.
- These are owner-declared local instruction documents copied as static files;
  each new skill folder carries the repo MIT LICENSE. At publication time,
  permission adaptations were made: `secure-build-review` was tightened to a
  default-deny allowlist; `secure-build-review`, `bug-hunter`, and `bug-fixer`
  gained grep denials for secret-file patterns; `bug-fixer` gained explicit
  edit denials for PEM/key files; `tool-operator` execute was changed from
  allow to ask; and `cek-keamanan`/`cek-rilis` gained explicit
  `subagent: true`. The remaining copied instruction files were
  byte-identical to the owner's local copies.
- The external Toolbox MCP, Bug Hunter, and AppSec backends/CLIs, plus the
  Superpowers skills referenced by these instructions, **tidak disertakan**
  here and remain under their own projects' terms. The repo MIT license
  covers these instruction documents, not those external backends.

## Motion & video batch (2026-12-21)

Upstream instructions were installed from pinned snapshots and copied into this
repo unchanged (only `SOURCE.md` and, for OpenMotion, the upstream root
`LICENSE` were added; no upstream skill text was edited):

- **Cinetic v3 (MIT):** `cinetic-studio` and `cinetic` from
  [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) tag `v3.0.0`, commit
  `ba59853731b5c1a8053fcdc979120f62921ce040`. Each folder carries the upstream
  `LICENSE.txt`. `cinetic` bundles the Remotion kit instructions/assets only;
  `node_modules` and Chromium are not included.
- **OpenMotion (Apache-2.0):** `openmotion`, `openmotion-design`,
  `openmotion-director`, `openmotion-game`, `openmotion-media`,
  `openmotion-production`, `openmotion-recreate`,
  `openmotion-template-to-video`, `openmotion-video-to-template` from
  [nexu-io/openmotion](https://github.com/nexu-io/openmotion) commit
  `056d8855a794922838407415eeeec470f2392a02`. Each folder carries the upstream
  root `LICENSE` (Apache License 2.0). `openmotion-game` additionally carries
  the upstream `LICENSE-HIGGSFIELD` (MIT) and `PROVENANCE.md` for its
  Higgsfield handbook portions.
- Upstream markdown references to `docs/transcripts.md` and kit/project-relative
  `scripts/...` paths are repository/project context links; those external or
  project-generated files are not part of the skills-only snapshot. Runtime
  dependencies (Python venv, Remotion `npm install`/Chromium, OpenMotion local
  runtime) are not copied into the repo or installed by the toolkit.
- The OpenMotion Cloud MCP endpoint (`https://apps.open-design.ai/mcp`, OAuth
  2.1 or PAT fallback) is documented as optional and disabled by default. No
  account, token, or paid media generation is included or enabled.

Original local additions in this batch, under the repo MIT license (root
`LICENSE`; `skills/custom/motion-video-studio/LICENSE` also included):

- Skill `motion-video-studio` (router and quality gate; Python scripts
  `motion_preflight.py`, `video_qa.py`, and their tests).
- Agent `motion-video-director` and command `motion-video`.
- Plugin `plugins/motion-tools-local/` — dependency-free local tools
  `motion_preflight` and `video_qa` plus tests. It does not add MCP servers,
  accounts, or package installs.
- `demand-loader` profile `motion` (no default MCPs) and tests updated for the
  new profile. See [`docs/motion-video.md`](motion-video.md).

## Workflow additions · 31 December 2026

Each third-party folder below includes `SOURCE.md` and an MIT license.

| Source | Material included | Copyright |
|---|---|---|
| [100x Engineer Skill 0.2.1](https://github.com/DeadInternetStudios/100x-engineer-skill) | 14 short OpenCode adaptations. The CLI and full upstream guides are separate. | 2026 Dead Internet Studios |
| [Replica v1.0](https://github.com/Jakeschincariol/replica-skill/tree/77c9436fb3d18c3d58169efb8caf4fe906b0dc51) | 11 stages with OpenCode path adaptations, scripts, and templates | 2026 Jake Schincariol |
| [Virality Skills 0.11.0](https://github.com/Intelfy-Co/virality-skills/tree/f09fc8dac6b3ca985ecca975799b6f24b4bca9d3) | `roblox-animations`, `roblox-thumbnails`, `roblox-gameplay`, and `intelfy-vfx`, with local entry guides | 2026 Intelfy |

The MIT license for the Virality tools does not grant rights to third-party assets.
The local `replica-orchestrator`, `virality-studio`, and `smc-price-action`
packages and command adapters use the repository license. For SMC terminology:
Source: LuxAlgo Library — https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/
The price action implementation contains no LuxAlgo Pine Script.

## Original to this repo (MIT, root LICENSE)

Tambahan 2026-12-21: `plugins/demand-loader/`, termasuk pemilih profil,
lease per sesi, tes dan pengukuran proses Linux, adalah kode orisinal di bawah
MIT root; salinan LICENSE disertakan agar folder dapat dipindahkan sendiri.
Tidak ada config privat atau backend MCP yang disalin ke paket ini.
`plugins/motion-tools-local/`, skill `motion-video-studio`, agent
`motion-video-director`, dan command `motion-video` adalah tambahan orisinal
batch motion di bawah MIT root; tidak ada file media, model, atau kredensial
yang disertakan.

Tambahan 2026-12-19: `bob` disalin tanpa mengubah `SKILL.md` dari
[Bndrwe/bob](https://github.com/Bndrwe/bob), commit
`05ad343f6241bc3533fc1c696c31ecfd5e895051`. MIT, Copyright (c) 2026 Andrew;
LICENSE asli disertakan. Hanya skill, bukan engine atau compiler.
`lean-coder`, `coding-ringkas`, `ringkas-kode` dan plugin `lean-code-local`
adalah tambahan lokal orisinal di bawah MIT root. Tes plugin hanya disesuaikan
path import-nya untuk layout repo; tidak ada cache pihak ketiga disalin.

- `skills/custom/` (15), `skills/third-party/` (113 copied skills plus 6
  link-only entries), `agents/` (54), `commands/` (62), scripts, plugins, and docs.
- The published `create-migration` guide was repaired to focus only on
  migrations, follow the target project's existing conventions and checks,
  and avoid references to missing scripts or unrelated example skills.
- Craft's local renderer and output guards were repaired after review; its
  tests use generated files only. The local Nothing-inspired guide was made
  standalone rather than claiming to include three missing reference files.
- MCP server definitions in `mcp/` and plugin references in `plugins/` are
  configuration templates pointing at third-party projects; those projects
  keep their own licenses (see `manifest.yaml`, `origin: external`).
