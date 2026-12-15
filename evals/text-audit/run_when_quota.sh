#!/usr/bin/env bash
# Wait out the provider quota window, then run the full ablation round.
#
# Polls with one tiny model call every POLL minutes. When quota is back:
# archive round-1 artifacts, run both task matrices, judge, scorecard.
# Hard cap: MAX_POLLS polls, then give up and leave a marker.
set -u
HUB="$(cd "$(dirname "$0")/../.." && pwd)"
AB="$HOME/.agents-ablation"
POLL="${POLL:-10}"
MAX_POLLS="${MAX_POLLS:-72}"   # 72 x 10min = 12h cap
TASKS="skill_description_check route_schema_strict"
MODEL="minimax-code/MiniMax-M3.1-Flash"

for i in $(seq 1 "$MAX_POLLS"); do
  out="$(MINIMAX_CODE_API_KEY="${MINIMAX_CODE_API_KEY:-$MINIMAX_API_KEY}" \
    timeout 120 omp -p --model "$MODEL" --no-session "Reply with exactly: ok" 2>&1)"
  if ! printf '%s' "$out" | grep -q 'rate_limit_error'; then
    echo "$(date) quota recovered on poll $i"
    break
  fi
  echo "$(date) poll $i: still rate limited"
  sleep $((POLL * 60))
done

if printf '%s' "$out" 2>/dev/null | grep -q 'rate_limit_error'; then
  echo "GAVE UP: quota never recovered within $MAX_POLLS polls" \
    > "$AB/quota-wait-gaveup.txt"
  exit 1
fi

# Archive round-1 (invalid) data instead of deleting it.
mkdir -p "$AB/round1-invalid"
for t in $TASKS; do
  [ -d "$AB/$t" ] && mv "$AB/$t" "$AB/round1-invalid/$t"
  rm -f "$AB/logs/$t/STOP" "$AB/logs/$t/abort.log"
done
[ -f "$AB/scorecard.md" ] && mv "$AB/scorecard.md" \
  "$AB/round1-invalid/scorecard-round1.md"

for t in $TASKS; do
  bash "$HUB/evals/text-audit/run_matrix.sh" "$t" \
    > "$AB/logs/${t}-round2.log" 2>&1
  python3 "$HUB/evals/text-audit/judge.py" "$t" \
    > "$AB/logs/${t}-round2-judge.log" 2>&1
done

python3 "$HUB/evals/text-audit/scorecard.py" $TASKS \
  > "$AB/scorecard-round2.md" 2>&1
echo "ROUND 2 COMPLETE: $AB/scorecard-round2.md"
