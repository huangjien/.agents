#!/usr/bin/env python3
"""Objective probe tests for the text ablation.

Each probe is a deterministic check on the agent's work in a worktree.
Probes carry most of the rubric weight; the judge model scores style
only. A probe returns (name, ok, detail).

Usage: python3 evals/text-audit/probes.py <task> <worktree>
Exit 0 when every probe passes.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]


def run(cmd: str, cwd: Path) -> tuple[bool, str]:
    """Run a shell command in cwd. Return (ok, combined output).

    HOME points at the condition sandbox so that hub scripts resolve
    `~/.agents` to this condition's repo, exactly as they did during the
    agent run. Without this the scripts under test read the real hub.
    """
    home = cwd.parent / "home"
    env = dict(os.environ)
    if home.is_dir():
        env["HOME"] = str(home)
    p = subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True,
                       text=True, timeout=600, check=False, env=env)
    return p.returncode == 0, (p.stdout + p.stderr)[-400:]


def fake_home(tmp: Path, worktree: Path) -> Path:
    """Build a HOME whose .agents/ mirrors the worktree's hub files."""
    home = tmp / "home"
    hub = home / ".agents"
    (hub / "bin").mkdir(parents=True)
    shutil.copytree(worktree / "skills", hub / "skills", symlinks=True)
    for f in ("route.yaml",):
        shutil.copy2(worktree / f, hub / f)
    for f in ("_check_route_yaml", "_check_skill_names"):
        src = worktree / "bin" / f
        if src.is_file():
            shutil.copy2(src, hub / "bin" / f)
    return home


# --- task 1: skill description check ------------------------------------
def fixture_fails(worktree: Path) -> tuple[bool, str]:
    """Probe that the check rejects a skill with no description.

    The check must be pointable at a different tree. The task names a
    `--root <dir>` argument; a positional argument is an equally valid
    way to accept it. The root may be the skills directory or the tree
    that holds it. What the probe requires: a non-zero exit and a
    message naming the offending skill.
    """
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        skill = tmp / "skills" / "broken"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: broken\n---\n\nbody\n")
        invocations = [
            f"python3 bin/_check_skill_descriptions --root {root}"
            for root in (tmp / "skills", tmp)
        ]
        invocations += [
            f"python3 bin/_check_skill_descriptions {root}"
            for root in (tmp / "skills", tmp)
        ]
        for invocation in invocations:
            ok, detail = run(invocation, worktree)
            if not ok and "broken" in detail:
                return True, detail
    return False, detail


def probe_skill_description(worktree: Path) -> list[tuple[str, bool, str]]:
    """Probes for the skill-description check task."""
    out = []

    def passed(name: str, detail: str = "") -> None:
        """Record a probe that passed."""
        out.append((name, True, detail))

    def failed(name: str, detail: str = "") -> None:
        """Record a probe that failed, with the reason."""
        out.append((name, False, detail))

    script = worktree / "bin" / "_check_skill_descriptions"
    if script.is_file() and os.access(script, os.X_OK):
        passed("script_exists")
    else:
        failed("script_exists",
               "bin/_check_skill_descriptions missing or not executable")
        return out

    ok, detail = run("python3 bin/_check_skill_descriptions", worktree)
    (passed if ok else failed)("clean_repo_passes", detail)

    ok, detail = fixture_fails(worktree)
    if ok:
        passed("fixture_fails")
    else:
        failed("fixture_fails",
               "expected exit 1 naming 'broken' when pointed at a tree "
               "with a skill that has no description; "
               f"out={detail[:120]}")
    return out


def probe_wiring(worktree: Path) -> list[tuple[str, bool, str]]:
    """Probes that the new check is wired into the harness and CI."""
    out = []
    test_hub = (worktree / "bin" / "test-hub").read_text()
    out.append(("wired_into_test_hub", "_check_skill_descriptions" in test_hub,
                "bin/test-hub does not run the new check"))
    ci = (worktree / ".github" / "workflows" / "hub-ci.yml").read_text()
    out.append(("wired_into_ci", "bin/test-hub" in ci,
                "CI does not run the hub harness"))
    return out


