#!/usr/bin/env python3
"""replica-gate: one-shot preflight and install doctor for Replica in OpenCode.

Standard library only. No network access. Reads local project artifacts in
replica/ and runs the installed Replica Python tools without a shell.

Usage:
  replica-gate [project_root] [--json] [--web-only]
  replica-gate --doctor [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

UPSTREAM_SKILLS = [
    "replica-recon",
    "replica-architect",
    "replica-design",
    "replica-build",
    "replica-backend",
    "replica-test",
    "replica-diff",
    "replica-entrepreneur",
    "replica-brand",
    "replica-launch",
    "replica-deploy",
]
ORCHESTRATOR = "replica-orchestrator"
ALL_SKILLS = UPSTREAM_SKILLS + [ORCHESTRATOR]
TOOLS = {
    "parity": ("replica-diff", "parity.py"),
    "contrast": ("replica-design", "contrast.py"),
    "sweep": ("replica-brand", "sweep.py"),
    "listing": ("replica-launch", "listing.py"),
    "imgdiff": ("replica-diff", "imgdiff.py"),
    "reviews": ("replica-entrepreneur", "reviews.py"),
}

# (relative path under replica/, label, required, suggested next slash command)
ARTIFACTS = [
    ("recon.md", "Peta recon", True, "/replica-recon"),
    ("features.csv", "Matriks fitur", True, "/replica-recon"),
    ("architecture.md", "Arsitektur & skema", True, "/replica-architect"),
    ("design/tokens.json", "Design tokens", True, "/replica-design"),
    ("build-log.md", "Build log", False, "/replica-build"),
    ("backend.md", "Checklist backend", False, "/replica-backend"),
    ("test-plan.md", "Rencana test", True, "/replica-test"),
    ("bugs.md", "Laporan bug", True, "/replica-test"),
    ("feedback.md", "Riset feedback pengguna", True, "/replica-entrepreneur"),
    ("fixes.md", "Rencana perbaikan & angle", True, "/replica-entrepreneur"),
    ("brand.md", "Brief brand", True, "/replica-brand"),
    ("brand.json", "Config sweep/listing", True, "/replica-brand"),
    ("launch/listing.json", "Listing App Store/Play", True, "/replica-launch"),
    ("launch/landing.md", "Landing page brief", False, "/replica-launch"),
    ("parity.md", "Laporan parity", False, "/replica-diff"),
    ("deploy.md", "Checklist deploy", False, "/replica-deploy"),
    ("reviews.csv", "Data review mentah", False, "/replica-entrepreneur"),
]

MANUAL_CHECKS = [
    "Jalankan test suite proyek dan pastikan semua lulus.",
    "Jalankan build produksi dan pastikan berhasil.",
    "Pastikan privacy policy & terms live, cookie consent bila perlu, dan hapus akun berfungsi.",
    "Pastikan favicon, title, OG image, email, dan ikon aplikasi milik brand sendiri.",
]


def skills_root() -> Path:
    """Find the installed skills directory containing replica-* folders."""
    here = Path(__file__).resolve()
    # <skills>/replica-orchestrator/scripts/replica_gate.py -> parents[2]
    if len(here.parents) > 2:
        candidate = here.parents[2]
        if (candidate / "replica-recon" / "SKILL.md").is_file():
            return candidate
    env = os.environ.get("REPLICA_SKILLS_DIR")
    if env:
        return Path(env).expanduser().resolve()
    default = Path.home() / ".config" / "opencode" / "skills"
    if (default / "replica-recon" / "SKILL.md").is_file():
        return default
    return default


def run_tool(root: Path, key: str, args: list[str], timeout: int = 30):
    """Run one installed Replica tool and return (proc, error_message)."""
    folder, filename = TOOLS[key]
    script = root / folder / filename
    if not script.is_file():
        return None, f"tool tidak ditemukan: {script}"
    cmd = [sys.executable, str(script)] + args
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(Path.cwd()),
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    return proc, None


def load_json_output(proc):
    try:
        return json.loads(proc.stdout), None
    except (ValueError, TypeError) as exc:
        detail = (proc.stderr or proc.stdout or "").strip()
        return None, f"output bukan JSON ({exc}): {detail[:300]}"


def check_parity(root: Path, repdir: Path) -> dict:
    matrix = repdir / "features.csv"
    if not matrix.is_file() or matrix.stat().st_size == 0:
        return {
            "id": "parity",
            "label": "Parity fitur",
            "status": "missing",
            "summary": "replica/features.csv belum ada",
        }
    proc, err = run_tool(root, "parity", [str(matrix), "--json"])
    if err:
        return {"id": "parity", "label": "Parity fitur", "status": "fail", "summary": err}
    data, jerr = load_json_output(proc)
    if data is None:
        return {
            "id": "parity",
            "label": "Parity fitur",
            "status": "fail",
            "summary": f"parity.py gagal (exit {proc.returncode}): {jerr}",
        }
    done = int(data.get("must_have_done", 0))
    total = int(data.get("must_have_total", 0))
    missing = data.get("missing_must") or [
        m for m in data.get("missing", []) if str(m.get("priority", "")).lower() == "must"
    ]
    ok = done == total
    details = []
    for m in missing[:8]:
        if isinstance(m, dict):
            details.append(f"{m.get('feature', '?')} [{m.get('area', '-')}]")
        else:
            details.append(str(m))
    summary = (
        f"skor {data.get('overall', data.get('feature_score', 0))}/100 | "
        f"must-have {done}/{total} selesai"
    )
    if not ok:
        summary += f" | {total - done} must-have kurang"
    return {
        "id": "parity",
        "label": "Parity fitur",
        "status": "pass" if ok else "fail",
        "summary": summary,
        "details": details,
        "data": {
            "overall": data.get("overall"),
            "feature_score": data.get("feature_score"),
            "must_have_done": done,
            "must_have_total": total,
            "missing_count": len(data.get("missing", [])),
        },
    }


def parse_open_critical_bugs(text: str):
    """Return (open_critical, total_blocks, unparsed_blocks) from bugs.md."""
    blocks = re.split(r"(?m)^(?=###\s+)", text)
    parsed = 0
    open_critical = []
    for block in blocks:
        if not block.strip():
            continue
        head = re.search(r"(?m)^###\s+(.+)$", block)
        if not head:
            continue
        parsed += 1
        sev_m = re.search(r"(?im)^\s*[-*]?\s*Severity\s*:\s*([^\n]+)", block)
        stat_m = re.search(r"(?im)^\s*[-*]?\s*Status\s*:\s*([^\n]+)", block)
        if not sev_m:
            continue
        sev_raw = sev_m.group(1).strip().upper()
        sev = re.match(r"(S[1-4])", sev_raw)
        if not sev:
            continue
        sev = sev.group(1)
        if sev not in ("S1", "S2"):
            continue
        status = stat_m.group(1).strip().lower() if stat_m else ""
        # Missing status is treated conservatively as still open.
        if not status or status.startswith("open"):
            open_critical.append(f"{head.group(1).strip()} [{sev}]")
    return open_critical, parsed


def check_bugs(repdir: Path) -> dict:
    bugs = repdir / "bugs.md"
    if not bugs.is_file() or bugs.stat().st_size == 0:
        return {
            "id": "bugs",
            "label": "Bug kritis",
            "status": "missing",
            "summary": "replica/bugs.md belum ada",
        }
    try:
        text = bugs.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"id": "bugs", "label": "Bug kritis", "status": "fail", "summary": str(exc)}
    open_critical, parsed = parse_open_critical_bugs(text)
    if parsed == 0:
        return {
            "id": "bugs",
            "label": "Bug kritis",
            "status": "warn",
            "summary": "replica/bugs.md ada tetapi tidak ada blok '### BUG-...' yang terbaca; cek manual S1/S2",
        }
    if open_critical:
        return {
            "id": "bugs",
            "label": "Bug kritis",
            "status": "fail",
            "summary": f"{len(open_critical)} bug S1/S2 masih open",
            "details": open_critical[:8],
            "data": {"open_critical": len(open_critical), "blocks": parsed},
        }
    return {
        "id": "bugs",
        "label": "Bug kritis",
        "status": "pass",
        "summary": f"tidak ada S1/S2 terbuka ({parsed} blok bug terbaca)",
        "data": {"open_critical": 0, "blocks": parsed},
    }


def check_contrast(root: Path, repdir: Path) -> dict:
    tokens = repdir / "design" / "tokens.json"
    if not tokens.is_file() or tokens.stat().st_size == 0:
        return {
            "id": "contrast",
            "label": "Kontras desain",
            "status": "missing",
            "summary": "replica/design/tokens.json belum ada",
        }
    proc, err = run_tool(root, "contrast", [str(tokens), "--json"])
    if err:
        return {"id": "contrast", "label": "Kontras desain", "status": "fail", "summary": err}
    rows, jerr = load_json_output(proc)
    if rows is None or not isinstance(rows, list):
        detail = jerr or (proc.stderr or "").strip()[:300]
        return {
            "id": "contrast",
            "label": "Kontras desain",
            "status": "fail",
            "summary": f"contrast.py gagal (exit {proc.returncode}): {detail}",
        }
    failures = [r for r in rows if "error" in r or not r.get("aa")]
    details = []
    for r in failures[:8]:
        if "error" in r:
            details.append(f"{r.get('fg')} on {r.get('bg')}: {r['error']}")
        else:
            details.append(
                f"{r.get('fg')} on {r.get('bg')} ({r.get('size', 'normal')}): "
                f"{r.get('ratio')}:1 < AA"
            )
    return {
        "id": "contrast",
        "label": "Kontras desain",
        "status": "pass" if not failures else "fail",
        "summary": f"{len(rows)} pasang, {len(failures)} gagal AA",
        "details": details,
        "data": {"pairs": len(rows), "failures": len(failures)},
    }


def read_json_file(path: Path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except (OSError, ValueError) as exc:
        return None, str(exc)


def check_brand(project: Path, root: Path, repdir: Path) -> dict:
    brand = repdir / "brand.json"
    if not brand.is_file() or brand.stat().st_size == 0:
        return {
            "id": "brand",
            "label": "Rebrand sweep",
            "status": "missing",
            "summary": "replica/brand.json belum ada",
        }
    cfg, err = read_json_file(brand)
    if err is not None or not isinstance(cfg, dict):
        return {
            "id": "brand",
            "label": "Rebrand sweep",
            "status": "fail",
            "summary": f"replica/brand.json tidak valid: {err or 'harus object JSON'}",
        }
    proc, terr = run_tool(
        root, "sweep", [str(project), "--config", str(brand), "--json"]
    )
    if terr:
        return {"id": "brand", "label": "Rebrand sweep", "status": "fail", "summary": terr}
    hits, jerr = load_json_output(proc)
    if hits is None or not isinstance(hits, list):
        detail = jerr or (proc.stderr or "").strip()[:300]
        return {
            "id": "brand",
            "label": "Rebrand sweep",
            "status": "fail",
            "summary": f"sweep.py gagal (exit {proc.returncode}): {detail}",
        }
    details = []
    for h in hits[:8]:
        loc = h.get("file", "?")
        if h.get("line"):
            loc += f":{h['line']}"
        details.append(f"{h.get('kind', '?')} {h.get('match', '?')} @ {loc}")
    return {
        "id": "brand",
        "label": "Rebrand sweep",
        "status": "pass" if not hits else "fail",
        "summary": "bersih" if not hits else f"{len(hits)} hit sisa aplikasi asli",
        "details": details,
        "data": {"hits": len(hits)},
    }


def check_listing(root: Path, repdir: Path, web_only: bool) -> dict:
    if web_only:
        return {
            "id": "listing",
            "label": "Listing store",
            "status": "skip",
            "summary": "dilewati (--web-only)",
        }
    listing = repdir / "launch" / "listing.json"
    if not listing.is_file() or listing.stat().st_size == 0:
        return {
            "id": "listing",
            "label": "Listing store",
            "status": "missing",
            "summary": "replica/launch/listing.json belum ada",
        }
    data, err = read_json_file(listing)
    if err is not None or not isinstance(data, dict):
        return {
            "id": "listing",
            "label": "Listing store",
            "status": "fail",
            "summary": f"listing.json tidak valid: {err or 'harus object JSON'}",
        }
    args = [str(listing), "--json"]
    # Combine avoid names from brand.json and listing.json so both are checked.
    avoid = []
    brand = repdir / "brand.json"
    if brand.is_file():
        cfg, _ = read_json_file(brand)
        if isinstance(cfg, dict):
            avoid.extend(str(x) for x in (cfg.get("avoid") or []) if str(x).strip())
    avoid.extend(str(x) for x in (data.get("avoid") or []) if str(x).strip())
    avoid = list(dict.fromkeys(avoid))
    if avoid:
        args += ["--avoid", ",".join(avoid)]
    proc, terr = run_tool(root, "listing", args)
    if terr:
        return {"id": "listing", "label": "Listing store", "status": "fail", "summary": terr}
    issues, jerr = load_json_output(proc)
    if issues is None or not isinstance(issues, list):
        detail = jerr or (proc.stderr or "").strip()[:300]
        return {
            "id": "listing",
            "label": "Listing store",
            "status": "fail",
            "summary": f"listing.py gagal (exit {proc.returncode}): {detail}",
        }
    errors = [i for i in issues if i.get("level") == "error"]
    warnings = [i for i in issues if i.get("level") != "error"]
    details = [
        f"{i.get('level', '?').upper()} {i.get('store', '?')}.{i.get('field', '?')}: {i.get('message', '')}"
        for i in (errors + warnings)[:8]
    ]
    summary = f"{len(errors)} error, {len(warnings)} warning"
    return {
        "id": "listing",
        "label": "Listing store",
        "status": "pass" if not errors else "fail",
        "summary": summary,
        "details": details,
        "data": {"errors": len(errors), "warnings": len(warnings)},
    }


def collect_artifacts(repdir: Path, web_only: bool):
    results = []
    for rel, label, required, command in ARTIFACTS:
        if web_only and rel == "launch/listing.json":
            required = False
        path = repdir / rel
        exists = path.is_file() and path.stat().st_size > 0
        results.append(
            {
                "path": f"replica/{rel}",
                "label": label,
                "required": bool(required),
                "exists": exists,
                "next_command": command,
            }
        )
    return results


def decide(gates, artifacts):
    """Return (status_key, status_text, next_step)."""
    missing_gates = [g for g in gates if g["status"] == "missing"]
    failed_gates = [g for g in gates if g["status"] == "fail"]
    warn_gates = [g for g in gates if g["status"] == "warn"]
    missing_required = [a for a in artifacts if a["required"] and not a["exists"]]

    if failed_gates:
        order = ["parity", "bugs", "contrast", "brand", "listing"]
        first = next((g for k in order for g in failed_gates if g["id"] == k), failed_gates[0])
        next_map = {
            "parity": "Perbaiki fitur must-have di /replica-build (update features.csv), lalu ulangi replica-gate.",
            "bugs": "Perbaiki bug S1/S2 di /replica-test dan update status di replica/bugs.md.",
            "contrast": "Perbaiki token kontras di /replica-design (/replica-brand untuk palet baru).",
            "brand": "Bersihkan sisa nama/domain/warna asli lewat /replica-brand sampai sweep bersih.",
            "listing": "Perbaiki metadata listing lewat /replica-launch sampai 0 error.",
        }
        return "fail", "GAGAL", next_map[first["id"]]
    if missing_gates or missing_required:
        first_art = next((a for a in missing_required), None)
        if first_art:
            return (
                "missing",
                "BELUM SIAP",
                f"Lengkapi {first_art['path']} lewat {first_art['next_command']}, lalu ulangi replica-gate.",
            )
        g = missing_gates[0]
        return "missing", "BELUM SIAP", f"Lengkapi input untuk cek {g['id']} lalu ulangi replica-gate."
    if warn_gates:
        return (
            "warn",
            "PERIKSA MANUAL",
            f"Cek manual catatan {warn_gates[0]['id']} di atas, lalu ulangi replica-gate.",
        )
    return (
        "pass",
        "SIAP PREFLIGHT",
        "Semua gate otomatis lulus. Selesaikan cek manual, lalu /replica-deploy hanya dengan izin eksplisit user.",
    )


def cmd_doctor(root: Path, as_json: bool) -> int:
    items = []
    ok = True
    for name in ALL_SKILLS:
        skill_md = root / name / "SKILL.md"
        item = {"name": name, "kind": "skill", "path": str(skill_md), "ok": False, "detail": ""}
        if not skill_md.is_file():
            item["detail"] = "SKILL.md tidak ditemukan"
            ok = False
        else:
            try:
                text = skill_md.read_text(encoding="utf-8", errors="replace")
                m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
                fm = m.group(1) if m else ""
                has_name = re.search(r"(?m)^name:\s*" + re.escape(name) + r"\s*$", fm) is not None
                has_desc = re.search(r"(?m)^description:\s*\S", fm) is not None
                if has_name and has_desc:
                    item["ok"] = True
                    item["detail"] = "frontmatter valid"
                else:
                    item["detail"] = "frontmatter name/description tidak valid"
                    ok = False
            except OSError as exc:
                item["detail"] = str(exc)
                ok = False
        items.append(item)
    for key, (folder, filename) in TOOLS.items():
        path = root / folder / filename
        item = {"name": f"{folder}/{filename}", "kind": "tool", "path": str(path), "ok": False, "detail": ""}
        if not path.is_file():
            item["detail"] = "skrip tidak ditemukan"
            ok = False
        else:
            try:
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
                item["ok"] = True
                item["detail"] = "sintaks OK"
            except (OSError, SyntaxError) as exc:
                item["detail"] = f"sintaks error: {exc}"
                ok = False
        items.append(item)
    gate_path = root / ORCHESTRATOR / "scripts" / "replica_gate.py"
    items.append(
        {
            "name": "replica-orchestrator/scripts/replica_gate.py",
            "kind": "tool",
            "path": str(gate_path),
            "ok": gate_path.is_file(),
            "detail": "ada" if gate_path.is_file() else "tidak ditemukan",
        }
    )
    if not gate_path.is_file():
        ok = False
    # Slash commands live next to skills/ in the OpenCode config dir.
    commands_dir = root.parent / "commands"
    command_names = ["replica"] + ["replica-" + s[len("replica-"):] for s in UPSTREAM_SKILLS]
    for name in command_names:
        path = commands_dir / f"{name}.md"
        good = False
        detail = "file tidak ditemukan"
        if path.is_file():
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
                m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
                good = bool(m and re.search(r"(?m)^description:\s*\S", m.group(1)))
                detail = "frontmatter valid" if good else "frontmatter description tidak valid"
            except OSError as exc:
                detail = str(exc)
        if not good:
            ok = False
        items.append(
            {
                "name": f"commands/{name}.md",
                "kind": "command",
                "path": str(path),
                "ok": good,
                "detail": detail,
            }
        )
    if as_json:
        print(json.dumps({"ok": ok, "skills_root": str(root), "items": items}, indent=2, ensure_ascii=False))
    else:
        print(f"Replica doctor — {root}")
        for item in items:
            mark = "OK  " if item["ok"] else "FAIL"
            print(f"  [{mark}] {item['kind']:5s} {item['name']}: {item['detail']}")
        print("\nInstalasi OK." if ok else "\nInstalasi bermasalah; perbaiki item FAIL di atas.")
    return 0 if ok else 1


def cmd_gate(project: Path, as_json: bool, web_only: bool) -> int:
    root = skills_root()
    if not project.is_dir():
        print(f"replica-gate: folder proyek tidak ditemukan: {project}", file=sys.stderr)
        return 2
    repdir = project / "replica"
    if not repdir.is_dir() and project.name == "replica":
        repdir = project
        project = project.parent

    artifacts = collect_artifacts(repdir, web_only)
    gates = [
        check_parity(root, repdir),
        check_bugs(repdir),
        check_contrast(root, repdir),
        check_brand(project, root, repdir),
        check_listing(root, repdir, web_only),
    ]
    status_key, status_text, next_step = decide(gates, artifacts)
    report = {
        "project": str(project),
        "replica_dir": str(repdir),
        "status": status_key,
        "status_text": status_text,
        "web_only": web_only,
        "checks": gates,
        "artifacts": artifacts,
        "manual_checks": MANUAL_CHECKS,
        "next_step": next_step,
    }
    if as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Replica Gate — {project}")
        print(f"Folder artefak : {repdir}")
        print(f"Status         : {status_text}")
        print("\nGATES")
        label_map = {
            "pass": "LULUS",
            "fail": "GAGAL",
            "missing": "KURANG",
            "warn": "CEK",
            "skip": "LEWAT",
        }
        for g in gates:
            print(f"  [{label_map.get(g['status'], g['status']):6s}] {g['label']:18s}: {g['summary']}")
            for d in g.get("details", []):
                print(f"           - {d}")
        print("\nARTEFAK")
        for a in artifacts:
            if a["exists"]:
                mark = "ADA   "
            elif a["required"]:
                mark = "KURANG"
            else:
                mark = "belum "
            tag = "wajib" if a["required"] else "opsional"
            print(f"  [{mark}] {a['path']} ({tag}) — {a['label']}")
        print("\nCEK MANUAL WAJIB")
        for m in MANUAL_CHECKS:
            print(f"  - {m}")
        print(f"\nLANGKAH BERIKUTNYA: {next_step}")
    return 0 if status_key == "pass" else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("project", nargs="?", default=".", help="folder proyek (default: .)")
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    ap.add_argument("--web-only", action="store_true", help="lewati listing App Store/Play")
    ap.add_argument("--doctor", action="store_true", help="cek instalasi 12 skill + 7 tool + 12 command")
    args = ap.parse_args(argv)
    root = skills_root()
    if args.doctor:
        return cmd_doctor(root, args.json)
    return cmd_gate(Path(args.project).expanduser().resolve(), args.json, args.web_only)


if __name__ == "__main__":
    sys.exit(main())
