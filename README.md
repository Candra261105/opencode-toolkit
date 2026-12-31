# opencode-toolkit

A collection of skills, agents, commands, MCP server templates, and plugins for
[OpenCode](https://opencode.ai), maintained by `@Candra261105`.

Browse the catalog by task or search with **Ctrl+F**. Before installing anything,
agents must show a plan, ask for permission, back up affected files, and verify the result.

[Installation](INSTALL.md) · [Agent instructions](AGENTS.md) · [Workflow prerequisites](docs/workflows.md) · [Licenses](docs/attribution.md)

## Choose a workflow

| Goal | Start here | What to expect |
|---|---|---|
| Resume development | `/100x-status` or `/100x-continue` | Review existing evidence and pick up unfinished work |
| Plan an independent app implementation | `/replica` | Map user flows and track implementation and tests |
| Inspect historical market data | `/smc-analisis` | Calculate signals using only data available at each bar |
| Work with Roblox assets | `/virality` | Choose animation, effects, thumbnails, or gameplay analysis |
| Model a part or edit a video | `/bob` or `/edit-video` | Check the local tools before rendering or exporting |
| Find a CLI for a task | `/cli-anything-list` | Check which commands and backends are available |

The [demand loader](plugins/demand-loader/README.md) can match English and Indonesian prompts to local skill descriptions. Some workflows need separate tools. Check the [prerequisites](docs/workflows.md) before running them.

## Repository contents

| Folder | Contents |
|---|---|
| `skills/custom/` | 15 local skills, including quality workflows, AMV editor, migration guide fixes, and motion/video router |
| `skills/third-party/` | 113 third-party skill packages (MIT/BSD/Apache-2.0 per folder) with LICENSE + original attribution |
| `agents/` | 54 custom OpenCode agents |
| `commands/` | 62 custom slash commands |
| `mcp/` | Sanitized MCP config template (no secrets) |
| `plugins/` | npm plugin docs + three local plugins with tests |
| `manifest.yaml` | Catalog of all items: origin, license, install destination |
| `profile/` | Owner's GitHub profile README source (synced with profile repo) |

Some upstream skills do not have licenses that permit copying — for those the
repo only provides **links + metadata** (link-only). See [`docs/attribution.md`](docs/attribution.md).

### What’s included

- **Custom skills (15):** clean-code, craft-studio, create-migration,
  media-toolkit, motion-video-studio, nothing-design, threejs-3d, web-search,
  toolbox-first, bug-hunter, secure-build, amv-gmv-editor, replica-orchestrator,
  smc-price-action, virality-studio.
- **Third-party skills (113):** 14 OpenCode adaptations for 100x, 11 Replica
  stages, four Virality packages, and 84 existing packages covering Rust,
  interface design, motion, testing, documents, and other tasks. See
  [`docs/attribution.md`](docs/attribution.md) for sources and licenses.
- **Link-only (6):** Vercel skills linked only, not copied.
- **Held (79):** `frontend-design`, `motion-director`, `slack-gif-creator`
  (dependency advisory), and 76 local skills without folder licenses excluded
  until source/license is confirmed.
- **Agents (54), commands (62), MCP server examples (18), plugin docs (7),
  and three local plugins.**
- **On-demand mode:** [`plugins/demand-loader/README.md`](plugins/demand-loader/README.md)
  configures MCP and skill/agent catalogs per task. Other optional plugins are
  not auto-loaded/unloaded; core and security permissions remain active.
- **Motion/video (21 December):** [`docs/motion-video.md`](docs/motion-video.md)
  covers Cinetic v3, OpenMotion, `motion-video-studio` router skill,
  `motion-video-director` agent, `/motion-video` command, local
  `motion-tools-local` plugin, no-MCP `motion` profile, and optional Cloud MCP
  OpenMotion that remains inactive until permission/OAuth.
- **19 December update:** [`docs/refresh-2026-12-19.md`](docs/refresh-2026-12-19.md)
  covers Bob (engine distributed separately), concise coding, and
  TradingView/Video Analyzer startup blockers. Skip those two MCP entries.
- **Quality workflows:** [`docs/quality-workflows.md`](docs/quality-workflows.md)
  covers the Toolbox, Bug Hunter, and Secure Build bundles. Toolbox/Bug
  Hunter/AppSec backends and Superpowers skills referenced are not included.

Skill content is copied as static files. Runtime dependencies are not installed.
The Impeccable launcher may download the engine on first use; installing a skill
is not permission to run the launcher or download it.

The backup procedure rejects symlinks so copies do not keep pointing to
content that may change. Craft refuses icon output identical to input, including
hardlinks, even with `--force`. HTML/SVG rendering is for trusted content only,
not a sandbox for malicious documents.

Repo checks:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_*.py' -v
bash scripts/check-secrets.sh
bash scripts/validate.sh
```

Real browser tests are optional and require an already-installed Chromium.
If Chromium is not available, those two tests are skipped; success of other
tests is not evidence of tested browser isolation.

## Complete catalog: skills, agents, MCP, plugins & tools

The 278 entries below are grouped by function. Use **Ctrl+F** to find names
or keywords (e.g. "rust", "pdf", "trading"). Six link-only skills appear separately below the 128 bundled skills.

### 🧠 Skills (128)

#### Development and verification · 100x

| Item | Short description |
|---|---|
| `100x` | Track implementation and collect evidence from tests |
| `100x-adhd` | Plan a task one question at a time |
| `100x-bakeoff` | Compare results with and without the 100x workflow |
| `100x-continue` | Resume work from the latest verified state |
| `100x-cook` | Build a complete product within an agreed scope |
| `100x-grind` | Repeat review and fixes within a budget |
| `100x-judge` | Evaluate an existing result without adding features |
| `100x-mockup` | Prototype the central user journey |
| `100x-overnight` | Plan a longer run with explicit time and usage limits |
| `100x-report` | Read the saved project report |
| `100x-setup` | Review and select project settings |
| `100x-solo` | Implement and review work in one session |
| `100x-status` | Summarize current progress and remaining work |
| `100x-wrapup` | Finish the main workflow before a deadline |

#### App implementation · Replica

| Item | Short description |
|---|---|
| `replica-orchestrator` | Choose the next stage and inspect project readiness |
| `replica-recon` | Map screens and user flows from authorized references |
| `replica-architect` | Plan the stack, database schema, and API contracts |
| `replica-design` | Define original design tokens and check contrast |
| `replica-build` | Implement screens and track feature coverage |
| `replica-backend` | Connect authentication, storage, and test integrations |
| `replica-test` | Check user journeys and document reproducible failures |
| `replica-diff` | Compare feature coverage and screenshot layouts |
| `replica-entrepreneur` | Analyze public reviews and prioritize unmet needs |
| `replica-brand` | Develop a distinct identity and check for leftover branding |
| `replica-launch` | Prepare landing page copy and store listings |
| `replica-deploy` | Check deployment readiness and require approval before going live |

#### Roblox · Virality and NAAG

| Item | Short description |
|---|---|
| `virality-studio` | Choose a workflow for Roblox assets or gameplay |
| `intelfy-vfx` | Inspect previews and validate effect downloads |
| `roblox-animations` | Match clips to avatar and creature rigs |
| `roblox-gameplay` | Analyze progression from supplied recordings or CSV files |
| `roblox-thumbnails` | Plan original icons and thumbnails for a Roblox experience |

#### Market data

| Item | Short description |
|---|---|
| `smc-price-action` | Calculate point-in-time market structure features from OHLC bars |

#### 🎨 Design, UI & Animation

| Item | Short description |
|---|---|
| `animate` | Plan and build an animation from timing and movement through final polish |
| `applying-themes` | Apply a consistent color palette and typography to visual assets |
| `baseline-ui` | Quickly deslop UI code by fixing spacing, hierarchy, typography, and small layout issues |
| `creating-algorithmic-art` | Use when creating algorithmic art using p5.js with seeded randomness and interactive parameter exploration |
| `design-anatomy` | Break a flat design into layers, components, and layout rules |
| `design-taste-frontend` | Anti-slop frontend skill for landing/company/product sites at figma.com/x.ai level: one visual system, real photos, hero entrance, and real browser checker |
| `designing-canvas-art` | Use when creating beautiful visual art in .png and .pdf documents using design philosophy |
| `designing-frontend-interfaces` | Build or restyle web pages and application interfaces |
| `designing-user-experience` | Design navigation, interaction states, and feedback for user tasks |
| `gsap-core` | Create tweens and timelines with the core GSAP API |
| `hallmark` | Design skill for websites and new pages that look designed, not generated |
| `impeccable` | Critique and refine interface layouts, typography, and visual hierarchy |
| `nothing-design` | Apply the Nothing design language when explicitly requested |
| `ui-styling` | Build accessible interfaces with shadcn/ui components |
| `ui-ux-pro-max` | UI/UX design intelligence for web, mobile, and desktop |
| `zero-jank-scroll` | Designs, implements, audits, and repairs smooth, accessible, production-grade scroll-driven web interfaces |

#### 🌐 Web, Apps & Testing

| Item | Short description |
|---|---|
| `building-accessible-interfaces` | Check keyboard navigation, screen reader support, and other accessibility needs |
| `building-web-artifacts` | Use when building elaborate, multi-component HTML artifacts using modern frontend technologies (React, Tailwind CSS, shadcn/ui) |
| `node-red` | Build and troubleshoot Node-RED automation flows |
| `playwright-cli` | Automate browser interactions, test web pages and work with Playwright tests |
| `playwright-trace` | Inspect Playwright trace files from the command line — list actions, view requests, console, errors, snapshots and screenshots |
| `testing-webapps` | Use when testing local web applications using Playwright |

#### 🦀 Rust & Porting

| Item | Short description |
|---|---|
| `async-rust` | Choose an async runtime and manage task lifetimes and thread safety |
| `idiomatic-rust` | Use Rust conventions for iterators, ownership, and API design |
| `ownership-not-clone` | Use ownership and borrowing instead of reaching for clone, Rc, RefCell, or Arc<Mutex<_>> to silence the borrow checker |
| `port-from-c` | Translate C pointer and lifetime assumptions into Rust ownership rules |
| `port-from-cpp` | Map C++ resource management and smart pointers to Rust types |
| `port-from-go` | Translate Go channels and goroutines into Rust tasks and messaging |
| `port-from-java` | Map Java class hierarchies to Rust enums and traits |
| `port-from-python` | Port Python data structures and behavior to Rust |
| `port-from-typescript` | Translate JavaScript and TypeScript constructs into Rust equivalents |
| `port-to-rust` | Plan a Rust migration and check behavior against the original implementation |
| `rust-api-design` | Design a Rust public API — trait design, generics versus dyn, sealed traits, what is exported, and which changes break semver |
| `rust-architect` | Design crate boundaries and application architecture for Rust projects |
| `rust-best-practices` | Idiomatic Rust guide for writing, reviewing, refactoring, debugging, and explaining Rust code |
| `rust-code-review` | Review Rust changes for correctness and adherence to project conventions |
| `rust-concurrency` | Select a concurrency model for the workload |
| `rust-docs` | Document public APIs with examples, errors, and safety requirements |
| `rust-errors` | Design error types and decide when to return errors or panic |
| `rust-ffi` | Define Rust interfaces for foreign code and clarify ownership across the boundary |
| `rust-macros` | Decide when macros are useful and implement them in Rust |
| `rust-observability` | Add structured events and diagnostic context to Rust applications |
| `rust-performance` | Profile before optimizing, cut allocation out of hot paths, and treat LTO, codegen-units, PGO and target-cpu as the last five percent |
| `rust-port` | Port C/C++/Python/Go/JS/TS to Rust idiomatically with proven tests |
| `rust-review` | Review Rust code: idiom, API design, error handling, safety — prioritized report with rule + concrete fix |
| `rust-serde` | Validate input when converting serialized data into domain types |
| `rust-skills-map` | The router for this skill set — which Rust skill covers which decision, how they relate, and which one to reach for from where you are |
| `rust-supply-chain` | Review dependency advisories, licenses, and supply chain risks |
| `rust-testing` | Choose unit and integration tests to catch Rust regressions |
| `setup-rust-ci` | Set up GitHub Actions checks for Rust repositories |
| `setup-rust-pre-commit` | Set up fast pre-commit hooks for a Rust repo — format and lint the staged changes only, with CI left as the real gate |
| `setup-rust-skills` | Configure project lints and defaults for the Rust skill collection |
| `type-driven-design` | Use types and enums to rule out invalid states |
| `unsafe-rust` | State safety invariants and verify unsafe Rust code |
| `unsafe-rust-review` | Review unsafe Rust contracts and their `# Safety` documentation |

#### 🧪 Quality, Debugging & Security

| Item | Short description |
|---|---|
| `bug-hunter` | Investigate crashes, regressions, and unexpected behavior |
| `clean-code` | Use when writing, refactoring, or reviewing code where the priority is short, readable, human-memorable code with optimal behavior |
| `investigating-performance` | Measure bottlenecks and investigate excessive resource use |
| `reviewing-interface-quality` | Audit interface usability, consistency, and visual quality |
| `reviewing-security` | Review code for security risks before merging |
| `secure-build` | Check security controls when changing applications and services |

#### 🤖 AI, Agent, Skill & MCP

| Item | Short description |
|---|---|
| `building-finetuning-datasets` | Prepare and review training examples for model fine-tuning |
| `building-mcp-servers` | Use when building MCP (Model Context Protocol) servers to enable LLMs to interact with external services through well-designed tools |
| `claude-api` | Work with the Claude API and Anthropic SDKs |
| `find-skills` | Helps users discover and install agent skills |
| `skill-creator` | Create new skills, modify and improve existing skills, and measure skill performance |
| `toolbox-first` | Use local tools for repetitive conversions and data processing |

#### 📄 Documents, Data & Media

| Item | Short description |
|---|---|
| `craft-studio` | Create local visual assets, office documents, and other creative files |
| `docx` | Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files) |
| `media-toolkit` | Convert and edit images, documents, audio, and video |
| `pptx` | Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both |
| `processing-pdf` | Extract text and tables from PDFs and manipulate PDF pages |
| `xlsx` | Use this skill any time a spreadsheet file is the primary input or output |

