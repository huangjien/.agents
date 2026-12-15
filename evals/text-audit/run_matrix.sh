#!/usr/bin/env bash
# Drive the full ablation matrix.
#
# Usage: run_matrix.sh <task> [reps] [parallel]
#
# Runs every condition x replicate for the task, with a bounded number
# of concurrent agent processes. Each replicate is a fresh isolated
# session; nothing is shared between them.
set -uo pipefail

TASK="${1:?usage: run_matrix.sh <task> [reps] [parallel]}"
REPS="${2:-3}"
PAR="${3:-4}"
HUB="$(cd "$(dirname "$0")/../.." && pwd)"
LOG="$HOME/.agents-ablation/logs/$TASK"
mkdir -p "$LOG"

python3 "$HUB/evals/text-audit/build_conditions.py" "$TASK" "$REPS" \
  > "$LOG/build.log" 2>&1 || { echo "build failed"; cat "$LOG/build.log"; exit 1; }

run_rep() {
  local cond="$1" rep="$2"
  python3 "$HUB/evals/text-audit/run_one.py" "$TASK" "$cond" "$rep" \
    > "$LOG/${cond}_${rep}.log" 2>&1
  echo "done $cond $rep"
  # A rate-limited replicate means the provider quota is gone; every
  # further run would starve the same way and poison the comparison.
  # Abort instead of burning the remaining matrix on starved sessions.
  if grep -q 'quota_starved=True' "$LOG/${cond}_${rep}.log"; then
    echo "quota exhausted at $cond rep$rep — no new reps will launch" \
      >> "$LOG/abort.log"
    touch "$LOG/STOP"
  fi
}

running=0
for cond in A B C; do
  [ -f "$LOG/STOP" ] && break
  for rep in $(seq 1 "$REPS"); do
    [ -f "$LOG/STOP" ] && break 2
    run_rep "$cond" "$rep" &
    running=$((running + 1))
    if [ "$running" -ge "$PAR" ]; then
      # bash 3.2 has no `wait -n`; sleep on a short poll instead.
      while [ "$(jobs -pr | wc -l)" -ge "$PAR" ]; do sleep 5; done
    fi
  done
done
wait
echo "matrix complete for $TASK"
