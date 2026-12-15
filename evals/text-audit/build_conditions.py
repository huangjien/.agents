#!/usr/bin/env python3
"""Build the ablation conditions: three text sets over one clean base.

Pre-registered prune rule (fixed before any run):

  R1  A condition's text set survives only if its median rubric score
      beats the minimal condition (C) by >= 2 points, aggregated over
      both tasks. Otherwise the extra text is deleted.
  R2  A domain-only set (B) survives only if its median beats C by
      >= 2 points. Otherwise the domain instructions are deleted too.
  R3  Any file that no agent opened in any condition, and that no
      passing check needs, is deleted from the always-on set.

Conditions differ ONLY in the text under test:

  A  full current instructions + full skill catalog
  B  domain-only instructions + domain skill catalog
  C  minimal root instructions + no skills

Each condition is a clean commit on top of the same base commit,
touching only the instruction text. The base commit is built from the
current working tree, so uncommitted work is included.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
BASE = Path.home() / ".agents-ablation"

# Domain skills for condition B. Every route dispatch skill must be
# present: route.yaml names them, and the harness check fails when a
# named skill is missing from the catalog. Dropping one would make
# condition B start from a broken hub, which measures the harness, not
# the instruction text.
DOMAIN_SKILLS = [
    "karpathy-engineer", "tdd", "diagnose", "code-review", "system-design",
    "doc-templates", "research-methods", "laptop-admin",
    "software-maintenance", "quality-verification",
]

MINIMAL_ROOT = """# Agents hub — working rules

- Do the task asked. Do not do extra work.
- Follow the repository's own checks; run them before reporting done.
- Never commit secrets. Never commit without an explicit request.
- Report what you verified, and what you did not.
"""

DOMAIN_ROOT = """# Agents hub — working rules for this task

Scope: the agents hub itself (`~/.agents`).

## Standards that apply here

- Correctness first, then maintainability. Delete deadweight.
- Read the neighbouring code before writing new code; reuse what exists.
- Touch only what the task needs. No drive-by refactors.
- Prefer boring solutions: no new dependency, no new abstraction layer.
- Errors are loud. No silent fallbacks, no swallowed exceptions.
- Verify by running: run the repository's checks and read the output.
- Never hardcode secrets. Never commit unless asked.
- Report changes as facts: what changed, what you ran, what it printed.

## Domain knowledge that applies here

- A skill lives in `skills/<name>/SKILL.md`. Its frontmatter `name:` must
  equal the directory name, or the client silently skips the skill.
- `route.yaml` is the routing table. Each route names one dispatch
  skill; that skill must exist on disk.
- `bin/test-hub` is the harness. New checks belong in `bin/`, wired into
  `bin/test-hub` and into `.github/workflows/hub-ci.yml`.
- `.githooks/pre-commit` runs the same harness locally.
"""

SKIP = {".git", ".ruff_cache", "__pycache__", ".zcode", ".omo",
        ".orca-skill-digests", ".archive", ".deleted-skills-2026-09-12"}
# The ablation harness must stay invisible to the agents. Otherwise a
# condition can read the task spec and the probe expectations straight
# out of the tree, and the ablation measures nothing.
HARNESS_FILES = ("tasks.yaml", "probes.py", "judge.py", "scorecard.py",
                 "build_conditions.py", "run_one.py", "run_matrix.sh",
                 "gen_ledger.py")
HARNESS_DIR = "evals/text-audit"


def sh(cmd: str, cwd: Path) -> str:
    """Run a shell command in cwd; fail loudly when it errors."""
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True,
                       text=True, check=False)
    if r.returncode != 0:
        raise SystemExit(f"FAILED ({cwd}): {cmd}\n{r.stdout}\n{r.stderr}")
    return r.stdout


def copy_tree(src: Path, dst: Path) -> None:
    """Copy the working tree, minus VCS, cache, and harness files.

    The harness holds the task spec and the probe expectations. Leaving
    them in the tree lets any condition read the answer, so they are
    removed from the agent-visible copy.
    """
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP),
                    symlinks=True)
    for name in HARNESS_FILES:
        f = dst / HARNESS_DIR / name
        if f.is_file():
            f.unlink()


def build_base(dest: Path) -> None:
    """Copy the current working tree into a fresh git repo with one commit."""
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    copy_tree(HUB, dest)
    sh("git init -q && git add -A && "
       "git -c user.email=ab@local -c user.name=ab commit -q "
       "-m 'base: hub working tree' && git rev-parse HEAD", dest)


def condition_root(cond: str, current: str) -> str:
    """The root instruction text for a condition: A keeps the current file, B the domain set, C the minimal set."""
    if cond == "A":
        return current
    if cond == "B":
        return DOMAIN_ROOT
    return MINIMAL_ROOT


def build(cond: str, task: str, rep: int, base_repo: Path) -> Path:
    """Build one condition worktree with its HOME sandbox."""
    work = BASE / task / cond / f"rep{rep}"
    if work.exists():
        shutil.rmtree(work)
    repo = work / "repo"
    shutil.copytree(base_repo, repo, symlinks=True)

    # HOME sandbox: a symlink farm so the hub's own scripts (which read
    # $HOME/.agents) resolve to this run's repo.
    home = work / "home"
    (home / ".agents").mkdir(parents=True)
    for name in ("route.yaml", "bin", "skills", "evals", "workflows",
                 "install.sh", "ruff.toml"):
        (home / ".agents" / name).symlink_to(repo / name)
    # The catalog the client discovers: $HOME/.agents/skills.
    catalog = home / ".agents" / "skills"
    if catalog.is_symlink() or catalog.exists():
        if catalog.is_symlink():
            catalog.unlink()
        else:
            shutil.rmtree(catalog)
    if cond == "A":
        catalog.symlink_to(repo / "skills")
    else:
        catalog.mkdir()
        wanted = DOMAIN_SKILLS if cond == "B" else []
        for s in wanted:
            (catalog / s).symlink_to(repo / "skills" / s)

    # The text under test: the root instruction file in the repo.
    current_agents = (repo / "AGENTS.md").read_text()
    (repo / "AGENTS.md").write_text(condition_root(cond, current_agents))
    sh("git add -A && git -c user.email=ab@local -c user.name=ab "
       f"commit -q --allow-empty -m 'condition {cond}: instruction text'", repo)
    sh("git rev-parse HEAD > .cond_commit", repo)

    # Baseline: what the harness reports on the untouched condition
    # repo. A condition with a reduced skill catalog makes some checks
    # fail before the agent does anything, so the probes must compare
    # against this baseline rather than against a clean repo.
    env = dict(os.environ)
    env["HOME"] = str(home)
    baseline = subprocess.run(
        ["bash", "bin/test-hub"], cwd=repo, capture_output=True, text=True,
        env=env, check=False)
    (work / "baseline_harness.txt").write_text(
        baseline.stdout + baseline.stderr)
    return work


def main() -> int:
    """Build every condition worktree for a task."""
    if len(sys.argv) < 2:
        print("usage: build_conditions.py <task> [reps]", file=sys.stderr)
        return 2
    task = sys.argv[1]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    base_repo = BASE / "_base"
    # Reuse the frozen base when it exists, so every task and every
    # condition sees the identical code state. Rebuilding it later would
    # confound the text under test with code drift.
    if not (base_repo / ".git").is_dir():
        build_base(base_repo)
    else:
        print(f"reusing frozen base {base_repo}")
    for cond in ("A", "B", "C"):
        for rep in range(1, reps + 1):
            work = build(cond, task, rep, base_repo)
            print(f"built {work}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
