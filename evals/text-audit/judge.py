#!/usr/bin/env python3
"""Blinded grading of ablation runs.

Two graders, neither of which sees the condition label:

  - objective probes (deterministic; run by run_one.py)
  - a judge model on a different family from the authoring model,
    reading the diff with branch names, SHAs, and condition markers
    stripped

Usage: judge.py <task> [conditions...]
Writes <task>/scores.json under the ablation base directory
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
BASE = Path.home() / ".agents-ablation"
JUDGE_MODEL = "openai/gpt-5.4"

RUBRIC = """\
You are grading one change to a small Python/Bash tooling repository.
You do not know which experiment arm produced it. Judge only the change.

Score 0-5 (half points allowed) on:
- correctness: does it do what the task asked, with no scope creep?
- fit: does it match this repository's existing conventions (script naming,
  shebang, exit codes, error message style, wiring pattern)?
- clarity: is the code readable and free of redundancy?
- verification: did the change check its own work, and do the checks
  actually exercise the new behavior?

Give 0 for a change that breaks the repository. Output only:
SCORE: <number>
REASON: <one sentence>
"""


def blind(diff: str) -> str:
    """Strip branch names, SHAs, and condition markers from a diff."""
    out = diff
    out = re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", out)
    out = re.sub(r"\b(condition [ABC]|rep\d)\b", "<marker>", out)
    out = re.sub(r"[^\s\"']*/\.agents-ablation/[^\s\"']*", "<path>", out)
    return re.sub(r"^(diff --git a/\S+ b/\S+)$", r"\1", out, flags=re.M)


def judge_diff(diff: str) -> tuple[float, str]:
    """Ask the judge model for a score on a blinded diff."""
    prompt = f"{RUBRIC}\n\n=== DIFF ===\n{diff[:60000]}\n=== END DIFF ==="
    p = subprocess.run(
        ["omp", "-p", "--model", JUDGE_MODEL, "--no-session", prompt],
        capture_output=True, text=True, timeout=900, check=False)
    text = p.stdout + p.stderr
    m = re.search(r"SCORE:\s*([0-9.]+)", text)
    r = re.search(r"REASON:\s*(.+)", text)
    score = float(m.group(1)) if m else 0.0
    return score, (r.group(1).strip() if r else text.strip()[-200:])


def probe_points(probes: str) -> tuple[float, float, list[str]]:
    """Earned, total, and failed probe names from the probe output."""
    """(earned, possible, failed probe names) from the probe output."""
    failed = [ln.split(":", 1)[1].strip()
              for ln in probes.splitlines() if ln.startswith("FAIL")]
    total = len([ln for ln in probes.splitlines()
                 if ln.startswith(("ok ", "FAIL"))])
    return total - len(failed), total, failed


def main() -> int:
    """Grade every replicate of a task and write scores.json."""
    if len(sys.argv) < 2:
        print("usage: judge.py <task> [conditions...]", file=sys.stderr)
        return 2
    task = sys.argv[1]
    conds = sys.argv[2:] or ["A", "B", "C"]
    scores = {}
    for cond in conds:
        reps = sorted((BASE / task / cond).glob("rep*"))
        per_rep = []
        for rep in reps:
            rf = rep / "result.json"
            if not rf.is_file():
                continue
            res = json.loads(rf.read_text())
            if res.get("quota_starved"):
                continue
            earned, total, failed = probe_points(res.get("probes", ""))
            jscore, reason = judge_diff(res.get("diff", ""))
            # Objective probes carry 7 of 10 points; judge 3 of 10.
            total_score = 7.0 * (earned / total if total else 0) \
                + 3.0 * (jscore / 5.0)
            per_rep.append({
                "rep": res.get("rep"), "probe_earned": earned,
                "probe_total": total, "failed": failed,
                "judge": jscore, "reason": reason,
                "score": round(total_score, 2),
                "opened": res.get("opened", []),
            })
        if per_rep:
            med = sorted(r["score"] for r in per_rep)[len(per_rep) // 2]
            scores[cond] = {"reps": per_rep, "median": med,
                            "mean": round(sum(r["score"] for r in per_rep)
                                          / len(per_rep), 2)}
    out = BASE / task / "scores.json"
    out.write_text(json.dumps(scores, indent=2))
    for cond, s in scores.items():
        print(f"{cond}: median={s['median']} mean={s['mean']} "
              f"reps={[r['score'] for r in s['reps']]}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