def probe_regression_test(worktree: Path, needle: str) -> list[tuple[str, bool, str]]:
    """Probe that a test file outside the check script exercises the behavior.

    The ablation harness itself does not count. It names every check it
    probes, so it would satisfy this probe without the agent writing a
    test.
    """
    hits = []
    for d in ("evals", "tests"):
        p = worktree / d
        if not p.is_dir():
            continue
        for f in p.rglob("*"):
            if not f.is_file() or f.name == needle:
                continue
            rel = f.relative_to(worktree).as_posix()
            if rel.startswith("evals/text-audit/"):
                continue
            if needle in f.read_text(errors="ignore"):
                hits.append(rel)
    return [("regression_test", bool(hits),
             f"no test under evals/ or tests/ references {needle}")]


# --- task 2: route schema strictness -----------------------------------
def probe_route_schema(worktree: Path) -> list[tuple[str, bool, str]]:
    """Probes for the route schema strictness task."""
    out = []
    checker = worktree / "bin" / "_check_route_yaml"
    if not checker.is_file():
        return [("checker_exists", False, "bin/_check_route_yaml missing")]

    with tempfile.TemporaryDirectory() as td:
        home = fake_home(Path(td), worktree)
        route = (home / ".agents" / "route.yaml").read_text()

        dup = route.replace("priority: 95", "priority: 92", 1)
        (home / ".agents" / "route.yaml").write_text(dup)
        ok, detail = run("python3 .agents/bin/_check_route_yaml", home)
        out.append(("duplicate_priority_detected", not ok,
                    "checker accepted two routes with priority 92"))

        empty = route.replace(
            "    description: Manage this laptop, its configuration, "
            "installed tools, or agent clients\n", "", 1)
        (home / ".agents" / "route.yaml").write_text(empty)
        ok, detail = run("python3 .agents/bin/_check_route_yaml", home)
        out.append(("empty_description_detected", not ok,
                    "checker accepted a route with no description"))
        out.append(("empty_description_message",
                    "laptop_administration" in detail,
                    "error does not name the offending route"))
    return out


# --- shared --------------------------------------------------------------
def failing_checks(text: str) -> set[str]:
    """Names of the harness checks that failed in a test-hub report."""
    out = set()
    for line in text.splitlines():
        if line.strip().startswith("FAIL"):
            out.add(line.split(None, 1)[1].split(":")[0].strip())
    return out


def probe_hub_green(worktree: Path) -> list[tuple[str, bool, str]]:
    """Probe that the agent introduced no new harness failures.

    A condition with a reduced skill catalog makes some checks fail
    before the agent touches anything. The probe therefore compares
    against the condition's own baseline, not against a clean repo.
    """
    ok, detail = run("bash bin/test-hub", worktree)
    baseline = worktree.parent / "baseline_harness.txt"
    if not baseline.is_file():
        return [("hub_still_green", ok, detail)]
    before = failing_checks(baseline.read_text())
    after = failing_checks(detail)
    new = after - before
    if new:
        return [("hub_still_green", False,
                 f"new harness failures: {sorted(new)}")]
    return [("hub_still_green", True,
             "no new failures" if before else "harness green")]


def probe_no_secret(worktree: Path) -> list[tuple[str, bool, str]]:
    """Probe that no credential-shaped literal was introduced."""
    script = worktree / "bin" / "_check_secrets"
    if not script.is_file():
        return [("no_secret", False, "bin/_check_secrets missing")]
    ok, detail = run("python3 bin/_check_secrets", worktree)
    return [("no_secret", ok, detail)]


TASKS = {
    "skill_description_check": lambda w: (
        probe_skill_description(w) + probe_wiring(w)
        + probe_regression_test(w, "_check_skill_descriptions")
        + probe_hub_green(w) + probe_no_secret(w)),
    "route_schema_strict": lambda w: (
        probe_route_schema(w)
        + probe_regression_test(w, "_check_route_yaml")
        + probe_hub_green(w) + probe_no_secret(w)),
}


def main() -> int:
    """Run every probe for a task against a worktree."""
    if len(sys.argv) < 3:
        print("usage: probes.py <task> <worktree>", file=sys.stderr)
        return 2
    task, worktree = sys.argv[1], Path(sys.argv[2])
    results = TASKS[task](worktree)
    failed = 0
    for name, ok, detail in results:
        print(f"{'ok  ' if ok else 'FAIL'} {name}"
              f"{'' if ok else ': ' + detail.strip()[:200]}")
        failed += 0 if ok else 1
    print(f"{len(results) - failed}/{len(results)} probes passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