#### 🎬 3D, Motion & Video

| Item | Short description |
|---|---|
| `amv-gmv-editor` | Plan and edit beat-synchronized anime and game music videos |
| `bob` | Model 3D parts and scenes with Bob, a headless modeler and path tracer |
| `cinetic` | Direct, animate, score and review films using the Cinetic Remotion kit (`kit/`, React/Node 22+) |
| `cinetic-studio` | Create, score and deliver launch ads, motion graphics, kinetic typography, and VFX locally (Python + FFmpeg) |
| `motion-video-studio` | Local router and quality gate for motion film production, web video, template remakes, and video QA |
| `openmotion` | OpenMotion/OpenGame router for video, browser games, and Cloud MCP connection via OAuth/PAT (optional) |
| `openmotion-design` | Author, revise, version, and export HTML Design Studio projects through OpenMotion |
| `openmotion-director` | Plan original motion videos, storyboards, sound design, and creative review with OpenMotion |
| `openmotion-game` | Build, remix, validate, and port playable 2D/3D/9:16 browser games (includes MIT Higgsfield handbook portion) |
| `openmotion-media` | Generate, poll, and inspect image/video/speech/music assets via configured providers (paid consent required) |
| `openmotion-production` | Execute local edits, previews, exports, troubleshooting, and delivery for existing OpenMotion projects |
| `openmotion-recreate` | Recreate a reference video as an editable OpenMotion project while preserving or swapping content and brand assets |
| `openmotion-template-to-video` | Browse, compare, recommend, and adapt OpenMotion catalog templates or supplied project folders/ZIPs |
| `openmotion-video-to-template` | Rebuild a reference video into a reusable editable OpenMotion template with source, assets, preview, and guide |
| `threejs-3d` | Build and debug interactive 3D scenes for the web |

