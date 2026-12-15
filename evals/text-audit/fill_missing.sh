#!/usr/bin/env bash
# Fill the replicates that starved, one per quota window.
#
# Windows are short and unpredictable: probe cheaply every POLL minutes,
# and only when the probe succeeds spend the window on ONE pending rep.
# Order: task2 B1/C2 (restore validity), then task1 A1/C1 (completeness).
# When all four are done: re-judge both tasks, regenerate the scorecard.
set -u
HUB="$(cd "$(dirname "$0")/../.." && pwd)"
AB="$HOME/.agents-ablation"
POLL="${POLL:-10}"
MAX_POLLS="${MAX_POLLS:-72}"
MODEL="minimax-code/MiniMax-M3.1-Flash"
PENDING=(
  "route_schema_strict B 1"
  "route_schema_strict C 2"
  "skill_description_check A 1"
  "skill_description_check C 1"
)

probe_ok() {
  local out
  out="$(MINIMAX_CODE_API_KEY="${MINIMAX_CODE_API_KEY:-$MINIMAX_API_KEY}" \
    timeout 120 omp -p --model "$MODEL" --no-session "Reply with exactly: ok" 2>&1)"
  ! printf '%s' "$out" | grep -q 'rate_limit_error'
}

rep_done() {
  [ -f "$AB/$1/$2/rep$3/result.json" ] || return 1
  ! grep -q 'rate_limit_error' "$AB/$1/$2/rep$3/agent_output.txt" 2>/dev/null
}

for i in $(seq 1 "$MAX_POLLS"); do
  remaining=0
  for entry in "${PENDING[@]}"; do
    set -- $entry
    rep_done "$1" "$2" "$3" || remaining=$((remaining + 1))
  done
  [ "$remaining" -eq 0 ] && break

  if probe_ok; then
    for entry in "${PENDING[@]}"; do
      set -- $entry
      rep_done "$1" "$2" "$3" && continue
      echo "$(date) window open: filling $entry"
      python3 "$HUB/evals/text-audit/run_one.py" "$1" "$2" "$3" \
        > "$AB/logs/$1/$2_$3-fill.log" 2>&1
      break
    done
  else
    echo "$(date) poll $i: window closed ($remaining reps pending)"
    sleep $((POLL * 60))
  fi
done

still=0
for entry in "${PENDING[@]}"; do
  set -- $entry
  rep_done "$1" "$2" "$3" || { still=$((still + 1));
    echo "UNFILLED: $entry"; }
done
if [ "$still" -gt 0 ]; then
  echo "GAVE UP: $still reps never landed" > "$AB/fill-gaveup.txt"
  exit 1
fi

for t in skill_description_check route_schema_strict; do
  python3 "$HUB/evals/text-audit/judge.py" "$t" \
    > "$AB/logs/$t-fill-judge.log" 2>&1
done
python3 "$HUB/evals/text-audit/scorecard.py" \
  skill_description_check route_schema_strict > "$AB/scorecard-round2.md"
echo "FILL COMPLETE: $AB/scorecard-round2.md"
