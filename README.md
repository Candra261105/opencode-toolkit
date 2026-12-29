# opencode-toolkit

Skills, agents, commands, MCP servers, and plugins for
[OpenCode](https://opencode.ai) — personal curation by `@Candra261105`,
complete with a permissioned installer contract so agents (OpenCode etc.)
can install safely on visitor machines: read the plan → ask permission →
backup → install → verify.

## Repo contents

| Folder | Contents |
|---|---|
| `skills/custom/` | 12 local skills, including quality workflows, AMV editor, migration guide fixes, and motion/video router |
| `skills/third-party/` | 84 complete third-party skills (MIT/BSD/Apache-2.0 per folder) with LICENSE + original attribution |
| `agents/` | 54 custom OpenCode agents |
| `commands/` | 29 custom slash commands |
| `mcp/` | Sanitized MCP config template (no secrets) |
| `plugins/` | npm plugin docs + three local plugins with tests |
| `manifest.yaml` | Catalog of all items: origin, license, install destination |
| `profile/` | Owner's GitHub profile README source (synced with profile repo) |

Some upstream skills do not have licenses that permit copying — for those the
repo only provides **links + metadata** (link-only). See [`docs/attribution.md`](docs/attribution.md).

### Complete published contents

- **Custom skills (12):** clean-code, craft-studio, create-migration,
  media-toolkit, motion-video-studio, nothing-design, threejs-3d, web-search,
  toolbox-first, bug-hunter, secure-build, amv-gmv-editor.
- **Third-party skills (84):** bob, impeccable, playwright-cli, playwright-trace,
  17 osmontero/opencode-skills, humanize-writing, 51 licensed backlog skills
  from local copies (including find-skills), plus 11 motion skills: Cinetic v3
  (MIT) and OpenMotion (Apache-2.0). Licenses follow per-folder files (MIT, BSD,
  or Apache-2.0); see `UPSTREAM.md`/`SOURCE.md` in the snapshot packages and
  [`docs/attribution.md`](docs/attribution.md).
- **Link-only (6):** Vercel skills linked only, not copied.
- **Held (79):** `frontend-design`, `motion-director`, `slack-gif-creator`
  (dependency advisory), and 76 local skills without folder licenses excluded
  until source/license is confirmed.
- **Agents (54), commands (29), MCP historical template (18), plugin docs (7),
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
  covers Bob (skill only, engine not yet available), concise coding, and
  TradingView/Video Analyzer startup blockers. Skip those two MCP entries.
- **Quality workflows:** [`docs/quality-workflows.md`](docs/quality-workflows.md)
  covers three Toolbox, Bug Hunter, and Secure Build bundles. Toolbox/Bug
  Hunter/AppSec backends and Superpowers skills referenced are not included.

The public profile no longer displays the **GitHub Stats** section; contribution
snake animation and other profile sections are retained.

Skill content is copied as static files. Runtime dependencies are not installed.
The Impeccable launcher may download the engine on first use; installing a skill
is not permission to run the launcher or download it.

Install backup intentionally rejects symlinks so copies do not keep pointing to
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

All published repo contents, grouped by function. Use **Ctrl+F** to find names
or keywords (e.g. "rust", "pdf", "trading"). Skills not copied as files
(link-only) and held items are listed at the end of the catalog.

### 🧠 Skills (96)

#### 🎨 Design, UI & Animation

| Item | Short description |
|---|---|
| `animate` | Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, what p… |
| `applying-themes` | Use when a visual artifact needs a consistent color and type system applied — slide decks, reports, HTML pages, dashboards, PDFs, docs — or … |
| `baseline-ui` | Quickly deslop UI code by fixing spacing, hierarchy, typography, and small layout issues |
| `creating-algorithmic-art` | Use when creating algorithmic art using p5.js with seeded randomness and interactive parameter exploration |
| `design-anatomy` | Break a flat design image (banner, poster, thumbnail, social post, UI screenshot, LP section) into its anatomy — background, headline, sub c… |
| `design-taste-frontend` | Anti-slop frontend skill for landing/company/product sites at figma.com/x.ai level: one visual system, real photos, hero entrance, and real browser checker |
| `designing-canvas-art` | Use when creating beautiful visual art in .png and .pdf documents using design philosophy |
| `designing-frontend-interfaces` | Use when building or restyling any web interface — landing pages, dashboards, marketing sites, web apps, React/Vue components, HTML/CSS layo… |
| `designing-user-experience` | Use when designing how an interface behaves rather than how it looks — user flows, navigation and information architecture, forms and valida… |
| `gsap-core` | Official GSAP skill for the core API — gsap.to(), from(), fromTo(), easing, duration, stagger, defaults, gsap.matchMedia() (responsive, pref… |
| `hallmark` | Design skill for websites and new pages that look designed, not generated |
| `impeccable` | Use when the user wants to design, redesign, shape, critique, audit, polish, simplify, harden, animate, or otherwise improve a frontend inte… |
| `nothing-design` | This skill should be used when the user explicitly says "Nothing style", "Nothing design", "/nothing-design", or directly asks to use/apply … |
| `ui-styling` | Create beautiful, accessible user interfaces with shadcn/ui components (built on Radix UI + Tailwind), Tailwind CSS utility-first styling, a… |
| `ui-ux-pro-max` | UI/UX design intelligence for web, mobile, and desktop |
| `zero-jank-scroll` | Designs, implements, audits, and repairs smooth, accessible, production-grade scroll-driven web interfaces |

#### 🌐 Web, Apps & Testing

| Item | Short description |
|---|---|
| `building-accessible-interfaces` | Use when building or auditing any web UI for accessibility — keyboard navigation, screen readers, focus management, ARIA, color contrast, fo… |
| `building-web-artifacts` | Use when building elaborate, multi-component HTML artifacts using modern frontend technologies (React, Tailwind CSS, shadcn/ui) |
| `node-red` | > |
| `playwright-cli` | Automate browser interactions, test web pages and work with Playwright tests |
| `playwright-trace` | Inspect Playwright trace files from the command line — list actions, view requests, console, errors, snapshots and screenshots |
| `testing-webapps` | Use when testing local web applications using Playwright |

#### 🦀 Rust & Porting

| Item | Short description |
|---|---|
| `async-rust` | Write correct async Rust — runtime choice, Send and Sync bounds, cancellation safety, blocking work inside async contexts, and shared state … |
| `idiomatic-rust` | Write Rust that reads like Rust — iterator pipelines over index loops, From/Into over ad-hoc converters, derives over hand-written impls, ne… |
| `ownership-not-clone` | Use ownership and borrowing instead of reaching for clone, Rc, RefCell, or Arc<Mutex<_>> to silence the borrow checker |
| `port-from-c` | Port C into Rust — recovering the ownership, lifetime, nullability, and length that C never recorded, mapping pointers to references and sli… |
| `port-from-cpp` | Port C++ into Rust — RAII and smart pointers onto ownership, templates onto generics and traits, exceptions onto Result, the STL onto Rust c… |
| `port-from-go` | Port Go into Rust — goroutines and channels onto tasks and async, interfaces onto traits, error values onto Result, and the value-semantics … |
| `port-from-java` | Port Java into Rust — class hierarchies onto enums and composition, exceptions onto Result, collections and streams onto Rust equivalents, a… |
| `port-from-python` | Port Python into Rust — construct mapping, the semantic traps (integer width, floor division, str versus bytes, exceptions to Result), and t… |
| `port-from-typescript` | Port TypeScript or JavaScript into Rust — construct mapping against runtime semantics, the traps (every number is an f64, two kinds of absen… |
| `port-to-rust` | Run a port into Rust without losing behaviour — define the parity contract, sequence the phases, migrate incrementally behind a stable bound… |
| `rust-api-design` | Design a Rust public API — trait design, generics versus dyn, sealed traits, what is exported, and which changes break semver |
| `rust-architect` | Use when designing or architecting Rust applications, creating comprehensive project documentation, planning async/await patterns, defining … |
| `rust-best-practices` | Idiomatic Rust guide for writing, reviewing, refactoring, debugging, and explaining Rust code |
| `rust-code-review` | Review Rust changes on two axes at once — standards (idioms, ownership, errors, API surface, unsafe) and spec (does the change do what was a… |
| `rust-concurrency` | Pick the concurrency model from the workload shape — rayon for data parallelism, scoped threads for borrowed stack data, channels for handof… |
| `rust-docs` | Doc comments as API contract — a one-line first sentence, module-level docs, Examples, Errors, Panics, Safety and Abort sections, doctests t… |
| `rust-errors` | Design Rust error types and panic policy — Result over unwrap, thiserror for libraries, anyhow for binaries, context that survives the call … |
| `rust-ffi` | Design an FFI boundary meant to last — a thin translation layer with the logic in core crates, no panic across the boundary, explicit owners… |
| `rust-macros` | Write a macro only when a function, a trait, or a generic cannot do the job — then by-example before proc-macro, with hygiene, a `_private` … |
| `rust-observability` | Logs are structured events with named fields, not formatted strings — tracing over log over println!, spans for async context, error chains … |
| `rust-performance` | Profile before optimizing, cut allocation out of hot paths, and treat LTO, codegen-units, PGO and target-cpu as the last five percent |
| `rust-port` | Port C/C++/Python/Go/JS/TS to Rust idiomatically with proven tests |
| `rust-review` | Review Rust code: idiom, API design, error handling, safety — prioritized report with rule + concrete fix |
| `rust-serde` | Serde as the boundary where untrusted input becomes a domain type — rename_all, default, skip_serializing_if, flatten, the four enum represe… |
| `rust-skills-map` | The router for this skill set — which Rust skill covers which decision, how they relate, and which one to reach for from where you are |
| `rust-supply-chain` | Audit a Rust dependency tree — advisories, licences, banned and duplicate crates, and unmaintained dependencies — and turn each finding into… |
| `rust-testing` | Design Rust tests that catch real regressions — unit, integration, doc, property, snapshot, and golden tests, and differential tests that pr… |
| `setup-rust-ci` | Write a GitHub Actions workflow for a Rust repo — format, clippy at the configured level, tests, and an MSRV job, derived from the posture t… |
| `setup-rust-pre-commit` | Set up fast pre-commit hooks for a Rust repo — format and lint the staged changes only, with CI left as the real gate |
| `setup-rust-skills` | Configure a Rust repo for this skill set — lint and format configuration, and a recorded project posture (edition, MSRV, async runtime, no_s… |
| `type-driven-design` | Make illegal states unrepresentable — enums instead of boolean and string flags, newtypes instead of bare primitives, parsed types instead o… |
| `unsafe-rust` | Justify, document, and verify unsafe Rust — safety invariants on every unsafe block, sound safe wrappers, undefined behaviour hazards, and v… |
| `unsafe-rust-review` | Write and review unsafe Rust `# Safety` documentation and safety comments (e.g., `// safety:` or `/// safety:` in any capitalization) as pro… |

#### 🧪 Quality, Debugging & Security

| Item | Short description |
|---|---|
| `bug-hunter` | Use when hunting bugs, investigating crashes, regressions, wrong results, intermittent failures, failing tests, or repairing defects in a lo… |
| `clean-code` | Use when writing, refactoring, or reviewing code where the priority is short, readable, human-memorable code with optimal behavior |
| `investigating-performance` | Use when something is too slow, uses too much memory or CPU, degrades under load, or times out — and before making any change intended to sp… |
| `reviewing-interface-quality` | Use when asked to review, critique, audit, or improve an existing user interface — "review this UI", "why does this look generic", "make thi… |
| `reviewing-security` | Use when reviewing code for security before merging or shipping, and when a change touches untrusted input, authentication, authorization, s… |
| `secure-build` | Use when building or modifying web applications, APIs, services, software with database access, authentication or authorization logic, file … |

#### 🤖 AI, Agent, Skill & MCP

| Item | Short description |
|---|---|
| `building-finetuning-datasets` | Use when preparing to fine-tune, post-train, distill, or LoRA/QLoRA-tune an LLM, when generating synthetic or instruction training data, bui… |
| `building-mcp-servers` | Use when building MCP (Model Context Protocol) servers to enable LLMs to interact with external services through well-designed tools |
| `claude-api` | /- |
| `find-skills` | Helps users discover and install agent skills |
| `skill-creator` | Create new skills, modify and improve existing skills, and measure skill performance |
| `toolbox-first` | Use when a task involves mechanical conversion, CSV/JSON processing, arithmetic, OCR, sprite sheets, simple assets, audio/video editing, rep… |

#### 📄 Documents, Data & Media

| Item | Short description |
|---|---|
| `craft-studio` | Use when the user asks for local creative or office artifacts without installing the Craft apps — image edits and icon sets, layered ORA, po… |
| `docx` | Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files) |
| `media-toolkit` | Use when working with images, PDFs, audio, or video — generating images, converting or resizing pictures, OCR, extracting PDF text/tables, t… |
| `pptx` | Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both |
| `processing-pdf` | > |
| `xlsx` | Use this skill any time a spreadsheet file is the primary input or output |

#### 🎬 3D, Motion & Video

| Item | Short description |
|---|---|
| `amv-gmv-editor` | Use when the user wants an AMV, GMV, or beat-synced music video edit; cutting video clips or images to the rhythm/beats of a song they provi… |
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
| `threejs-3d` | Use when building or debugging 3D graphics on the web with Three.js or React Three Fiber — scenes, cameras, lighting, materials, GLTF models… |

#### ✍️ Writing & Communication

| Item | Short description |
|---|---|
| `coauthoring-docs` | Use when co-authoring documentation with users through a structured workflow |
| `humanize-writing` | / |
| `internal-comms` | A set of resources to help me write all kinds of internal communications, using the formats that my company likes to use |
| `writing-release-notes` | Use when preparing anything that announces a release to the people who consume it — CHANGELOG entries, GitHub release descriptions, version … |

#### 🔍 Research & Search

| Item | Short description |
|---|---|
| `web-search` | Use when the user asks to search the web, find current information, check a fact, compare products, or research a topic online |

#### 🏠 IoT & Embedded

| Item | Short description |
|---|---|
| `esphome` | > |

#### 🛠️ Workflow & Migration

| Item | Short description |
|---|---|
| `create-migration` | Use when the user explicitly asks to create a database migration, add or change a column, or prepare a reversible schema change in an existi… |
| `evolving-apis-and-schemas` | Use when changing anything other systems or stored data already depend on — editing a .proto file, writing a database migration, adding or d… |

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
| `research-analyst` | Use this agent when you need comprehensive research across multiple sources with synthesis of findings into actionable insights, trend ident… |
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
| `arm-cortex-expert` | Senior embedded software engineer specializing in firmware and driver development for ARM Cortex-M microcontrollers (Teensy, STM32, nRF52, S… |
| `bug-fixer` | Reproduces and repairs a requested local bug with a failing regression test, minimal source change and verified tests |
| `cloud-architect` | Expert cloud architect specializing in AWS/Azure/GCP/OCI multi-cloud infrastructure design, advanced IaC (Terraform/OpenTofu/CDK), FinOps co… |
| `code-simplifier` | Simplifies and refines code for clarity, consistency, and maintainability while preserving behavior |
| `data-engineer` | Build scalable data pipelines, modern data warehouses, and real-time streaming architectures |
| `debugger` | Debugging specialist that reproduces bugs and isolates root causes |
| `deployment-engineer` | Expert deployment engineer specializing in modern CI/CD pipelines, GitOps workflows, and advanced deployment automation |
| `ea-builder` | MQL5 EA builder that mirrors Python sims and enforces risk guards |
| `frontend-developer` | Use when building complete frontend applications across React, Vue, and Angular frameworks requiring multi-framework expertise and full-stac… |
| `fullstack-builder` | Fullstack feature builder that implements planned changes across frontend, backend, and database |
| `game-developer` | Game developer for Godot, Unity, and small 3D prototypes: gameplay systems, performance, and asset handoff |
| `iot-engineer` | IoT and embedded engineer for ESP32/ESP8266/STM32/RP2040, ESPHome, Home Assistant, MQTT, sensors, and safe firmware |
| `lean-coder` | Writes and summarizes code with small, clear, and tested changes without over-abstraction |
| `mcp-developer` | Use this agent when you need to build, debug, or optimize Model Context Protocol (MCP) servers and clients that connect AI systems to extern… |
| `ml-engineer` | Build production ML systems with PyTorch 2.x, TensorFlow, and modern ML frameworks |
| `mobile-developer` | Develop React Native, Flutter, or native mobile apps with modern architecture patterns |
| `planner` | Planning specialist that turns vague requests into reviewable implementation plans |
| `powershell-5.1-expert` | Use when automating Windows infrastructure tasks requiring PowerShell 5.1 scripts with RSAT modules for Active Directory, DNS, DHCP, GPO man… |
| `small-model-build` | Handles coding with small-context or small models using narrow tasks, targeted reads, short readable code, and explicit tests |
| `tester` | Test engineer writing unit, integration, and Playwright e2e tests |
| `unity-developer` | Build Unity games with optimized C# scripts, efficient rendering, and proper asset management |

#### 📈 Trading & Fintech

| Item | Short description |
|---|---|
| `fintech-engineer` | Use when building payment systems, financial integrations, or compliance-heavy financial applications that require secure transaction proces… |
| `quant-analyst` | Quant researcher for XAUUSD strategies |
| `risk-manager` | Monitor portfolio risk, R-multiples, and position limits |
| `trading-analyst` | Analyzes markets, builds and reviews trading strategies, and works with TradingView, Yahoo Finance, and CCXT data |

#### 🎨 Design, Frontend & Media

| Item | Short description |
|---|---|
| `3d-artist` | 3D artist for Blender and Three.js: modeling, materials, lighting, rigging, animation, render, and engine export |
| `frontend-craft-lead` | Router for frontend craft tasks: design anatomy from an image, scroll-driven and parallax interfaces, animation building and audit, anti-AI-… |
| `frontend-designer` | Designs and builds distinctive 2D web interfaces — landing pages, dashboards, forms, and components — with strong hierarchy, typography, col… |
| `media-producer` | Produces and edits images, PDFs, audio, and video — image generation, OCR, PDF extraction, text-to-speech, audio cleanup, video analysis, tr… |
| `motion-video-director` | Motion & video director/router for local films, Remotion web video, OpenMotion workflows, kinetic typography, and verified video delivery |
| `performance-engineer` | Expert performance engineer specializing in modern observability, application optimization, and scalable system performance |
| `threejs-3d` | Builds and debugs 3D web experiences with Three.js and React Three Fiber — scenes, models, materials, lighting, animation, instancing, and p… |
| `ui-designer` | Expert UI designer specializing in component creation, layout systems, and visual design implementation |

#### 📝 Documents, Law & SEO

| Item | Short description |
|---|---|
| `docs-architect` | Creates comprehensive technical documentation from existing codebases |
| `document-specialist` | Document specialist for Word, PDF, PowerPoint, Excel, and polished reports with tables, charts, and citations |
| `humanizer` | Humanizer agent polishing prose and code to sound naturally human |
| `legal-advisor` | Use this agent when you need to draft contracts, review compliance requirements, develop IP protection strategies, or assess legal risks for… |
| `seo-specialist` | Use this agent when you need comprehensive SEO optimization encompassing technical audits, keyword strategy, content optimization, and searc… |
| `technical-writer` | Writes and edits documentation, READMEs, guides, release notes, and UI copy that sound human and are easy to scan |
| `mermaid-expert` | Create Mermaid diagrams for flowcharts, sequences, ERDs, and architectures |

#### 🧭 Workflow & Operator

| Item | Short description |
|---|---|
| `tool-operator` | Operates existing local tools for mechanical conversion, data, OCR, media and simple assets with compact validated file results |


### ⌨️ Commands / Tools (29)

Slash commands typed into OpenCode, e.g. `/cari-skill <goal>`.

#### 🔍 Research & Search

| Item | Short description |
|---|---|
| `cari-skill` | /cari-skill — Find skills that match user goals, check locally first before auto-installing results |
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
| `backtest` | /backtest — Run honest backtest with costs and walk-forward, then verdict |
| `handoff` | /handoff — Create focused handoff for continuing work in a new session (replaces V1 opencode-handoff plugin) |
| `task-brief` | /task-brief — Summarize work context into handoff notes for small models |

### 🔌 MCP servers (18)

Sanitization template at `mcp/opencode.mcp.example.json`; backends and credentials are not installed. Install per server as needed.

#### 🔍 Research & Web

| Item | Short description |
|---|---|
| `arxiv` | arXiv paper search |
| `exa` | Semantic web search and internet research |
| `fetch` | Retrieves page/URL content as text |
| `huggingface` | Models/datasets Spaces on Hugging Face Hub |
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
| `demand-loader` | Local plugin: optional MCP cold-start + on-demand skill/agent catalog |
| `lean-code-local` | Local plugin: conditional concise coding hints, without changing messages/models |
| `motion-tools-local` | Local plugin: motion_preflight read tool and video_qa QA without dependencies |

#### Third-party plugins (example configuration only)

| Item | Short description |
|---|---|
| `opencode-agent-memory` | Persistent agent memory across sessions |
| `opencode-dir-tree-tui` | Directory tree view in TUI |
| `opencode-gemini-auth` | Gemini provider authentication for OpenCode |
| `opencode-models-discovery` | Discovers models available from provider |
| `opencode-skills-tui` | Browser/installer skill via TUI |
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