#### ✍️ Writing & Communication

| Item | Short description |
|---|---|
| `coauthoring-docs` | Use when co-authoring documentation with users through a structured workflow |
| `humanize-writing` | Revise prose for clarity, natural phrasing, and a consistent voice |
| `internal-comms` | A set of resources to help me write all kinds of internal communications, using the formats that my company likes to use |
| `writing-release-notes` | Explain release changes and their impact on users |

#### 🔍 Research & Search

| Item | Short description |
|---|---|
| `web-search` | Use when the user asks to search the web, find current information, check a fact, compare products, or research a topic online |

#### 🏠 IoT & Embedded

| Item | Short description |
|---|---|
| `esphome` | Configure ESPHome devices and troubleshoot firmware projects |

#### 🛠️ Workflow & Migration

| Item | Short description |
|---|---|
| `create-migration` | Prepare reversible changes to an existing database schema |
| `evolving-apis-and-schemas` | Evolve APIs and data schemas while preserving compatibility |

#### 🔗 Link-only skills (6 — links only, not copied)

| Item | Short description |
|---|---|
| `composition-patterns` | React component composition patterns |
| `react-best-practices` | Best practice React + Next.js from Vercel |
| `react-native-skills` | Best practice React Native/Expo |
| `react-view-transitions` | React view transitions |
| `web-design-guidelines` | Web UI guidelines per Web Interface Guidelines |
| `writing-guidelines` | Documentation writing guidelines |

