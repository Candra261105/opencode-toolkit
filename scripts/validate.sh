#!/usr/bin/env bash
# Structural validation: SKILL.md frontmatter, manifest dest existence
# for published items, root LICENSE, no __pycache__ in repo content.
set -u
cd "$(dirname "$0")/.."
fail=0

[ -f LICENSE ] || { echo "MISSING root LICENSE"; fail=1; }
[ -f manifest.yaml ] || { echo "MISSING manifest.yaml"; fail=1; }

for sm in skills/custom/*/SKILL.md skills/third-party/*/SKILL.md; do
  [ -f "$sm" ] || continue
  head -n 20 "$sm" | grep -q '^name:' || { echo "FRONTMATTER name missing: $sm"; fail=1; }
  head -n 20 "$sm" | grep -q '^description:' || { echo "FRONTMATTER description missing: $sm"; fail=1; }
done

# Published skill entries in manifest must exist on disk.
python3 - <<'PY' || fail=1
import pathlib, sys
try:
    import yaml
except ImportError:
    yaml = None
text = pathlib.Path("manifest.yaml").read_text()
items = []
if yaml:
    items = (yaml.safe_load(text) or {}).get("items", [])
else:
    # Minimal fallback parser for this manifest's fixed shape.
    cur = {}
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("- name:"):
            if cur: items.append(cur)
            cur = {"name": s.split(":",1)[1].strip()}
        elif ":" in s and cur is not None and not s.startswith("#"):
            k, v = s.split(":", 1)
            cur[k.strip()] = v.strip()
    if cur: items.append(cur)
bad = 0
for it in items:
    if it.get("status") == "published" and it.get("kind") == "skill":
        dest = it.get("dest", "")
        if dest and not pathlib.Path(dest).exists():
            print(f"MANIFEST dest missing for published skill {it.get('name')}: {dest}")
            bad += 1
sys.exit(1 if bad else 0)
PY

if find . -name __pycache__ -not -path './.git/*' | grep -q .; then
  echo "FAIL __pycache__ present in repo tree"
  find . -name __pycache__ -not -path './.git/*'
  fail=1
fi

# Absolute publisher home path must not appear in tracked text files.
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  HOMEPAT="/home/ikandi""linux/"
  if git grep -n "$HOMEPAT" -- ':!docs/superpowers' ':!scripts' >/dev/null 2>&1; then
    echo "FAIL absolute home path in tracked files"
    git grep -n "$HOMEPAT" -- ':!docs/superpowers' ':!scripts' | head -20
    fail=1
  fi
fi

[ "$fail" -eq 0 ] && echo "validate: PASS" || echo "validate: FAIL"
exit "$fail"
