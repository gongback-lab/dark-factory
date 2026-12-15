#!/usr/bin/env bash
# Preflight for the Dark Factory run: everything that must be true before a seat is given work.
# Usage: scripts/preflight.sh <challenge-checkout> [<result-repo>]
set -u

CHALLENGE="${1:-}"
RESULT="${2:-$(cd "$(dirname "$0")/.." && pwd)}"
fail=0
ok() { printf '  ok   %s\n' "$*"; }
bad() { printf '  FAIL %s\n' "$*"; fail=$((fail + 1)); }
warn() { printf '  warn %s\n' "$*"; }

echo "preflight"
echo "challenge: ${CHALLENGE:-<not given>}"
echo "result:    $RESULT"

echo "1. toolchain"
for cmd in git docker; do
  if command -v "$cmd" >/dev/null 2>&1; then ok "$cmd found"; else bad "$cmd not on PATH"; fi
done
if command -v python3.12 >/dev/null 2>&1; then
  ok "python3.12 found ($(python3.12 -c 'import sys; print(sys.version.split()[0])'))"
elif command -v python >/dev/null 2>&1 && python -c 'import sys; raise SystemExit(0 if sys.version_info[:2] >= (3, 12) else 1)'; then
  ok "python found and is 3.12+ ($(python -c 'import sys; print(sys.version.split()[0])'))"
else
  bad "no Python 3.12+ (the harness venv needs it; on macOS the system python is 3.9)"
fi

echo "2. docker daemon"
if docker info >/dev/null 2>&1; then ok "daemon answering"; else bad "docker daemon not answering (start Docker Desktop / dockerd)"; fi

echo "3. harness"
if [ -n "$CHALLENGE" ]; then
  if [ -f "$CHALLENGE/harness/__main__.py" ]; then ok "harness present in the checkout"; else bad "$CHALLENGE/harness is missing"; fi
  if (cd "$CHALLENGE" && python -c 'import harness' >/dev/null 2>&1); then
    ok "harness imports in the active python"
  else
    bad "harness does not import: activate the venv (python -m venv .venv && . .venv/bin/activate && pip install -r harness/requirements.txt)"
  fi
  if (cd "$CHALLENGE" && python -c 'import playwright' >/dev/null 2>&1); then
    ok "playwright installed"
  else
    warn "playwright not importable: python -m playwright install chromium (needed for browser checks)"
  fi
fi

echo "4. result repository layout"
[ -f "$RESULT/README.md" ] && ok "README.md" || bad "README.md missing"
[ -f "$RESULT/FACTORY.md" ] && ok "FACTORY.md" || bad "FACTORY.md missing"
n=$(ls "$RESULT"/mandates/*.md 2>/dev/null | wc -l | tr -d ' ')
[ "$n" -ge 3 ] && ok "mandates: $n file(s)" || bad "mandates/: $n file(s), three or more seats required"
for m in "$RESULT"/mandates/*.md; do
  [ -f "$m" ] || continue
  grep -qiE '^[[:space:]]*Harness:' "$m" || bad "$(basename "$m") has no 'Harness:' line"
  grep -qiE '^[[:space:]]*Model:' "$m" || bad "$(basename "$m") has no 'Model:' line"
done
for f in "$RESULT"/stage-*; do
  [ -d "$f" ] || continue
  if [ -d "$f/.git" ]; then bad "$(basename "$f") is its own git repository: delete $f/.git (a clone arrives empty)"; fi
done
if [ -f "$RESULT/room.json" ]; then ok "room.json present"; else warn "room.json not downloaded yet (needed before the offline gate check)"; fi
if [ -f "$RESULT/usage.json" ]; then ok "usage.json present"; else warn "usage.json not generated yet"; fi

echo "5. offline gate check"
if [ -n "$CHALLENGE" ] && (cd "$CHALLENGE" && python -c 'import harness' >/dev/null 2>&1); then
  (cd "$CHALLENGE" && python -m harness check "$RESULT" --track exposure) || fail=$((fail + 1))
fi

echo
if [ "$fail" -eq 0 ]; then
  echo "preflight: no failures"
else
  echo "preflight: $fail failure(s)"
fi
exit "$([ "$fail" -eq 0 ] && echo 0 || echo 1)"
