# opencode-toolkit

Skills, agents, commands, MCP servers, dan plugins untuk
[OpenCode](https://opencode.ai) — kurasi personal `@Candra261105`, lengkap
dengan kontrak installer berizin agar agent (OpenCode dll.) memasangnya
dengan aman di mesin pengunjung: baca rencana → minta izin → backup →
pasang → verifikasi.

## Isi repo

| Folder | Isi |
|---|---|
| `skills/custom/` | 12 skills lokal, termasuk workflow kualitas, AMV editor, perbaikan panduan migration, dan router motion/video |
| `skills/third-party/` | 84 skills pihak ketiga lengkap (MIT/BSD/Apache-2.0 per folder) dengan LICENSE + atribusi asli |
| `agents/` | 54 agent kustom OpenCode |
| `commands/` | 29 slash commands kustom |
| `mcp/` | Template konfigurasi MCP (disanitasi, tanpa secret) |
| `plugins/` | Dokumentasi plugin npm + tiga plugin lokal beserta tes |
| `manifest.yaml` | Katalog semua item: asal, lisensi, tujuan instalasi |
| `profile/` | Sumber README profil GitHub pemilik (sinkron dengan repo profil) |

Beberapa skills upstream tidak memiliki lisensi yang mengizinkan
penyalinan ulang — untuk itu repo hanya menyediakan **tautan + metadata**
(link-only). Lihat [`docs/attribution.md`](docs/attribution.md).

### Isi lengkap yang terbit

- **Skills custom (12):** clean-code, craft-studio, create-migration,
  media-toolkit, motion-video-studio, nothing-design, threejs-3d, web-search,
  toolbox-first, bug-hunter, secure-build, amv-gmv-editor.
- **Skills pihak ketiga (84):** bob, impeccable, playwright-cli, playwright-trace,
  17 skills osmontero/opencode-skills, humanize-writing, 51 skills backlog
  berlisensi dari salinan lokal (termasuk find-skills), serta 11 skills motion
  Cinetic v3 (MIT) dan OpenMotion (Apache-2.0). Lisensi mengikuti file di setiap
  folder (MIT, BSD, atau Apache-2.0); lihat `UPSTREAM.md`/`SOURCE.md` pada paket
  snapshot khusus dan [`docs/attribution.md`](docs/attribution.md).
- **Link-only (6):** skill Vercel yang hanya ditautkan, tidak disalin.
- **Held (79):** `frontend-design`, `motion-director`, `slack-gif-creator` (advisori dependensi), dan 76 skills lokal
  tanpa lisensi di folder dikecualikan sampai sumber/lisensi valid
  terkonfirmasi.
- **Agents (54), commands (29), MCP template historis (18), plugin docs (7),
  dan tiga plugin lokal.**
- **Mode on-demand:** [`plugins/demand-loader/README.md`](plugins/demand-loader/README.md)
  mengatur MCP dan katalog skill/agent sesuai tugas. Plugin opsional lain tidak
  dimuat-bongkar otomatis; inti dan izin keamanan tetap aktif.
- **Motion/video (21 Desember):** [`docs/motion-video.md`](docs/motion-video.md)
  mencatat Cinetic v3, OpenMotion, skill router `motion-video-studio`, agent
  `motion-video-director`, command `/motion-video`, plugin lokal
  `motion-tools-local`, profil `motion` tanpa MCP default, dan MCP Cloud
  OpenMotion opsional yang tetap nonaktif sampai izin/OAuth.
- **Pembaruan 19 Desember:** [`docs/refresh-2026-12-19.md`](docs/refresh-2026-12-19.md)
  mencatat Bob (skill saja, engine belum tersedia), coding ringkas, dan
  hambatan startup TradingView/Video Analyzer. Lewati dua entri MCP tersebut.
- **Workflow kualitas:** [`docs/quality-workflows.md`](docs/quality-workflows.md)
  menjelaskan tiga bundle Toolbox, Bug Hunter, dan Secure Build. Backend
  Toolbox/Bug Hunter/AppSec serta skill Superpowers yang dirujuk tidak ikut
  disertakan.

Profil publik tidak lagi menampilkan bagian **Statistik GitHub**; animasi
snake kontribusi dan bagian profil lainnya dipertahankan.

Isi skill disalin sebagai berkas statis. Dependensi runtime tidak ikut dipasang.
Launcher Impeccable dapat mengunduh engine saat pertama digunakan; pemasangan
skill bukan izin untuk menjalankan launcher atau mengunduhnya.

Backup instalasi sengaja menolak symlink agar salinan tidak tetap menunjuk
isi yang akan diubah. Craft menolak output ikon yang sama dengan input,
termasuk hardlink, meskipun memakai `--force`. Render HTML/SVG hanya untuk
konten tepercaya, bukan sandbox untuk dokumen berbahaya.

Pemeriksaan repo:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_*.py' -v
bash scripts/check-secrets.sh
bash scripts/validate.sh
```

Tes browser nyata bersifat opsional dan memerlukan Chromium yang sudah ada.
Jika Chromium tidak tersedia, dua tes tersebut dilewati; keberhasilan tes
lain tidak boleh dianggap sebagai bukti isolasi browser yang sudah diuji.

## Katalog lengkap: cari skill, agent, MCP, plugin & tools

Semua isi repo yang terbit, dikelompokkan per fungsi. Pakai **Ctrl+F**
untuk menemukan nama/kata kunci (mis. “rust”, “pdf”, “trading”).
Skills yang tidak disalin sebagai berkas (link-only) dan yang ditahan
(held) dicatat di akhir katalog.

### 🧠 Skills (96)

#### 🎨 Desain, UI & Animasi

| Item | Fungsi singkat |
|---|---|
| `animate` | Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, what p… |
| `applying-themes` | Use when a visual artifact needs a consistent color and type system applied — slide decks, reports, HTML pages, dashboards, PDFs, docs — or … |
| `baseline-ui` | Quickly deslop UI code by fixing spacing, hierarchy, typography, and small layout issues |
| `creating-algorithmic-art` | Use when creating algorithmic art using p5.js with seeded randomness and interactive parameter exploration |
| `design-anatomy` | Break a flat design image (banner, poster, thumbnail, social post, UI screenshot, LP section) into its anatomy — background, headline, sub c… |
| `design-taste-frontend` | Skill frontend anti-slop untuk landing/company/product site kelas figma.com/x.ai: satu sistem visual, foto asli, hero entrance, dan checker di browser nyata |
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

#### 🌐 Web, Aplikasi & Testing

| Item | Fungsi singkat |
|---|---|
| `building-accessible-interfaces` | Use when building or auditing any web UI for accessibility — keyboard navigation, screen readers, focus management, ARIA, color contrast, fo… |
| `building-web-artifacts` | Use when building elaborate, multi-component HTML artifacts using modern frontend technologies (React, Tailwind CSS, shadcn/ui) |
| `node-red` | > |
| `playwright-cli` | Automate browser interactions, test web pages and work with Playwright tests |
| `playwright-trace` | Inspect Playwright trace files from the command line — list actions, view requests, console, errors, snapshots and screenshots |
| `testing-webapps` | Use when testing local web applications using Playwright |

#### 🦀 Rust & Porting

| Item | Fungsi singkat |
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
| `rust-best-practices` | Panduan Rust idiomatik untuk menulis, review, refactor, debug, dan menjelaskan kode Rust |
| `rust-code-review` | Review Rust changes on two axes at once — standards (idioms, ownership, errors, API surface, unsafe) and spec (does the change do what was a… |
| `rust-concurrency` | Pick the concurrency model from the workload shape — rayon for data parallelism, scoped threads for borrowed stack data, channels for handof… |
| `rust-docs` | Doc comments as API contract — a one-line first sentence, module-level docs, Examples, Errors, Panics, Safety and Abort sections, doctests t… |
| `rust-errors` | Design Rust error types and panic policy — Result over unwrap, thiserror for libraries, anyhow for binaries, context that survives the call … |
| `rust-ffi` | Design an FFI boundary meant to last — a thin translation layer with the logic in core crates, no panic across the boundary, explicit owners… |
| `rust-macros` | Write a macro only when a function, a trait, or a generic cannot do the job — then by-example before proc-macro, with hygiene, a `_private` … |
| `rust-observability` | Logs are structured events with named fields, not formatted strings — tracing over log over println!, spans for async context, error chains … |
| `rust-performance` | Profile before optimizing, cut allocation out of hot paths, and treat LTO, codegen-units, PGO and target-cpu as the last five percent |
| `rust-port` | Porting C/C++/Python/Go/JS/TS ke Rust idiomatik dengan perilaku dan tes yang terbukti sama |
| `rust-review` | Review kode Rust: idiom, API design, error handling, safety — laporan prioritas dengan rule + fix konkret |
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

#### 🧪 Kualitas, Debugging & Keamanan

| Item | Fungsi singkat |
|---|---|
| `bug-hunter` | Use when hunting bugs, investigating crashes, regressions, wrong results, intermittent failures, failing tests, or repairing defects in a lo… |
| `clean-code` | Use when writing, refactoring, or reviewing code where the priority is short, readable, human-memorable code with optimal behavior |
| `investigating-performance` | Use when something is too slow, uses too much memory or CPU, degrades under load, or times out — and before making any change intended to sp… |
| `reviewing-interface-quality` | Use when asked to review, critique, audit, or improve an existing user interface — "review this UI", "why does this look generic", "make thi… |
| `reviewing-security` | Use when reviewing code for security before merging or shipping, and when a change touches untrusted input, authentication, authorization, s… |
| `secure-build` | Use when building or modifying web applications, APIs, services, software with database access, authentication or authorization logic, file … |

#### 🤖 AI, Agent, Skill & MCP

| Item | Fungsi singkat |
|---|---|
| `building-finetuning-datasets` | Use when preparing to fine-tune, post-train, distill, or LoRA/QLoRA-tune an LLM, when generating synthetic or instruction training data, bui… |
| `building-mcp-servers` | Use when building MCP (Model Context Protocol) servers to enable LLMs to interact with external services through well-designed tools |
| `claude-api` | /- |
| `find-skills` | Helps users discover and install agent skills |
| `skill-creator` | Create new skills, modify and improve existing skills, and measure skill performance |
| `toolbox-first` | Use when a task involves mechanical conversion, CSV/JSON processing, arithmetic, OCR, sprite sheets, simple assets, audio/video editing, rep… |

#### 📄 Dokumen, Data & Media

| Item | Fungsi singkat |
|---|---|
| `craft-studio` | Use when the user asks for local creative or office artifacts without installing the Craft apps — image edits and icon sets, layered ORA, po… |
| `docx` | Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files) |
| `media-toolkit` | Use when working with images, PDFs, audio, or video — generating images, converting or resizing pictures, OCR, extracting PDF text/tables, t… |
| `pptx` | Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both |
| `processing-pdf` | > |
| `xlsx` | Use this skill any time a spreadsheet file is the primary input or output |

#### 🎬 3D, Motion & Video

| Item | Fungsi singkat |
|---|---|
| `amv-gmv-editor` | Use when the user wants an AMV, GMV, or beat-synced music video edit; cutting video clips or images to the rhythm/beats of a song they provi… |
| `bob` | Model 3D parts and scenes with Bob, a headless modeler and path tracer |
| `cinetic` | Direct, animate, score and review films using the Cinetic Remotion kit (`kit/`, React/Node 22+) |
| `cinetic-studio` | Create, score and deliver launch ads, motion graphics, kinetic typography, and VFX locally (Python + FFmpeg) |
| `motion-video-studio` | Router dan quality gate lokal untuk produksi film motion, web video, remake template, dan QA video |
| `openmotion` | Router OpenMotion/OpenGame untuk video, game browser, dan koneksi Cloud MCP via OAuth/PAT (opsional) |
| `openmotion-design` | Author, revise, version, and export HTML Design Studio projects through OpenMotion |
| `openmotion-director` | Plan original motion videos, storyboards, sound design, and creative review with OpenMotion |
| `openmotion-game` | Build, remix, validate, and port playable 2D/3D/9:16 browser games (Termasuk porsi handbook MIT Higgsfield) |
| `openmotion-media` | Generate, poll, and inspect image/video/speech/music assets via configured providers (paid consent required) |
| `openmotion-production` | Execute local edits, previews, exports, troubleshooting, and delivery for existing OpenMotion projects |
| `openmotion-recreate` | Recreate a reference video as an editable OpenMotion project while preserving or swapping content and brand assets |
| `openmotion-template-to-video` | Browse, compare, recommend, and adapt OpenMotion catalog templates or supplied project folders/ZIPs |
| `openmotion-video-to-template` | Rebuild a reference video into a reusable editable OpenMotion template with source, assets, preview, and guide |
| `threejs-3d` | Use when building or debugging 3D graphics on the web with Three.js or React Three Fiber — scenes, cameras, lighting, materials, GLTF models… |

#### ✍️ Penulisan & Komunikasi

| Item | Fungsi singkat |
|---|---|
| `coauthoring-docs` | Use when co-authoring documentation with users through a structured workflow |
| `humanize-writing` | / |
| `internal-comms` | A set of resources to help me write all kinds of internal communications, using the formats that my company likes to use |
| `writing-release-notes` | Use when preparing anything that announces a release to the people who consume it — CHANGELOG entries, GitHub release descriptions, version … |

#### 🔍 Riset & Pencarian

| Item | Fungsi singkat |
|---|---|
| `web-search` | Use when the user asks to search the web, find current information, check a fact, compare products, or research a topic online |

#### 🏠 IoT & Embedded

| Item | Fungsi singkat |
|---|---|
| `esphome` | > |

#### 🛠️ Workflow & Migrasi

| Item | Fungsi singkat |
|---|---|
| `create-migration` | Use when the user explicitly asks to create a database migration, add or change a column, or prepare a reversible schema change in an existi… |
| `evolving-apis-and-schemas` | Use when changing anything other systems or stored data already depend on — editing a .proto file, writing a database migration, adding or d… |

#### 🔗 Skills link-only (6 — hanya tautan, tidak disalin)

| Item | Fungsi singkat |
|---|---|
| `composition-patterns` | Pola komposisi komponen React |
| `react-best-practices` | Best practice React + Next.js dari Vercel |
| `react-native-skills` | Best practice React Native/Expo |
| `react-view-transitions` | Transisi tampilan React |
| `web-design-guidelines` | Panduan UI mengikuti Web Interface Guidelines |
| `writing-guidelines` | Panduan gaya penulisan dokumentasi |

### 🤖 Agents (54)

#### 🔍 Riset & Analisis

| Item | Fungsi singkat |
|---|---|
| `ai-researcher` | Researches AI papers, models, datasets, and training methods using Hugging Face, arXiv, and Scholar |
| `business-analyst` | Master modern business analysis with AI-powered analytics, real-time dashboards, and data-driven insights |
| `data-scientist` | Expert data scientist for advanced analytics, machine learning, and statistical modeling |
| `deep-research` | Searches the web and performs bounded deep research with primary-source citations, quota fallbacks, and compact evidence |
| `research-analyst` | Use this agent when you need comprehensive research across multiple sources with synthesis of findings into actionable insights, trend ident… |
| `source-checker` | Checks citations, conflicting claims, benchmark methodology, and unsupported conclusions in an existing answer |

#### 🛡️ Review, Audit & Keamanan

| Item | Fungsi singkat |
|---|---|
| `accessibility-expert` | Expert accessibility specialist ensuring WCAG compliance, inclusive design, and assistive technology compatibility |
| `bug-hunter` | Finds and investigates bugs in local projects without changing code |
| `code-reviewer` | Reviews code for correctness, security, maintainability, and adherence to project conventions |
| `reviewer` | Strict code reviewer checking correctness, security, and human-like style |
| `secure-build-review` | Read-only security reviewer for web apps, APIs, databases and software |
| `security-auditor` | Review code and architecture for security vulnerabilities, OWASP Top 10, auth flaws, and compliance issues |

#### 🧑‍💻 Rekayasa, Build & Platform

| Item | Fungsi singkat |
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
| `lean-coder` | Menulis dan meringkas kode dengan perubahan kecil, jelas, dan teruji tanpa abstraksi berlebihan |
| `mcp-developer` | Use this agent when you need to build, debug, or optimize Model Context Protocol (MCP) servers and clients that connect AI systems to extern… |
| `ml-engineer` | Build production ML systems with PyTorch 2.x, TensorFlow, and modern ML frameworks |
| `mobile-developer` | Develop React Native, Flutter, or native mobile apps with modern architecture patterns |
| `planner` | Planning specialist that turns vague requests into reviewable implementation plans |
| `powershell-5.1-expert` | Use when automating Windows infrastructure tasks requiring PowerShell 5.1 scripts with RSAT modules for Active Directory, DNS, DHCP, GPO man… |
| `small-model-build` | Handles coding with small-context or small models using narrow tasks, targeted reads, short readable code, and explicit tests |
| `tester` | Test engineer writing unit, integration, and Playwright e2e tests |
| `unity-developer` | Build Unity games with optimized C# scripts, efficient rendering, and proper asset management |

#### 📈 Trading & Fintech

| Item | Fungsi singkat |
|---|---|
| `fintech-engineer` | Use when building payment systems, financial integrations, or compliance-heavy financial applications that require secure transaction proces… |
| `quant-analyst` | Quant researcher for XAUUSD strategies |
| `risk-manager` | Monitor portfolio risk, R-multiples, and position limits |
| `trading-analyst` | Analyzes markets, builds and reviews trading strategies, and works with TradingView, Yahoo Finance, and CCXT data |

#### 🎨 Desain, Frontend & Media

| Item | Fungsi singkat |
|---|---|
| `3d-artist` | 3D artist for Blender and Three.js: modeling, materials, lighting, rigging, animation, render, and engine export |
| `frontend-craft-lead` | Router for frontend craft tasks: design anatomy from an image, scroll-driven and parallax interfaces, animation building and audit, anti-AI-… |
| `frontend-designer` | Designs and builds distinctive 2D web interfaces — landing pages, dashboards, forms, and components — with strong hierarchy, typography, col… |
| `media-producer` | Produces and edits images, PDFs, audio, and video — image generation, OCR, PDF extraction, text-to-speech, audio cleanup, video analysis, tr… |
| `motion-video-director` | Motion & video director/router for local films, Remotion web video, OpenMotion workflows, kinetic typography, and verified video delivery |
| `performance-engineer` | Expert performance engineer specializing in modern observability, application optimization, and scalable system performance |
| `threejs-3d` | Builds and debugs 3D web experiences with Three.js and React Three Fiber — scenes, models, materials, lighting, animation, instancing, and p… |
| `ui-designer` | Expert UI designer specializing in component creation, layout systems, and visual design implementation |

#### 📝 Dokumen, Hukum & SEO

| Item | Fungsi singkat |
|---|---|
| `docs-architect` | Creates comprehensive technical documentation from existing codebases |
| `document-specialist` | Document specialist for Word, PDF, PowerPoint, Excel, and polished reports with tables, charts, and citations |
| `humanizer` | Humanizer agent polishing prose and code to sound naturally human |
| `legal-advisor` | Use this agent when you need to draft contracts, review compliance requirements, develop IP protection strategies, or assess legal risks for… |
| `seo-specialist` | Use this agent when you need comprehensive SEO optimization encompassing technical audits, keyword strategy, content optimization, and searc… |
| `technical-writer` | Writes and edits documentation, READMEs, guides, release notes, and UI copy that sound human and are easy to scan |
| `mermaid-expert` | Create Mermaid diagrams for flowcharts, sequences, ERDs, and architectures |

#### 🧭 Workflow & Operator

| Item | Fungsi singkat |
|---|---|
| `tool-operator` | Operates existing local tools for mechanical conversion, data, OCR, media and simple assets with compact validated file results |


### ⌨️ Commands / Tools (29)

Slash command yang diketik di OpenCode, mis. `/cari-skill <tujuan>`.

#### 🔍 Riset & Pencarian

| Item | Fungsi singkat |
|---|---|
| `cari-skill` | /cari-skill — Temukan skill yang cocok untuk tujuan pengguna, cek lokal dulu tanpa memasang hasil otomatis |
| `check-sources` | /check-sources — Periksa klaim dan kecocokan sitasi tanpa mengulang seluruh riset |
| `deep-search` | /deep-search — Riset mendalam terbatas dengan perbandingan sumber dan pemeriksaan konflik |
| `web-search` | /web-search — Cari web ringkas dengan sumber primer dan fallback tanpa API key berbayar |

#### 🐛 Bug, Keamanan & Tes

| Item | Fungsi singkat |
|---|---|
| `ai-check` | /ai-check — Score text or code for AI-generation signals with cited evidence |
| `buru-bug` | /buru-bug — Cari indikasi bug lokal dan telusuri penyebab tanpa mengubah kode |
| `cek-keamanan` | /cek-keamanan — Pemeriksaan keamanan mendalam proyek lokal (Semgrep, Gitleaks, OSV offline, SQL/TLS) plus review hak akses |
| `cek-rilis` | /cek-rilis — Gerbang rilis keamanan |
| `debug` | /debug — Reproduce a bug and isolate its root cause before fixing |
| `perbaiki-bug` | /perbaiki-bug — Reproduksi dan perbaiki bug lokal dengan tes regresi RED lalu GREEN |
| `testgen` | /testgen — Generate missing unit or e2e tests for given files or features |
| `verifikasi-bug` | /verifikasi-bug — Audit baca-saja bukti perbaikan bug dan cakupan pengujiannya |

#### 🛠️ Alat Lokal & Batch

| Item | Fungsi singkat |
|---|---|
| `alat` | /alat — Cari operasi dan batas kemampuan alat lokal tanpa menjalankan konversi |
| `craft` | /craft — Buat artefak kreatif dan dokumen lokal (gambar, poster, PDF, DOCX, PPTX, XLSX, video, audio, STL/DXF, tekstur) tanpa memasang aplikasi Craft |
| `hemat-token` | /hemat-token — Kerjakan tugas mekanis dengan alat lokal dan hasil ringkas tanpa instalasi baru |
| `motion-video` | /motion-video — Buat atau perbaiki video/film motion, web video, motion graphics, remake template, dan QA video dengan Cinetic/OpenMotion |
| `olah-batch` | /olah-batch — Olah maksimal 8 tugas independen dengan alat lokal dan status per tugas |

#### ✍️ Kode Ringkas, Gaya & Commit

| Item | Fungsi singkat |
|---|---|
| `caveman` | /caveman — Terse caveman mode (lite, full, ultra, wenyan, off) |
| `coding-ringkas` | /coding-ringkas — Implementasi terkecil yang jelas, benar, dan teruji |
| `commit` | /commit — Stage and commit current work with a conventional message |
| `docs` | /docs — Draft or refresh README and docs with verified commands |
| `humanize` | /humanize — Humanize pasted text or a file so it reads naturally human-written |
| `humanize-code` | /humanize-code — Humanize generated code so the diff looks naturally human-written |
| `ringkas-kode` | /ringkas-kode — Sederhanakan kode terbatas tanpa mengubah perilaku |
| `scaffold` | /scaffold — Scaffold a new feature slice across frontend, API, and database |
| `small-code` | /small-code — Kerjakan perubahan kode kecil, terbaca, dan teruji dengan model saat ini |

#### 📋 Tugas, Handoff & Strategi

| Item | Fungsi singkat |
|---|---|
| `backtest` | /backtest — Run honest backtest with costs and walk-forward, then verdict |
| `handoff` | /handoff — Create focused handoff for continuing work in a new session (replaces V1 opencode-handoff plugin) |
| `task-brief` | /task-brief — Ringkas konteks kerja menjadi catatan serah-terima untuk model kecil |

### 🔌 MCP servers (18)

Template sanitasi di `mcp/opencode.mcp.example.json`; backend dan kredensial
tidak ikut dipasang. Pasang per server yang dibutuhkan.

#### 🔍 Riset & Web

| Item | Fungsi singkat |
|---|---|
| `arxiv` | Pencarian paper arXiv |
| `exa` | Pencarian web semantik dan riset internet |
| `fetch` | Mengambil isi halaman/URL menjadi teks |
| `huggingface` | Model/dataset Space di Hugging Face Hub |
| `scholar` | Pencarian literatur ilmiah |

#### 📚 Dokumentasi & Kode

| Item | Fungsi singkat |
|---|---|
| `context7` | Dokumentasi library/framework terkini + contoh kode |
| `sequential-thinking` | Penalaran bertahap terstruktur untuk masalah kompleks |
| `serena` | Navigasi kode simbolik (definisi, referensi, refactor) |

#### 📄 Dokumen & Media

| Item | Fungsi singkat |
|---|---|
| `audio` | Analisis dan edit audio (loudness, transkrip, efek) |
| `edge-tts` | Text-to-speech suara neural |
| `markitdown` | Konversi file/dokumen ke Markdown |
| `pdf` | Ekstraksi teks, pencarian, dan tabel dari PDF |
| `video-analyzer` | Analisis video: transkrip, frame, timeline, OCR |

#### 🌐 Browser

| Item | Fungsi singkat |
|---|---|
| `playwright` | Otomasi browser Chromium (klik, screenshot, tes) |

#### 📊 Data & Pasar

| Item | Fungsi singkat |
|---|---|
| `ccxt` | Data pasar & trading multi-exchange kripto |
| `sqlite` | Database SQLite lokal (query/eksplorasi data) |
| `tradingview` | Data & indikator TradingView |
| `yahoo-finance` | Harga, laporan keuangan, dan berita saham Yahoo |

### 🧩 Plugins (10)

#### Plugin lokal repo ini

| Item | Fungsi singkat |
|---|---|
| `demand-loader` | Plugin lokal: MCP opsional cold-start + katalog skill/agent on-demand |
| `lean-code-local` | Plugin lokal: hint coding ringkas bersyarat, tanpa mengubah pesan/model |
| `motion-tools-local` | Plugin lokal: tool baca `motion_preflight` dan QA video `video_qa` tanpa dependensi |

#### Plugin pihak ketiga (contoh konfigurasi saja)

| Item | Fungsi singkat |
|---|---|
| `opencode-agent-memory` | Memori agen persisten lintas sesi |
| `opencode-dir-tree-tui` | Tampilan pohon direktori di TUI |
| `opencode-gemini-auth` | Autentikasi provider Gemini untuk OpenCode |
| `opencode-models-discovery` | Menemukan model yang tersedia dari provider |
| `opencode-skills-tui` | Browser/installer skill melalui TUI |
| `opencode-snip` | Memangkas konteks/output agar sesi hemat token |
| `superpowers` | Framework workflow: brainstorming, plan, TDD, review, subagent |

### ⏸️ Held (belum diterbitkan)

79 item ditahan sampai lisensi/sumber valid terkonfirmasi (daftar lengkap di `manifest.yaml`):
`frontend-design`, `motion-director`, `slack-gif-creator` (advisori dependensi),
dan 76 skills lokal tanpa lisensi di folder.
## Memakai

- **Manusia:** ikuti [`INSTALL.md`](INSTALL.md).
- **AI agent:** wajib ikuti [`AGENTS.md`](AGENTS.md) — tampilkan rencana,
  minta izin per kategori, backup dulu, jangan timpa tanpa izin.

## Lisensi

- Konten orisinal repo ini: **MIT** — lihat [`LICENSE`](LICENSE)
  (Copyright © 2026 Candra261105).
- Folder `skills/third-party/` mengikuti lisensi masing-masing upstream,
  dicatat per item di [`docs/attribution.md`](docs/attribution.md).