### 🤖 Agents (54)

#### 🔍 Research & Analysis

| Item | Short description |
|---|---|
| `ai-researcher` | Researches AI papers, models, datasets, and training methods using Hugging Face, arXiv, and Scholar |
| `business-analyst` | Master modern business analysis with AI-powered analytics, real-time dashboards, and data-driven insights |
| `data-scientist` | Expert data scientist for advanced analytics, machine learning, and statistical modeling |
| `deep-research` | Searches the web and performs bounded deep research with primary-source citations, quota fallbacks, and compact evidence |
| `research-analyst` | Compare sources and synthesize research findings |
| `source-checker` | Checks citations, conflicting claims, benchmark methodology, and unsupported conclusions in an existing answer |

#### 🛡️ Review, Audit & Security

| Item | Short description |
|---|---|
| `accessibility-expert` | Expert accessibility specialist ensuring WCAG compliance, inclusive design, and assistive technology compatibility |
| `bug-hunter` | Finds and investigates bugs in local projects without changing code |
| `code-reviewer` | Reviews code for correctness, security, maintainability, and adherence to project conventions |
| `reviewer` | Strict code reviewer checking correctness, security, and human-like style |
| `secure-build-review` | Read-only security reviewer for web apps, APIs, databases and software |
| `security-auditor` | Review code and architecture for security vulnerabilities, OWASP Top 10, auth flaws, and compliance issues |

