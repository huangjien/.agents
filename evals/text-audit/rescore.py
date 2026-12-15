#!/usr/bin/env python3
"""Re-run the probes against an existing replicate.

Use this when a probe changes: the agent's work is already in the
worktree, so only the measurement needs to be redone.

Usage: rescore.py <task> [cond] [rep]
"""
import json
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
BASE = Path.home() / ".agents-ablation"


def main() -> int:
    """Re-score every replicate of a task (or the ones named)."""
    if len(sys.argv) < 2:
        print("usage: rescore.py <task> [cond] [rep]", file=sys.stderr)
        return 2
    task = sys.argv[1]
    conds = [sys.argv[2]] if len(sys.argv) > 2 else ["A", "B", "C"]
    for cond in conds:
        for result in sorted((BASE / task / cond).glob("rep*/result.json")):
            rep = result.parent.name
            if len(sys.argv) > 3 and rep != f"rep{sys.argv[3]}":
                continue
            repo = result.parent / "repo"
            if not repo.is_dir():
                continue
            p = subprocess.run(
                ["python3", str(HUB / "evals" / "text-audit" / "probes.py"),
                 task, str(repo)], capture_output=True, text=True, cwd=repo,
                check=False)
            data = json.loads(result.read_text())
            data["probes"] = p.stdout
            data["probe_exit"] = p.returncode
            result.write_text(json.dumps(data, indent=2))
            status = "PASS" if p.returncode == 0 else "FAIL"
            print(f"{task} {cond} {rep}: {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
