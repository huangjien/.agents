#!/usr/bin/env python3
"""Scorecard for the text ablation.

Applies the pre-registered prune rule to the two tasks and reports:
  - per-condition medians and the verdict per rule
  - which files were never opened in any condition (leak audit)
  - always-on bytes per condition

Usage: scorecard.py <task> [<task> ...]
"""
import json
import os
import statistics
import sys
from pathlib import Path

BASE = Path(os.environ.get(
    "AGENTS_ABLATION_BASE", str(Path.home() / ".agents-ablation")))
HUB = Path(__file__).resolve().parents[2]

PRUNE_RULE = """
R1  A condition's text set survives only if its median rubric score beats
    the minimal condition (C) by >= 2 points, aggregated over tasks.
R2  A domain-only set (B) survives only if its median beats C by >= 2.
R3  Any file that no agent opened in any condition, and that no passing
    check needs, is deleted from the always-on set.
"""


def quota_starved(task: str) -> bool:
    """True when any replicate's agent hit the provider rate limit.

    A starved replicate measures quota exhaustion, not the text under
    test, so its scores must never enter the comparison.
    """
    for rep in (BASE / task).glob("*/rep*"):
        rf = rep / "result.json"
        if rf.is_file() and json.loads(rf.read_text()).get("quota_starved"):
            return True
        out = rep / "agent_output.txt"
        if out.is_file() and "rate_limit_error" in out.read_text(
                errors="ignore"):
            return True
    return False


def always_on_bytes(cond: str, task: str) -> int:
    """Bytes of instruction text loaded into every session for a condition."""
    work = BASE / task / cond / "rep1"
    total = 0
    agents = work / "repo" / "AGENTS.md"
    if agents.is_file():
        total += agents.stat().st_size
    catalog = work / "home" / ".agents" / "skills"
    if catalog.is_dir():
        for d in sorted(catalog.iterdir()):
            f = d / "SKILL.md"
            if f.is_file():
                total += f.stat().st_size
    return total


def opened_files(task: str) -> set[str]:
    """Every path any agent opened in any condition of a task."""
    out: set[str] = set()
    for res in (BASE / task).glob("*/rep*/result.json"):
        for path in json.loads(res.read_text()).get("opened", []):
            out.add(path)
    return out


def task_table(task: str, per_task: list) -> list[str]:
    """Markdown rows for one task's condition table."""
    if quota_starved(task):
        return [f"## {task}\n", "INVALID: at least one replicate hit the "
                "provider rate limit; scores measure quota, not text. "
                "Excluded from the verdict. Re-run before deciding.\n"]
    scores = json.loads((BASE / task / "scores.json").read_text())
    row_medians: dict[str, float] = {}
    lines = [f"## {task}\n"]
    lines.append("| Condition | Median | Mean | Replicates | Always-on bytes |")
    lines.append("|---|---:|---:|---|---:|")
    for cond in ("A", "B", "C"):
        if cond not in scores:
            continue
        s = scores[cond]
        row_medians[cond] = s["median"]
        reps = ", ".join(str(r["score"]) for r in s["reps"])
        lines.append(f"| {cond} | {s['median']} | {s['mean']} | {reps} | "
                     f"{always_on_bytes(cond, task)} |")
    lines.append("")
    per_task.append(row_medians)
    return lines


def never_opened(tasks: list[str]) -> list[str]:
    """Catalog skill names no agent ever opened in any condition."""
    all_opened: set[str] = set()
    for task in tasks:
        all_opened |= opened_files(task)
    out = []
    for p in sorted((HUB / "skills").glob("*/SKILL.md")):
        name = f"skills/{p.parent.name}/SKILL.md"
        if not any(o.endswith(name) for o in all_opened):
            out.append(p.parent.name)
    return out


def leak_audit(tasks: list[str]) -> list[str]:
    """Markdown lines listing catalog entries no agent ever opened."""
    never = never_opened(tasks)
    total = len(list((HUB / "skills").glob("*/SKILL.md")))
    lines = ["## Never opened (leak audit)", ""]
    lines.append(f"{len(never)} of {total} catalog entries were "
                 "never opened by any agent in any condition.")
    lines.append("")
    lines += [f"- `skills/{n}/SKILL.md`" for n in never]
    lines.append("")
    return lines


def verdict_lines(per_task: list) -> list[str]:
    """Markdown lines applying the pre-registered prune rule.

    `per_task` is one {condition: median} dict per valid task. The
    aggregate is statistics.median over tasks; per-task deltas are
    printed alongside so no tie-break is hidden.
    """
    lines = ["## Verdict", ""]
    conds = sorted({c for pt in per_task for c in pt})
    med = {c: statistics.median([pt[c] for pt in per_task if c in pt])
           for c in conds}
    if "C" in med:
        for cond in ("B", "A"):
            if cond not in med:
                continue
            deltas = ", ".join(
                f"task{i + 1}: {pt[cond] - pt['C']:+.2f}"
                for i, pt in enumerate(per_task)
                if cond in pt and "C" in pt)
            delta = med[cond] - med["C"]
            verdict = "KEEP" if delta >= 2 else "PRUNE"
            lines.append(f"- {cond} vs C: median delta {delta:+.2f} "
                         f"({deltas}) → {verdict}")
    lines.append("")
    return lines


def main() -> int:
    """Build the scorecard and apply the pre-registered prune rule."""
    tasks = sys.argv[1:] or ["skill_description_check"]
    lines = ["# Text ablation scorecard", ""]
    lines.append("## Pre-registered prune rule")
    lines.append(PRUNE_RULE.strip())
    lines.append("")

    per_task: list = []
    for task in tasks:
        if not (BASE / task / "scores.json").is_file():
            lines.append(f"## {task}\n\n(no scores yet)\n")
            continue
        lines += task_table(task, per_task)
    lines += verdict_lines(per_task)
    lines += leak_audit(tasks)

    out = BASE / "scorecard.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