#### 🧑‍💻 Engineering, Build & Platform

| Item | Short description |
|---|---|
| `ai-engineer` | Build production-ready LLM applications, advanced RAG systems, and intelligent agents |
| `arm-cortex-expert` | Develop firmware for ARM Cortex-M microcontrollers |
| `bug-fixer` | Reproduces and repairs a requested local bug with a failing regression test, minimal source change and verified tests |
| `cloud-architect` | Plan cloud infrastructure across AWS, Azure, and Google Cloud |
| `code-simplifier` | Simplifies and refines code for clarity, consistency, and maintainability while preserving behavior |
| `data-engineer` | Build scalable data pipelines, modern data warehouses, and real-time streaming architectures |
| `debugger` | Debugging specialist that reproduces bugs and isolates root causes |
| `deployment-engineer` | Expert deployment engineer specializing in modern CI/CD pipelines, GitOps workflows, and advanced deployment automation |
| `ea-builder` | MQL5 EA builder that mirrors Python sims and enforces risk guards |
| `frontend-developer` | Build frontend applications and integrate interface components |
| `fullstack-builder` | Fullstack feature builder that implements planned changes across frontend, backend, and database |
| `game-developer` | Game developer for Godot, Unity, and small 3D prototypes: gameplay systems, performance, and asset handoff |
| `iot-engineer` | IoT and embedded engineer for ESP32/ESP8266/STM32/RP2040, ESPHome, Home Assistant, MQTT, sensors, and safe firmware |
| `lean-coder` | Writes and summarizes code with small, clear, and tested changes without over-abstraction |
| `mcp-developer` | Build and troubleshoot MCP servers and tools |
| `ml-engineer` | Build production ML systems with PyTorch 2.x, TensorFlow, and modern ML frameworks |
| `mobile-developer` | Develop React Native, Flutter, or native mobile apps with modern architecture patterns |
| `planner` | Planning specialist that turns vague requests into reviewable implementation plans |
| `powershell-5.1-expert` | Automate Windows administration with PowerShell 5.1 |
| `small-model-build` | Handles coding with small-context or small models using narrow tasks, targeted reads, short readable code, and explicit tests |
| `tester` | Test engineer writing unit, integration, and Playwright e2e tests |
| `unity-developer` | Build Unity games with optimized C# scripts, efficient rendering, and proper asset management |

