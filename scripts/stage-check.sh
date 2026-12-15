#!/usr/bin/env bash
# Check one stage folder with the challenge harness, in an output directory the harness
# has never written to. Nothing is overwritten: an earlier run stays for comparison.
#
# Usage: scripts/stage-check.sh <challenge-checkout> <result-repo> <stage> [isolated]
# Example: scripts/stage-check.sh ~/band-work/starfield-buildathon-2026 . 1
set -eu

CHALLENGE="${1:?challenge checkout path}"
RESULT="${2:?result repository path}"
STAGE="${3:?stage number 1-4}"
MODE="${4:-}"

CHECKS="$RESULT/checks"
mkdir -p "$CHECKS"
n=1
while [ -e "$CHECKS/s${STAGE}-$(printf '%02d' "$n")" ]; do n=$((n + 1)); done
OUT="$CHECKS/s${STAGE}-$(printf '%02d' "$n")"

args=(python -m harness run --track exposure --repo "$RESULT" --stage "$STAGE" --out "$OUT")
if [ "$MODE" = "isolated" ]; then args+=(--mode isolated); fi

echo "running: ${args[*]}"
cd "$CHALLENGE"
"${args[@]}" || true
echo
echo "output: $OUT"
echo "read the last lines: 'highest contiguous stage' and 'claimed stage'."
echo "a stage-N folder should print 'claimed stage: N'; the next stage's suite is expected to fail."
