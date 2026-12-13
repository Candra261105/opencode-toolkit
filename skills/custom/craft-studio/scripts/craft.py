#!/usr/bin/env python3
"""craft-studio CLI: local creative artifacts without installing the Craft apps.

Commands are deliberately explicit: every operation takes an input, writes a new
artifact (never overwriting an input), and reports what it produced.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from craftlib.common import (  # noqa: E402
    CraftError,
    guard_dir,
    guard_output,
    parse_size,
    print_json,
    require_file,
)
from craftlib import runtime  # noqa: E402


def required_modules(argv: list[str]) -> list[str]:
    if not argv or argv[0].startswith("-"):
        return []
    command = argv[0]
    sub = argv[1] if len(argv) > 1 and not argv[1].startswith("-") else ""
    if command == "slides":
        return ["pptx", "PIL"]
    if command == "sheet":
        return ["openpyxl"]
    if command == "pdf":
        return ["pypdf"]
    if command == "texture":
        return ["numpy", "PIL"]
    if command == "chart":
        return ["matplotlib", "numpy"]
    if command == "vector" and sub == "stencil":
        return ["numpy", "PIL"]
    if command == "vector" and sub == "qr":
        return ["qrcode", "PIL"]
    if command == "doc":
        return ["markdown"]
    if command in ("image", "poster", "font", "render", "layers"):
        return ["PIL"]
    return []


def emit(data: dict | None) -> None:
    if not data:
        return
    for key, value in data.items():
        if key in ("files", "pages") and isinstance(value, list):
            print(f"{key}:")
            for item in value:
                print(f"  {item}")
        elif isinstance(value, (dict, list)):
            print(f"{key}: {json.dumps(value, ensure_ascii=False)}")
        else:
            print(f"{key}: {value}")


# --------------------------------------------------------------------------- handlers

def cmd_doctor(args) -> dict | None:
    if args.json:
        print_json(runtime.doctor(json_output=True))
        return {}
    runtime.doctor(json_output=False)
    return None


def cmd_image(args) -> dict:
    from craftlib import imaging
    from craftlib.fonts import specimen as font_specimen
    from craftlib import fonts

    action = args.image_cmd
    if action == "info":
        data = imaging.info(require_file(args.path))
        if args.json:
            print_json(data)
            return {}
        return data
    if action == "resize":
        require_file(args.path)
        out = guard_output(args.out, (args.path,), args.force)
        return imaging.resize(args.path, out, args.width, args.height, args.fit)
    if action == "convert":
        require_file(args.path)
        out = guard_output(args.out, (args.path,), args.force)
        return imaging.convert(args.path, out, args.quality)
    if action == "crop":
        require_file(args.path)
        out = guard_output(args.out, (args.path,), args.force)
        from craftlib.common import parse_box

        return imaging.crop(args.path, out, parse_box(args.box))
    if action == "rotate":
        require_file(args.path)
        out = guard_output(args.out, (args.path,), args.force)
        return imaging.rotate(args.path, out, args.degrees)
    if action == "watermark":
        require_file(args.path)
        out = guard_output(args.out, (args.path,), args.force)
        return imaging.watermark(args.path, out, args.text, args.opacity)
    if action == "icon":
        require_file(args.path)
        outdir = guard_dir(args.out_dir, force=args.force, inputs=(args.path,))
        return imaging.icon_set(args.path, outdir, force=args.force)
    if action == "palette":
        require_file(args.path)
        if args.swatch and os.path.realpath(args.swatch) == os.path.realpath(args.out):
            raise CraftError("palette JSON and swatch image must be different files")
        out = guard_output(args.out, (args.path,), args.force)
        swatch = (
            guard_output(args.swatch, (args.path, args.out), args.force)
            if args.swatch else None
        )
        data = imaging.palette(args.path, args.colors, swatch)
        out.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return {"out": str(out), "colors": len(data["colors"]),
                "hex": [item["hex"] for item in data["colors"]]}
    if action == "collage":
        paths = [require_file(path) for path in args.paths]
        out = guard_output(args.out, tuple(paths), args.force)
        return imaging.collage(paths, out, args.cols, args.width, args.gap,
                               args.background)
    raise CraftError(f"unknown image action: {action}")


def cmd_poster(args) -> dict:
    from craftlib.design import poster

    if not args.title.strip():
        raise CraftError("poster title must not be empty")
    out = guard_output(args.out, (), args.force)
    pdf = guard_output(args.pdf, (args.out,), args.force) if args.pdf else None
    return poster(args.title, args.subtitle, args.footer, args.size, out, pdf,
                  args.theme, args.accent)


def cmd_render(args) -> dict:
    from craftlib.render import render

    source = require_file(args.source)
    out = guard_output(args.out, (source,), args.force)
    return render(source, out, args.width, args.height, args.full_page)


def cmd_doc(args) -> dict:
    from craftlib import office

    source = require_file(args.source)
    out = guard_output(args.out, (source,), args.force)
    action = args.doc_cmd
    if action == "md2html":
        return office.md2html(source, out, args.title, args.theme)
    if action == "md2docx":
        return office.md2docx(source, out, args.title, args.theme)
    if action == "md2pdf":
        return office.md2pdf(source, out, args.title, args.theme)
    if action == "convert":
        return office.convert(source, out)
    raise CraftError(f"unknown doc action: {action}")


def cmd_slides(args) -> dict:
    from craftlib.office import slides

    source = require_file(args.source)
    out = guard_output(args.out, (source,), args.force)
    return slides(source, out, args.theme)


def cmd_sheet(args) -> dict:
    from craftlib.office import sheet

    source = require_file(args.source)
    out = guard_output(args.out, (source,), args.force)
    return sheet(source, out, args.title, args.chart)


def cmd_pdf(args) -> dict:
    from craftlib import pdfops

    action = args.pdf_cmd
    if action == "info":
        data = pdfops.info(require_file(args.path))
        if args.json:
            print_json(data)
            return {}
        return data
    if action == "merge":
        paths = [require_file(path) for path in args.paths]
        out = guard_output(args.out, tuple(paths), args.force)
        return pdfops.merge(paths, out)
    if action == "split":
        source = require_file(args.path)
        return pdfops.split(source, args.out_dir, args.pages, args.force)
    if action == "rotate":
        source = require_file(args.path)
        out = guard_output(args.out, (source,), args.force)
        return pdfops.rotate(source, out, args.degrees, args.pages)
    if action == "extract":
        source = require_file(args.path)
        out = guard_output(args.out, (source,), args.force)
        return pdfops.extract(source, out, args.pages, args.password)
    if action == "encrypt":
        source = require_file(args.path)
        out = guard_output(args.out, (source,), args.force)
        return pdfops.encrypt(source, out, args.password)
    if action == "decrypt":
        source = require_file(args.path)
        out = guard_output(args.out, (source,), args.force)
        return pdfops.decrypt(source, out, args.password)
    raise CraftError(f"unknown pdf action: {action}")


def cmd_media(args) -> dict:
    from craftlib import media

    action = args.media_cmd
    source = require_file(args.path)
    if action == "probe":
        data = media.probe(source)
        if args.json:
            print_json(data)
            return {}
        return data
    if action == "thumbnail":
        out = guard_output(args.out, (source,), args.force)
        return media.thumbnail(source, out, args.time, args.width)
    if action == "trim":
        out = guard_output(args.out, (source,), args.force)
        return media.trim(source, out, args.start, args.duration, args.copy)
    if action == "extract-audio":
        out = guard_output(args.out, (source,), args.force)
        return media.extract_audio(source, out)
    if action == "convert":
        out = guard_output(args.out, (source,), args.force)
        return media.convert(source, out, args.width, args.crf)
    if action == "frames":
        return media.frames(source, args.out_dir, args.fps, args.width, args.force)
    if action == "gif":
        out = guard_output(args.out, (source,), args.force)
        return media.gif(source, out, args.start, args.duration, args.fps, args.width)
    if action == "contact-sheet":
        out = guard_output(args.out, (source,), args.force)
        return media.contact_sheet(source, out, args.columns, args.rows, args.width)
    raise CraftError(f"unknown media action: {action}")


def cmd_audio(args) -> dict:
    from craftlib import audio

    action = args.audio_cmd
    if action == "synth":
        out = guard_output(args.out, (), args.force)
        return audio.synth(args.notes, out, args.wave, args.bpm)
    if action == "tone":
        out = guard_output(args.out, (), args.force)
        return audio.tone(args.freq, args.duration, out, args.wave)
    if action == "midi":
        out = guard_output(args.out, (), args.force)
        return audio.midi(args.notes, out, args.bpm)
    if action == "convert":
        source = require_file(args.source)
        out = guard_output(args.out, (source,), args.force)
        return audio.convert(source, out, args.loudnorm)
    raise CraftError(f"unknown audio action: {action}")


def cmd_spatial(args) -> dict:
    from craftlib import spatial

    action = args.spatial_cmd
    if action == "stl":
        out = guard_output(args.out, (), args.force)
        return spatial.stl(args.shape, out, args.size, args.height, args.segments,
                           args.rings, args.polygon)
    if action == "dxf":
        out = guard_output(args.out, (), args.force)
        return spatial.dxf(out, args.line, args.circle, args.polygon, args.text,
                           args.rect)
    raise CraftError(f"unknown spatial action: {action}")


def cmd_texture(args) -> dict:
    from craftlib.texture import texture_set

    outdir = guard_dir(args.out_dir, force=args.force)
    return texture_set(outdir, args.size, args.type, args.seed, args.normal_strength)


def cmd_layers(args) -> dict:
    from craftlib.layers import ora

    if args.layers_cmd != "ora":
        raise CraftError(f"unknown layers action: {args.layers_cmd}")
    inputs = []
    for spec in args.layer:
        inputs.append(spec.split("=", 1)[-1])
    out = guard_output(args.out, tuple(inputs), args.force)
    return ora(args.layer, out, args.canvas)


def cmd_font(args) -> dict:
    from craftlib import fonts

    if args.font_cmd == "list":
        data = {"fonts": fonts.list_families()}
        if args.json:
            print_json(data)
            return {}
        return {"count": len(data["fonts"]), "fonts": data["fonts"]}
    if args.font_cmd == "specimen":
        out = guard_output(args.out, (), args.force)
        path = fonts.specimen(args.font, out, args.text, args.dark)
        return {"out": str(out), "font": args.font, "file": path,
                "bytes": out.stat().st_size}
    raise CraftError(f"unknown font action: {args.font_cmd}")


def cmd_chart(args) -> dict:
    from craftlib.design import chart

    source = require_file(args.source)
    out = guard_output(args.out, (source,), args.force)
    return chart(source, out, args.type, args.x, args.y, args.title, args.theme)


def cmd_vector(args) -> dict:
    from craftlib import imaging

    if args.vector_cmd == "qr":
        if not args.text.strip():
            raise CraftError("QR text must not be empty")
        out = guard_output(args.out, (), args.force)
        return imaging.qr(args.text, out, args.size)
    if args.vector_cmd == "stencil":
        source = require_file(args.path)
        out = guard_output(args.out, (source,), args.force)
        return imaging.stencil(source, out, args.threshold, args.levels,
                               args.max_width, args.color)
    raise CraftError(f"unknown vector action: {args.vector_cmd}")


def cmd_validate(args) -> dict:
    from craftlib.validate import validate

    try:
        data = validate(Path(args.path))
    except CraftError as exc:
        if args.json:
            print_json({"ok": False, "path": str(args.path), "error": str(exc)})
            raise SystemExit(exc.exit_code)
        raise
    if args.json:
        print_json(data)
        return {}
    return data


# --------------------------------------------------------------------------- parser

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="craft",
        description="Local creative, office, media, PDF, and CAD artifact builder.",
    )
    parser.add_argument("--version", action="version", version="craft-studio 1.0")
    sub = parser.add_subparsers(dest="cmd", required=True)

    doctor = sub.add_parser("doctor", help="report local tools and Python runtimes")
    doctor.add_argument("--json", action="store_true")
    doctor.set_defaults(handler=cmd_doctor)

    image = sub.add_parser("image", help="edit raster images")
    image_sub = image.add_subparsers(dest="image_cmd", required=True)

    info = image_sub.add_parser("info")
    info.add_argument("path")
    info.add_argument("--json", action="store_true")
    info.set_defaults(handler=cmd_image)

    resize = image_sub.add_parser("resize")
    resize.add_argument("path")
    resize.add_argument("--width", type=int)
    resize.add_argument("--height", type=int)
    resize.add_argument("--fit", choices=("contain", "cover", "stretch"), default="contain")
    resize.add_argument("--out", required=True)
    resize.add_argument("--force", action="store_true")
    resize.set_defaults(handler=cmd_image)

    convert = image_sub.add_parser("convert")
    convert.add_argument("path")
    convert.add_argument("--out", required=True)
    convert.add_argument("--quality", type=int, default=90)
    convert.add_argument("--force", action="store_true")
    convert.set_defaults(handler=cmd_image)

    crop = image_sub.add_parser("crop")
    crop.add_argument("path")
    crop.add_argument("--box", required=True, help="LEFT,TOP,RIGHT,BOTTOM")
    crop.add_argument("--out", required=True)
    crop.add_argument("--force", action="store_true")
    crop.set_defaults(handler=cmd_image)

    rotate = image_sub.add_parser("rotate")
    rotate.add_argument("path")
    rotate.add_argument("--degrees", type=float, required=True)
    rotate.add_argument("--out", required=True)
    rotate.add_argument("--force", action="store_true")
    rotate.set_defaults(handler=cmd_image)

    watermark = image_sub.add_parser("watermark")
    watermark.add_argument("path")
    watermark.add_argument("--text", required=True)
    watermark.add_argument("--opacity", type=int, default=150)
    watermark.add_argument("--out", required=True)
    watermark.add_argument("--force", action="store_true")
    watermark.set_defaults(handler=cmd_image)

    icon = image_sub.add_parser("icon")
    icon.add_argument("path")
    icon.add_argument("--out-dir", required=True)
    icon.add_argument("--force", action="store_true")
    icon.set_defaults(handler=cmd_image)

    palette = image_sub.add_parser("palette")
    palette.add_argument("path")
    palette.add_argument("--colors", type=int, default=6)
    palette.add_argument("--out", required=True)
    palette.add_argument("--swatch")
    palette.add_argument("--force", action="store_true")
    palette.set_defaults(handler=cmd_image)

    collage = image_sub.add_parser("collage")
    collage.add_argument("paths", nargs="+")
    collage.add_argument("--cols", type=int, default=3)
    collage.add_argument("--width", type=int, default=1200)
    collage.add_argument("--gap", type=int, default=12)
    collage.add_argument("--background", default="#101722")
    collage.add_argument("--out", required=True)
    collage.add_argument("--force", action="store_true")
    collage.set_defaults(handler=cmd_image)

    poster = sub.add_parser("poster", help="generate a typographic poster PNG/PDF")
    poster.add_argument("--title", required=True)
    poster.add_argument("--subtitle")
    poster.add_argument("--footer")
    poster.add_argument("--size", default="1080x1350")
    poster.add_argument("--theme", choices=("midnight", "paper", "ember", "forest"),
                        default="midnight")
    poster.add_argument("--accent")
    poster.add_argument("--out", required=True)
    poster.add_argument("--pdf")
    poster.add_argument("--force", action="store_true")
    poster.set_defaults(handler=cmd_poster)

    render = sub.add_parser("render", help="screenshot HTML/SVG or print it to PDF")
    render.add_argument("source")
    render.add_argument("--out", required=True)
    render.add_argument("--width", type=int)
    render.add_argument("--height", type=int)
    render.add_argument("--full-page", action="store_true")
    render.add_argument("--force", action="store_true")
    render.set_defaults(handler=cmd_render)

    doc = sub.add_parser("doc", help="Markdown to HTML/DOCX/PDF and LibreOffice convert")
    doc_sub = doc.add_subparsers(dest="doc_cmd", required=True)
    for name, title in (("md2html", True), ("md2docx", True), ("md2pdf", True)):
        node = doc_sub.add_parser(name)
        node.add_argument("source")
        node.add_argument("--out", required=True)
        if title:
            node.add_argument("--title")
        node.add_argument("--theme", choices=("light", "dark"), default="light")
        node.add_argument("--force", action="store_true")
        node.set_defaults(handler=cmd_doc)
    doc_convert = doc_sub.add_parser("convert")
    doc_convert.add_argument("source")
    doc_convert.add_argument("--out", required=True)
    doc_convert.add_argument("--force", action="store_true")
    doc_convert.set_defaults(handler=cmd_doc)

    slides = sub.add_parser("slides", help="Markdown to a designed PPTX deck")
    slides.add_argument("source")
    slides.add_argument("--out", required=True)
    slides.add_argument("--theme", choices=("dark", "light"), default="dark")
    slides.add_argument("--force", action="store_true")
    slides.set_defaults(handler=cmd_slides)

    sheet = sub.add_parser("sheet", help="CSV/JSON to a styled XLSX workbook")
    sheet.add_argument("source")
    sheet.add_argument("--out", required=True)
    sheet.add_argument("--title")
    sheet.add_argument("--chart", choices=("bar", "line"))
    sheet.add_argument("--force", action="store_true")
    sheet.set_defaults(handler=cmd_sheet)

    pdf = sub.add_parser("pdf", help="merge, split, rotate, extract, encrypt PDFs")
    pdf_sub = pdf.add_subparsers(dest="pdf_cmd", required=True)
    pdf_info = pdf_sub.add_parser("info")
    pdf_info.add_argument("path")
    pdf_info.add_argument("--json", action="store_true")
    pdf_info.set_defaults(handler=cmd_pdf)
    pdf_merge = pdf_sub.add_parser("merge")
    pdf_merge.add_argument("paths", nargs="+")
    pdf_merge.add_argument("--out", required=True)
    pdf_merge.add_argument("--force", action="store_true")
    pdf_merge.set_defaults(handler=cmd_pdf)
    pdf_split = pdf_sub.add_parser("split")
    pdf_split.add_argument("path")
    pdf_split.add_argument("--out-dir", required=True)
    pdf_split.add_argument("--pages")
    pdf_split.add_argument("--force", action="store_true")
    pdf_split.set_defaults(handler=cmd_pdf)
    pdf_rotate = pdf_sub.add_parser("rotate")
    pdf_rotate.add_argument("path")
    pdf_rotate.add_argument("--degrees", type=int, required=True)
    pdf_rotate.add_argument("--pages")
    pdf_rotate.add_argument("--out", required=True)
    pdf_rotate.add_argument("--force", action="store_true")
    pdf_rotate.set_defaults(handler=cmd_pdf)
    pdf_extract = pdf_sub.add_parser("extract")
    pdf_extract.add_argument("path")
    pdf_extract.add_argument("--pages")
    pdf_extract.add_argument("--password")
    pdf_extract.add_argument("--out", required=True)
    pdf_extract.add_argument("--force", action="store_true")
    pdf_extract.set_defaults(handler=cmd_pdf)
    for action in ("encrypt", "decrypt"):
        node = pdf_sub.add_parser(action)
        node.add_argument("path")
        node.add_argument("--password", required=True)
        node.add_argument("--out", required=True)
        node.add_argument("--force", action="store_true")
        node.set_defaults(handler=cmd_pdf)

    media = sub.add_parser("media", help="probe, thumbnail, trim, frames, GIF, audio")
    media_sub = media.add_subparsers(dest="media_cmd", required=True)
    media_probe = media_sub.add_parser("probe")
    media_probe.add_argument("path")
    media_probe.add_argument("--json", action="store_true")
    media_probe.set_defaults(handler=cmd_media)
    media_thumb = media_sub.add_parser("thumbnail")
    media_thumb.add_argument("path")
    media_thumb.add_argument("--time", type=float, default=1.0)
    media_thumb.add_argument("--width", type=int)
    media_thumb.add_argument("--out", required=True)
    media_thumb.add_argument("--force", action="store_true")
    media_thumb.set_defaults(handler=cmd_media)
    media_trim = media_sub.add_parser("trim")
    media_trim.add_argument("path")
    media_trim.add_argument("--start", type=float, default=0.0)
    media_trim.add_argument("--duration", type=float, required=True)
    media_trim.add_argument("--copy", action="store_true")
    media_trim.add_argument("--out", required=True)
    media_trim.add_argument("--force", action="store_true")
    media_trim.set_defaults(handler=cmd_media)
    media_audio = media_sub.add_parser("extract-audio")
    media_audio.add_argument("path")
    media_audio.add_argument("--out", required=True)
    media_audio.add_argument("--force", action="store_true")
    media_audio.set_defaults(handler=cmd_media)
    media_convert = media_sub.add_parser("convert")
    media_convert.add_argument("path")
    media_convert.add_argument("--width", type=int)
    media_convert.add_argument("--crf", type=int, default=20)
    media_convert.add_argument("--out", required=True)
    media_convert.add_argument("--force", action="store_true")
    media_convert.set_defaults(handler=cmd_media)
    media_frames = media_sub.add_parser("frames")
    media_frames.add_argument("path")
    media_frames.add_argument("--fps", type=float, default=1.0)
    media_frames.add_argument("--width", type=int)
    media_frames.add_argument("--out-dir", required=True)
    media_frames.add_argument("--force", action="store_true")
    media_frames.set_defaults(handler=cmd_media)
    media_gif = media_sub.add_parser("gif")
    media_gif.add_argument("path")
    media_gif.add_argument("--start", type=float, default=0.0)
    media_gif.add_argument("--duration", type=float, default=3.0)
    media_gif.add_argument("--fps", type=int, default=12)
    media_gif.add_argument("--width", type=int, default=640)
    media_gif.add_argument("--out", required=True)
    media_gif.add_argument("--force", action="store_true")
    media_gif.set_defaults(handler=cmd_media)
    media_contact = media_sub.add_parser("contact-sheet")
    media_contact.add_argument("path")
    media_contact.add_argument("--columns", type=int, default=4)
    media_contact.add_argument("--rows", type=int, default=3)
    media_contact.add_argument("--width", type=int, default=320)
    media_contact.add_argument("--out", required=True)
    media_contact.add_argument("--force", action="store_true")
    media_contact.set_defaults(handler=cmd_media)

    audio = sub.add_parser("audio", help="synthesize WAV and write Standard MIDI")
    audio_sub = audio.add_subparsers(dest="audio_cmd", required=True)
    audio_synth = audio_sub.add_parser("synth")
    audio_synth.add_argument("--notes", required=True,
                             help="C4:0.5,E4:0.5,G4:1 or chords C4+E4+G4:1")
    audio_synth.add_argument("--wave", choices=("sine", "square", "triangle", "saw"),
                             default="sine")
    audio_synth.add_argument("--bpm", type=float)
    audio_synth.add_argument("--out", required=True)
    audio_synth.add_argument("--force", action="store_true")
    audio_synth.set_defaults(handler=cmd_audio)
    audio_tone = audio_sub.add_parser("tone")
    audio_tone.add_argument("--freq", type=float, default=440.0)
    audio_tone.add_argument("--duration", type=float, default=1.0)
    audio_tone.add_argument("--wave", choices=("sine", "square", "triangle", "saw"),
                            default="sine")
    audio_tone.add_argument("--out", required=True)
    audio_tone.add_argument("--force", action="store_true")
    audio_tone.set_defaults(handler=cmd_audio)
    audio_midi = audio_sub.add_parser("midi")
    audio_midi.add_argument("--notes", required=True)
    audio_midi.add_argument("--bpm", type=float, default=120.0)
    audio_midi.add_argument("--out", required=True)
    audio_midi.add_argument("--force", action="store_true")
    audio_midi.set_defaults(handler=cmd_audio)
    audio_convert = audio_sub.add_parser("convert")
    audio_convert.add_argument("source")
    audio_convert.add_argument("--loudnorm", action="store_true")
    audio_convert.add_argument("--out", required=True)
    audio_convert.add_argument("--force", action="store_true")
    audio_convert.set_defaults(handler=cmd_audio)

    spatial = sub.add_parser("spatial", help="binary STL meshes and ASCII DXF")
    spatial_sub = spatial.add_subparsers(dest="spatial_cmd", required=True)
    spatial_stl = spatial_sub.add_parser("stl")
    spatial_stl.add_argument("--shape", choices=("cube", "sphere", "cylinder", "cone",
                                                 "extrude"), default="cube")
    spatial_stl.add_argument("--size", type=float, default=20.0)
    spatial_stl.add_argument("--height", type=float)
    spatial_stl.add_argument("--segments", type=int, default=24)
    spatial_stl.add_argument("--rings", type=int)
    spatial_stl.add_argument("--polygon")
    spatial_stl.add_argument("--out", required=True)
    spatial_stl.add_argument("--force", action="store_true")
    spatial_stl.set_defaults(handler=cmd_spatial)
    spatial_dxf = spatial_sub.add_parser("dxf")
    spatial_dxf.add_argument("--line", action="append")
    spatial_dxf.add_argument("--circle", action="append")
    spatial_dxf.add_argument("--polygon", action="append")
    spatial_dxf.add_argument("--rect", action="append")
    spatial_dxf.add_argument("--text", action="append")
    spatial_dxf.add_argument("--out", required=True)
    spatial_dxf.add_argument("--force", action="store_true")
    spatial_dxf.set_defaults(handler=cmd_spatial)

    texture = sub.add_parser("texture", help="generate a procedural PBR texture set")
    texture.add_argument("--out-dir", required=True)
    texture.add_argument("--size", type=int, default=512)
    texture.add_argument("--type", choices=("noise", "marble", "wood", "voronoi"),
                         default="noise")
    texture.add_argument("--seed", type=int, default=7)
    texture.add_argument("--normal-strength", type=float, default=2.5)
    texture.add_argument("--force", action="store_true")
    texture.set_defaults(handler=cmd_texture)

    layers = sub.add_parser("layers", help="write layered OpenRaster (.ora) documents")
    layers_sub = layers.add_subparsers(dest="layers_cmd", required=True)
    layers_ora = layers_sub.add_parser("ora")
    layers_ora.add_argument("--layer", action="append", required=True,
                            help="Name=path.png (repeatable)")
    layers_ora.add_argument("--canvas", help="WIDTHxHEIGHT; default is layer bounds")
    layers_ora.add_argument("--out", required=True)
    layers_ora.add_argument("--force", action="store_true")
    layers_ora.set_defaults(handler=cmd_layers)

    font = sub.add_parser("font", help="list font families and render specimens")
    font_sub = font.add_subparsers(dest="font_cmd", required=True)
    font_list = font_sub.add_parser("list")
    font_list.add_argument("--json", action="store_true")
    font_list.set_defaults(handler=cmd_font)
    font_spec = font_sub.add_parser("specimen")
    font_spec.add_argument("--font", default="DejaVu Sans")
    font_spec.add_argument("--text", default="Craft Studio")
    font_spec.add_argument("--dark", action="store_true")
    font_spec.add_argument("--out", required=True)
    font_spec.add_argument("--force", action="store_true")
    font_spec.set_defaults(handler=cmd_font)

    chart = sub.add_parser("chart", help="render CSV/JSON data as a chart PNG")
    chart.add_argument("source")
    chart.add_argument("--type", choices=("bar", "line", "pie", "scatter"), default="bar")
    chart.add_argument("--x")
    chart.add_argument("--y")
    chart.add_argument("--title")
    chart.add_argument("--theme", choices=("dark", "light"), default="dark")
    chart.add_argument("--out", required=True)
    chart.add_argument("--force", action="store_true")
    chart.set_defaults(handler=cmd_chart)

    vector = sub.add_parser("vector", help="QR codes and block-stencil SVG")
    vector_sub = vector.add_subparsers(dest="vector_cmd", required=True)
    vector_qr = vector_sub.add_parser("qr")
    vector_qr.add_argument("--text", required=True)
    vector_qr.add_argument("--size", type=int)
    vector_qr.add_argument("--out", required=True)
    vector_qr.add_argument("--force", action="store_true")
    vector_qr.set_defaults(handler=cmd_vector)
    vector_stencil = vector_sub.add_parser("stencil")
    vector_stencil.add_argument("path")
    vector_stencil.add_argument("--threshold", type=int, default=128)
    vector_stencil.add_argument("--levels", type=int, default=1)
    vector_stencil.add_argument("--max-width", type=int, default=240)
    vector_stencil.add_argument("--color", default="#111111")
    vector_stencil.add_argument("--out", required=True)
    vector_stencil.add_argument("--force", action="store_true")
    vector_stencil.set_defaults(handler=cmd_vector)

    validate = sub.add_parser("validate", help="verify an artifact can be reopened")
    validate.add_argument("path")
    validate.add_argument("--json", action="store_true")
    validate.set_defaults(handler=cmd_validate)

    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    os.environ.setdefault("CRAFT_SCRIPT", str(Path(__file__).resolve()))
    try:
        modules = required_modules(argv)
        if modules:
            runtime.ensure_modules(modules)
        parser = build_parser()
        args = parser.parse_args(argv)
        data = args.handler(args)
        emit(data)
        return 0
    except CraftError as exc:
        print(f"error: {exc}", file=sys.stderr)
        if "--json" in argv:
            print_json({"ok": False, "error": str(exc)})
        return exc.exit_code
    except KeyboardInterrupt:
        print("error: interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