#### 📈 Trading & Fintech

| Item | Short description |
|---|---|
| `fintech-engineer` | Develop payment systems and financial integrations |
| `quant-analyst` | Check forex and XAUUSD backtests for lookahead and overfitting |
| `risk-manager` | Monitor portfolio risk, R-multiples, and position limits |
| `trading-analyst` | Review market structure, strategy assumptions, and risk using available data or CSV exports |

#### 🎨 Design, Frontend & Media

| Item | Short description |
|---|---|
| `3d-artist` | 3D artist for Blender and Three.js: modeling, materials, lighting, rigging, animation, render, and engine export |
| `frontend-craft-lead` | Select the right design and implementation workflow for a frontend task |
| `frontend-designer` | Design and build distinctive two-dimensional web interfaces |
| `media-producer` | Create and edit images, PDFs, audio, and video |
| `motion-video-director` | Motion & video director/router for local films, Remotion web video, OpenMotion workflows, kinetic typography, and verified video delivery |
| `performance-engineer` | Expert performance engineer specializing in modern observability, application optimization, and scalable system performance |
| `threejs-3d` | Implement and debug Three.js and React-based 3D experiences |
| `ui-designer` | Expert UI designer specializing in component creation, layout systems, and visual design implementation |

#### 📝 Documents, Law & SEO

| Item | Short description |
|---|---|
| `docs-architect` | Creates comprehensive technical documentation from existing codebases |
| `document-specialist` | Document specialist for Word, PDF, PowerPoint, Excel, and polished reports with tables, charts, and citations |
| `humanizer` | Humanizer agent polishing prose and code to sound naturally human |
| `legal-advisor` | Draft contracts and review legal documents |
| `seo-specialist` | Audit search visibility and recommend SEO improvements |
| `technical-writer` | Writes and edits documentation, READMEs, guides, release notes, and UI copy that sound human and are easy to scan |
| `mermaid-expert` | Create Mermaid diagrams for flowcharts, sequences, ERDs, and architectures |

#### 🧭 Workflow & Operator

| Item | Short description |
|---|---|
| `tool-operator` | Operates existing local tools for mechanical conversion, data, OCR, media and simple assets with compact validated file results |


### ⌨️ Commands / Tools (62)

Slash commands typed into OpenCode, e.g. `/cari-skill <goal>`.

#### Project progress and task planning

| Item | Short description |
|---|---|
| `100x-status` | /100x-status — Inspect project state and outstanding work |
| `100x-report` | /100x-report — Read recorded results and identify missing evidence |
| `100x-continue` | /100x-continue — Resume the last unfinished task |
| `bagi-tugas` | /bagi-tugas — Split independent work and verify results with delegation subject to approval |

#### Replica workflow

| Item | Short description |
|---|---|
| `replica` | /replica — Start or resume a project and check readiness |
| `replica-recon` | /replica-recon — Map screens and user flows from authorized references |
| `replica-architect` | /replica-architect — Plan the stack, database schema, and API contracts |
| `replica-design` | /replica-design — Define original design tokens and check contrast |
| `replica-build` | /replica-build — Implement screens and track feature coverage |
| `replica-backend` | /replica-backend — Connect authentication, storage, and test integrations |
| `replica-test` | /replica-test — Check user journeys and document reproducible failures |
| `replica-diff` | /replica-diff — Compare feature coverage and screenshot layouts |
| `replica-entrepreneur` | /replica-entrepreneur — Analyze public reviews and prioritize unmet needs |
| `replica-brand` | /replica-brand — Develop a distinct identity and check for leftover branding |
| `replica-launch` | /replica-launch — Prepare landing page copy and store listings |
| `replica-deploy` | /replica-deploy — Check deployment readiness and require approval before going live |

