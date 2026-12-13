# Craft Suite capability matrix

**Status key**

- **Tested** — exercised end-to-end by `scripts/tests/test_craft.py` on this machine.
- **Partial** — a useful, honest subset; the app's defining interaction is missing.
- **Not available** — no local equivalent; the closest route is named.

The official site lists 17 first-party apps. The Craft Wiki adds StencilCraft,
LoopCraft, ArtCraft Studio, and two third-party apps. FontCraft is a companion
font manager in the Craft ecosystem (GitHub `storytold/fontcraft`) but is not on
the current wiki homepage. That reconciles to 23 entries below.

| # | App | Category | Local route | Status | Honest limit |
|---|---|---|---|---|---|
| 1 | ArtCraft Studio | AI image/video | `tools.generate_image`, `tools.generate_video` | Partial | Generation may be remote/metered; no local model or project timeline. Use only when generation is requested. |
| 2 | PhotoCraft | Image editor | `craft image` info/resize/convert/crop/rotate/watermark/icon/palette/collage; `craft layers ora` | Partial | No PSD, masks, adjustment layers, healing, liquify, brushes, or interactive canvas. |
| 3 | VectorCraft | Vector illustration | Author SVG directly; `craft render`; `craft vector qr/stencil` | Partial | No pen/node editor, boolean path operations, or smooth bitmap tracing. Block stencils only. |
| 4 | FilmCraft | Video editor | `craft media` probe/thumbnail/trim/convert/frames/gif/contact-sheet/extract-audio | Partial | No multi-clip timeline, transitions, titles, captions, speed ramps, or compositing. |
| 5 | LightCraft | Photo library/RAW | `dcraw` CLI (installed), Pillow; no catalog | Partial | No library, culling, sidecars, or develop sliders. RAW workflow is manual and untested here. |
| 6 | PdfCraft | PDF workbench | `craft pdf` info/merge/split/rotate/extract/encrypt/decrypt; `pdf` MCP for read/search/OCR/render | Tested | No form filling, annotations, redaction, or page reordering UI. |
| 7 | EffectCraft | Motion graphics/VFX | None dedicated; static composition with PIL/HTML render | Not available | No keyframes, particles, tracking, chroma key, or video compositor. |
| 8 | AniCraft | 2D vector animation | `craft media gif` from video; SVG frames | Partial | No vector timeline, tweening, rigging, or frame-by-frame editor. |
| 9 | DesignCraft | Page layout/publishing | `craft poster`, `craft render`, `craft doc md2pdf/md2html`, LibreOffice convert | Partial | No multi-page layout editor, master pages, bleeds, or print imposition. |
| 10 | FigCraft | Interface design/prototyping | Author HTML/CSS; `craft render`; Playwright MCP | Partial | No component library, constraints, variants, or clickable prototype runtime. |
| 11 | TextureCraft | 3D texture painting | `craft texture` procedural PBR maps | Partial | No 3D mesh painting, brush projection, or UV workflow. |
| 12 | MaterialCraft | Procedural materials | `craft texture` (noise/marble/wood/voronoi) | Partial | No node graph, shader preview, or arbitrary channel authoring. |
| 13 | StencilCraft | Vinyl/stencil/laser prep | `craft vector stencil`; `craft vector qr` | Partial | Axis-aligned block runs, not smooth traced cut paths, bridges, nesting, or laser kerf compensation. |
| 14 | SoundCraft | Digital audio workstation | `craft audio synth/tone/convert`; `audio` MCP analyze/process/transcribe | Partial | No recording, multitrack mixing, automation, or plugin chain. |
| 15 | LoopCraft | Pattern music workstation | `craft audio midi/synth` | Partial | Standard MIDI file only; no pattern grid, clips, instruments, or loop library. |
| 16 | WordCraft | Word processing | `craft doc md2docx/md2pdf/md2html`; LibreOffice convert | Partial | No WYSIWYG editing, tracked changes, comments, or template management. |
| 17 | GridCraft | Spreadsheets | `craft sheet` CSV/JSON→XLSX with styling/formulas/chart | Partial | No interactive formula engine, pivot tables, or multi-sheet model builder. Values calculate on open. |
| 18 | DeckCraft | Presentations | `craft slides` Markdown→PPTX | Partial | No slide editor, animations, transitions, speaker notes UI, or master editing. |
| 19 | CADCraft | CAD/drafting | `craft spatial stl/dxf` | Partial | Triangle meshes and 2D DXF only; no B-rep, STEP, constraints, dimensions, or assemblies. |
| 20 | Craft Anything | Software exploration | OpenCode coding tools, shell, Playwright | Partial | No hosted app-builder GUI; building software is normal coding work, outside this CLI. |
| 21 | SolidCraft | Parametric 3D CAD (third-party) | `craft spatial stl` primitives/extrusion | Partial | No parametric feature tree, sketches, fillets, or STEP export. |
| 22 | MailCraft | Mail/calendar/contacts/tasks (third-party) | None | Not available | No account integration, sending, scheduling, or address book locally. |
| 23 | FontCraft | Font manager (companion) | `craft font list`, `craft font specimen` | Partial | No install/activate, pairing, license audit, or library management. |

## What is genuinely tested

The automated suite covers: doctor discovery, image info/resize/convert/crop/
rotate/watermark/icons/palette/collage, poster PNG+PDF, HTML and SVG rendering,
QR, stencil render, font list/specimen, charts, Markdown→DOCX/PDF, Markdown→PPTX,
CSV→XLSX, PDF info/merge/split/rotate/extract/encrypt/decrypt, video probe/
thumbnail/trim/extract-audio/frames/GIF/contact sheet, WAV synth/tone, MIDI header,
STL cube/sphere, DXF entities, PBR texture set, ORA layers, and artifact
validation.

## Deliberate non-goals

- True layered PSD writing.
- Professional CAD B-rep/STEP or constraints.
- A MaterialCraft node graph editor.
- Interactive app editors and FigCraft prototype runtime.
- Mail/calendar/tasks integration.
- Full parity with any Craft app.

These are documented limits, not bugs to paper over. When a request requires one,
say so and offer the closest honest deliverable instead.
