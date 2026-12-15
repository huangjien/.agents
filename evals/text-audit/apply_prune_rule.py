#!/usr/bin/env python3
"""Apply the pre-registered prune rule to ablation results.

Read-only until `--apply`:

  - R1: full text (A) survives only if its median beats minimal (C)
    by >= 2 points, aggregated over tasks.
  - R2: domain-only text (B) survives only under the same threshold.
  - R3: a catalog skill never opened in any condition, and not named
    by route.yaml, the checks, or the role files, is quarantined.

Quarantine moves `skills/<name>` to `.deleted-skills-<date>/<name>`
inside the hub, following the 2026-09-12 cull convention. Recoverable;
nothing is deleted. Refuses to run while any task is quota-invalid.

Usage: apply_prune_rule.py [--apply] [task ...]
"""
import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard

HUB = scorecard.HUB
DEFAULT_TASKS = ["skill_description_check", "route_schema_strict"]
KEEP_THRESHOLD = 2.0

# Where a skill may be referenced and still count as needed: the
# router, every check, the self-test fixtures, the role files, and the
# root docs. The text-audit inventory (ledger.yaml) names every file
# and must NOT count: otherwise R3 can never quarantine anything.
REFERENCE_GLOBS = ["route.yaml", "bin/*", "evals/self-test/*",
                   "adapters/*", "copilot/*", "opencode/**/*",
                   "AGENTS.md", "README.md", "STYLE.md"]


def condition_medians(tasks: list[str]) -> dict[str, float]:
    """Median score per condition, aggregated over valid tasks."""
    per_cond: dict[str, list[float]] = {}
    for task in tasks:
        scores = json.loads(
            (scorecard.BASE / task / "scores.json").read_text())
        for cond, s in scores.items():
            per_cond.setdefault(cond, []).append(s["median"])
    return {c: statistics.median(v) for c, v in per_cond.items()}


def r1_r2_verdict(med: dict[str, float]) -> list[tuple[str, float, str]]:
    """(rule, delta, verdict) for the B and A conditions."""
    out = []
    if "C" not in med:
        return out
    for rule, cond in (("R2", "B"), ("R1", "A")):
        if cond not in med:
            continue
        delta = med[cond] - med["C"]
        out.append((rule, delta,
                    "KEEP" if delta >= KEEP_THRESHOLD else "PRUNE"))
    return out


def referenced_names(hub: Path = HUB) -> set[str]:
    """Skill names that route.yaml, checks, evals, roles, or docs need."""
    joined: list[str] = []
    for pattern in REFERENCE_GLOBS:
        for p in hub.glob(pattern):
            if p.is_file():
                joined.append(p.read_text(errors="ignore"))
    text = "\n".join(joined)
    names = set(re.findall(r"skills/([\w-]+)/SKILL\.md", text))
    names |= set(re.findall(r"^\s*-?\s*skill:\s*([\w-]+)", text, re.M))
    return names


def r3_quarantine_list(tasks: list[str]) -> tuple[list[str], list[str]]:
    """(quarantine, protected) among the never-opened skills."""
    protected = referenced_names()
    never = scorecard.never_opened(tasks)
    return sorted(n for n in never if n not in protected), \
        sorted(n for n in never if n in protected)


def verify_and_rollback(grave: Path, names: list[str]) -> bool:
    """Prove the hub is still green without the quarantined skills.

    Regenerates the inventory and runs every hub check. Any failure
    moves the skills back; quarantine never leaves the hub red.
    """
    def run(cmd: str) -> int:
        return subprocess.run(cmd, shell=True, cwd=HUB,
                              capture_output=True, text=True,
                              timeout=600, check=False).returncode

    ok = run("python3 evals/text-audit/gen_ledger.py") == 0 \
        and run("bash bin/test-hub") == 0
    if ok:
        return True
    for name in names:
        shutil.move(str(grave / name), str(HUB / "skills" / name))
    return False


def apply_quarantine(names: list[str]) -> Path:
    """Move skill dirs into the dated graveyard; return its path."""
    grave = HUB / f".deleted-skills-{date.today().isoformat()}"
    grave.mkdir(exist_ok=True)
    for name in names:
        shutil.move(str(HUB / "skills" / name), str(grave / name))
    return grave


def main() -> int:
    """Print the verdict and quarantine plan; move dirs on --apply."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("tasks", nargs="*", default=DEFAULT_TASKS)
    args = ap.parse_args()
    tasks = args.tasks or DEFAULT_TASKS

    starved = [t for t in tasks if scorecard.quota_starved(t)]
    if starved:
        print(f"REFUSED: quota-invalid tasks {starved}; "
              "re-run the matrix before pruning.")
        return 3

    med = condition_medians(tasks)
    for rule, delta, verdict in r1_r2_verdict(med):
        cond = "A" if rule == "R1" else "B"
        print(f"{rule} ({cond} vs C): median delta {delta:+.2f} → {verdict}")

    quarantine, protected = r3_quarantine_list(tasks)
    print(f"\nR3: {len(quarantine)} never-opened skills have no "
          "router/check/role reference:")
    for name in quarantine:
        print(f"  - skills/{name}/")
    if protected:
        print(f"{len(protected)} never-opened but referenced (kept): "
              + ", ".join(protected))

    if args.apply and quarantine:
        grave = apply_quarantine(quarantine)
        if verify_and_rollback(grave, quarantine):
            print(f"\nmoved {len(quarantine)} skills to {grave}; "
                  "hub checks green after quarantine")
        else:
            print("\nhub checks failed after quarantine; skills restored")
            return 1
    elif not args.apply:
        print("\ndry run: pass --apply to quarantine the skills above")
    return 0


if __name__ == "__main__":
    sys.exit(main())