#### CLI-Anything

| Item | Short description |
|---|---|
| `cli-anything` | /cli-anything — Build a command-line interface from application source |
| `cli-anything-list` | /cli-anything-list — Check the local inventory and search for relevant tools |
| `cli-anything-refine` | /cli-anything-refine — Extend a CLI based on measured coverage gaps |
| `cli-anything-test` | /cli-anything-test — Distinguish unit test results from backend readiness |
| `cli-anything-validate` | /cli-anything-validate — Audit structure, JSON output, and result verification |
| `cli-hub` | /cli-hub — Check registry sources, prerequisites, and backend availability |

#### Modeling, motion, and Roblox

| Item | Short description |
|---|---|
| `bob` | /bob — Model or render a 3D object with Bob |
| `bob-cek` | /bob-cek — Inspect the Bob installation or exported geometry |
| `bob-ekspor` | /bob-ekspor — Export to a new file and check dimensions and geometry |
| `edit-video` | /edit-video — Edit local clips and verify the result |
| `motion-design` | /motion-design — Choose a motion workflow for video, web, or games |
| `web-motion` | /web-motion — Build responsive motion with reduced motion support |
| `game-motion` | /game-motion — Improve gameplay feedback, animation, and controls |
| `virality` | /virality — Select the appropriate Roblox workflow |
| `naag-animations` | /naag-animations — Find animation candidates for a specific rig |
| `naag-vfx` | /naag-vfx — Preview and verify NAAG effects for Roblox |

#### Market analysis

| Item | Short description |
|---|---|
| `smc-analisis` | /smc-analisis — Analyze price action and plan a backtest without future data |

#### 🔍 Research & Search

| Item | Short description |
|---|---|
| `cari-skill` | /cari-skill — Check local skills first, then suggest matches for the requested task |
| `check-sources` | /check-sources — Verify claims and citation matches without repeating all research |
| `deep-search` | /deep-search — Bounded deep research with source comparison and conflict checking |
| `web-search` | /web-search — Concise web search with primary sources and fallback without paid API key |

#### 🐛 Bug, Security & Tests

| Item | Short description |
|---|---|
| `ai-check` | /ai-check — Score text or code for AI-generation signals with cited evidence |
| `buru-bug` | /buru-bug — Find local bug indicators and trace causes without changing code |
| `cek-keamanan` | /cek-keamanan — Deep local project security check (Semgrep, Gitleaks, OSV offline, SQL/TLS) plus access review |
| `cek-rilis` | /cek-rilis — Security release gate |
| `debug` | /debug — Reproduce a bug and isolate its root cause before fixing |
| `perbaiki-bug` | /perbaiki-bug — Reproduce and fix a local bug with RED regression test then GREEN |
| `testgen` | /testgen — Generate missing unit or e2e tests for given files or features |
| `verifikasi-bug` | /verifikasi-bug — Read-only audit of bug-fix evidence and test coverage |

#### 🛠️ Local Tools & Batch

| Item | Short description |
|---|---|
| `alat` | /alat — Find local tool operations and capability limits without running conversion |
| `craft` | /craft — Create creative artifacts and local documents (images, posters, PDF, DOCX, PPTX, XLSX, video, audio, STL/DXF, textures) without installing Craft apps |
| `hemat-token` | /hemat-token — Perform mechanical tasks with local tools and summarized output without new installations |
| `motion-video` | /motion-video — Create or fix motion videos, web videos, motion graphics, template remakes, and video QA with Cinetic/OpenMotion |
| `olah-batch` | /olah-batch — Process up to 8 independent tasks with local tools and per-task status |

#### ✍️ Concise Code, Style & Commit

