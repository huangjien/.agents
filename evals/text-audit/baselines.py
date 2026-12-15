#!/usr/bin/env python3
"""Write the per-condition harness baseline for existing conditions.

The baseline is what `bin/test-hub` reports on the condition repo before
the agent changes anything. The probes compare against it so that a
condition with a reduced skill catalog is not penalized for a failure
it had before the agent started.

Usage: baselines.py <task>
"""
import os
import subprocess
import sys
from pathlib import Path

BASE = Path.home() / ".agents-ablation"


def main() -> int:
    """Write a baseline for every condition worktree of a task."""
    if len(sys.argv) < 2:
        print("usage: baselines.py <task>", file=sys.stderr)
        return 2
    task = sys.argv[1]
    for repo in sorted((BASE / task).glob("*/rep*/repo")):
        home = repo.parent / "home"
        if not home.is_dir():
            continue
        env = dict(os.environ)
        env["HOME"] = str(home)
        p = subprocess.run(["bash", "bin/test-hub"], cwd=repo,
                           capture_output=True, text=True, env=env,
                           check=False)
        (repo.parent / "baseline_harness.txt").write_text(
            p.stdout + p.stderr)
        print(f"{repo.parent.parent.name} {repo.parent.name}: "
              f"baseline exit {p.returncode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
