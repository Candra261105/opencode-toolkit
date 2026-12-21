"""Linux MCP-process snapshot; never prints command lines, credentials or PIDs."""
from pathlib import Path
import json
import os

MARKERS = (
    "opencode-toolbox", "opencode-bughunter", "opencode-appsec", "ccxt-mcp",
    "@playwright/mcp", "server-sequential-thinking", "mcp-server-fetch",
    "serena-agent", "/bin/serena", "mcp-server-sqlite", "sculta-mcp",
    "markitdown-mcp", "arxiv-mcp-server", "scholar-mcp", "yahoo-finance-mcp-server",
    "pdf-mcp", "edge-tts-mcp", "edge_tts_mcp", "audio-mcp", "mcp-video-analyzer",
    "tradingview-mcp-server",
)


def collect(root=Path("/proc")):
    rows = {}
    for path in root.glob("[0-9]*"):
        try:
            if path.stat().st_uid != os.getuid():
                continue
            command = path.joinpath("cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
            fields = {}
            for line in path.joinpath("status").read_text().splitlines():
                if line.startswith(("PPid:", "VmRSS:")):
                    key, value = line.split(":", 1)
                    fields[key] = int(value.split()[0])
            marker = next((m for m in MARKERS if m in command), None)
            pss = None
            try:
                for line in path.joinpath("smaps_rollup").read_text().splitlines():
                    if line.startswith("Pss:"):
                        pss = int(line.split()[1])
            except OSError:
                pass
            rows[int(path.name)] = {
                "parent": fields.get("PPid", 0), "rss": fields.get("VmRSS", 0),
                "pss": pss, "selected": marker is not None,
            }
        except (OSError, ValueError):
            continue
    changed = True
    while changed:
        changed = False
        for row in rows.values():
            parent = rows.get(row["parent"])
            if not row["selected"] and parent and parent["selected"]:
                row["selected"] = True
                changed = True
    selected = [row for row in rows.values() if row["selected"]]
    return {
        "processes": len(selected),
        "rss_mib": round(sum(row["rss"] for row in selected) / 1024, 2),
        "pss_mib": round(sum(row["pss"] or 0 for row in selected) / 1024, 2),
        "pss_missing": sum(row["pss"] is None for row in selected),
    }


if __name__ == "__main__":
    print(json.dumps(collect()))