| Item | Short description |
|---|---|
| `caveman` | /caveman — Terse caveman mode (lite, full, ultra, wenyan, off) |
| `coding-ringkas` | /coding-ringkas — Minimal implementation that is clear, correct, and tested |
| `commit` | /commit — Stage and commit current work with a conventional message |
| `docs` | /docs — Draft or refresh README and docs with verified commands |
| `humanize` | /humanize — Humanize pasted text or a file so it reads naturally human-written |
| `humanize-code` | /humanize-code — Humanize generated code so the diff looks naturally human-written |
| `ringkas-kode` | /ringkas-kode — Simplify limited code without changing behavior |
| `scaffold` | /scaffold — Scaffold a new feature slice across frontend, API, and database |
| `small-code` | /small-code — Perform small, readable, and tested changes with current model |

#### 📋 Tasks, Handoff & Strategy

| Item | Short description |
|---|---|
| `backtest` | /backtest — Check costs, holdout performance, and walk-forward results |
| `handoff` | /handoff — Create focused handoff for continuing work in a new session (replaces V1 opencode-handoff plugin) |
| `task-brief` | /task-brief — Summarize work context into handoff notes for small models |

### 🔌 MCP servers (18)

Sanitized template: `mcp/opencode.mcp.example.json`; backends and credentials are not installed. Install per server as needed.

#### 🔍 Research & Web

| Item | Short description |
|---|---|
| `arxiv` | arXiv paper search |
| `exa` | Semantic web search and internet research |
| `fetch` | Retrieves page/URL content as text |
| `huggingface` | Find models, datasets, and Spaces on Hugging Face Hub |
| `scholar` | Scholarly literature search |

#### 📚 Documentation & Code

| Item | Short description |
|---|---|
| `context7` | Up-to-date library/framework docs + code examples |
| `sequential-thinking` | Structured step-by-step reasoning for complex problems |
| `serena` | Symbolic code navigation (definitions, references, refactor) |

#### 📄 Documents & Media

| Item | Short description |
|---|---|
| `audio` | Audio analysis and editing (loudness, transcription, effects) |
| `edge-tts` | Neural text-to-speech |
| `markitdown` | Converts files/documents to Markdown |
| `pdf` | Text extraction, search, and tables from PDF |
| `video-analyzer` | Video analysis: transcript, frames, timeline, OCR |

#### 🌐 Browser

| Item | Short description |
|---|---|
| `playwright` | Chromium browser automation (click, screenshot, tests) |

#### 📊 Data & Markets

| Item | Short description |
|---|---|
| `ccxt` | Multi-exchange crypto market & trading data |
| `sqlite` | Local SQLite database (query/explore data) |
| `tradingview` | TradingView data & indicators |
| `yahoo-finance` | Yahoo Finance price, financial statements, and news |

### 🧩 Plugins (10)

#### Local plugins in this repo

| Item | Short description |
|---|---|
| `demand-loader` | Match prompts to skill metadata locally and activate optional MCP servers on demand |
| `lean-code-local` | Local plugin: conditional concise coding hints, without changing messages/models |
| `motion-tools-local` | Check local video tools with `motion_preflight` and inspect video files with `video_qa` |

#### Third-party plugins (example configuration only)

| Item | Short description |
|---|---|
| `opencode-agent-memory` | Persistent agent memory across sessions |
| `opencode-dir-tree-tui` | Directory tree view in TUI |
| `opencode-gemini-auth` | Gemini provider authentication for OpenCode |
| `opencode-models-discovery` | Discovers models available from provider |
| `opencode-skills-tui` | Browse and install skills from the terminal interface |
| `opencode-snip` | Trims context/output so sessions save tokens |
| `superpowers` | Workflow framework: brainstorming, plan, TDD, review, subagent |

### ⏸️ Held (not yet published)

79 items are held until license/source is confirmed (full list in `manifest.yaml`): `frontend-design`, `motion-director`, `slack-gif-creator` (dependency advisory), and 76 local skills without folder licenses.

## How to use

- **Human:** follow [`INSTALL.md`](INSTALL.md).
- **AI agent:** must follow [`AGENTS.md`](AGENTS.md) — show a plan, ask permission per category, back up first, do not overwrite without permission.

## License

- Original repo content: **MIT** — see [`LICENSE`](LICENSE) (Copyright © 2026 Candra261105).
- `skills/third-party/` folders follow their respective upstream licenses, recorded per item in [`docs/attribution.md`](docs/attribution.md).
