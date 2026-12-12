#!/usr/bin/env bash
# Fail (exit 1) if published content contains credential-like patterns
# or the publisher's absolute home path. Example placeholders in docs
# (ghp_xxx, "Bearer token") and words like "risk-free" are allowlisted.
set -u
cd "$(dirname "$0")/.."

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  mapfile -t FILES < <(git ls-files --cached --others --exclude-standard)
else
  mapfile -t FILES < <(find . -type f -not -path './.git/*' -not -path './.superpowers/*')
fi

hits=0
for f in "${FILES[@]}"; do
  [ -f "$f" ] || continue
  case "$f" in
    *.png|*.jpg|*.jpeg|*.gif|*.pdf|*.ttf|*.otf|*.gz|*.zip|*.pyc) continue ;;
  esac
  while IFS= read -r line; do
    case "$line" in
      *ghp_xxx*|*"Bearer token"*) continue ;;
    esac
    echo "SECRET? $f: $line"
    hits=$((hits + 1))
  done < <(grep -nE "(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|\bsk-[A-Za-z0-9_-]{10,}|Bearer [A-Za-z0-9._-]{10,}|AKIA[0-9A-Z]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|/home/ikandi""linux/)" "$f" 2>/dev/null | grep -vE 'ghp_xxx|Bearer token' || true)
done

if [ "$hits" -gt 0 ]; then
  echo "check-secrets: FAIL ($hits hit(s))"
  exit 1
fi
echo "check-secrets: PASS"
