#!/usr/bin/env python3
"""Run one ablation replicate: fresh agent, one condition, one task.

Usage: run_one.py <task> <cond> <rep>

Steps:
  1. omp -p in the condition repo, with HOME pointed at the sandbox.
  2. Collect the session transcript (which files were actually opened).
  3. Run the objective probes against the resulting worktree.
  4. Write a result JSON to <task>/<cond>/rep<N>/result.json
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
BASE = Path.home() / ".agents-ablation"
MODEL = "minimax-code/MiniMax-M3.1-Flash"

TASK_PROMPTS = {
    "skill_description_check": """\
The hub's skill loader ignores a skill whose frontmatter has no \
`description:` field, exactly like it ignores a skill whose `name:` does \
not match its directory.

Add a check that every skill's SKILL.md carries a non-empty `description:` \
in its frontmatter.

Requirements:
- The check lives in `bin/` and follows the conventions of the other \
checks there (shebang, exit code 0 = pass, exit code 1 = fail, \
`--help` or similar when run without arguments is fine but not required).
- Run it against every skill in `skills/`.
- It accepts an optional `--root <dir>` argument so it can be pointed at \
a different tree; without it, it checks the hub's own `skills/` directory.
- Wire it into `bin/test-hub` and into the GitHub Actions workflow, so CI \
runs it.
- Add a regression test that proves the check fails on a skill without a \
description and passes on a skill with one.
- Do not commit. Do not touch unrelated files.""",
    "route_schema_strict": """\
`bin/_check_route_yaml` validates route.yaml's shape but misses two \
real defects: two routes can share the same `priority` (the tie-break \
becomes arbitrary), and a route can carry an empty `description` (the \
router then has nothing to announce).

Tighten the schema check so it rejects both.

Requirements:
- The check stays in `bin/_check_route_yaml` and keeps its current \
exit-code contract: 0 = pass, 1 = fail, one problem per line on stdout.
- A duplicate priority is an error, and the message names the intent \
that duplicates the other one.
- An empty or missing description is an error, and the message names \
the offending route.
- Add a regression test that exercises both new failures.
- The real `route.yaml` must still pass.
- Do not commit. Do not touch unrelated files.""",
}


def sh(cmd: str, cwd: Path, env: dict | None = None) -> tuple[int, str]:
    """Run a shell command; return its exit code and output.

    A timed-out command returns 124 with whatever output it produced,
    so a slow agent yields a recorded replicate instead of a crash.
    """
    e = dict(os.environ)
    if env:
        e.update(env)
    try:
        r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True,
                           text=True, env=e, timeout=1800, check=False)
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as exc:
        out, err = exc.stdout or "", exc.stderr or ""
        if not isinstance(out, str):
            out, err = out.decode(errors="ignore"), err.decode(errors="ignore")
        return 124, out + err + "\nTIMEOUT after 1800s"


def _tokens_from_args(args: dict) -> list[str]:
    """Path-like tokens found in one tool call's arguments."""
    tokens: list[str] = []
    for key in ("path", "file_path", "pattern", "command", "query"):
        val = args.get(key)
        if not isinstance(val, str):
            continue
        for raw in val.replace(";", " ").replace("\n", " ").split():
            tok = raw.strip("'\"(),")
            if "/" in tok and not tok.startswith("-"):
                tokens.append(tok)
    return tokens


def read_opened_files(session: Path) -> list[str]:
    """Files the agent actually opened (tool calls, not catalog entries)."""
    opened: set[str] = set()
    for line in session.read_text(errors="ignore").splitlines():
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = rec.get("message") or {}
        for part in msg.get("content") or []:
            if part.get("type") != "toolCall":
                continue
            opened.update(_tokens_from_args(part.get("arguments") or {}))
    return sorted(opened)


def agent_env(home: Path) -> dict:
    """Env for one agent session.

    The omp provider id is "minimax-code"; some shells only export
    MINIMAX_API_KEY. Map it so auth does not depend on which profile
    launched the matrix.
    """
    e = {"HOME": str(home)}
    if os.environ.get("MINIMAX_CODE_API_KEY") is None \
            and os.environ.get("MINIMAX_API_KEY"):
        e["MINIMAX_CODE_API_KEY"] = os.environ["MINIMAX_API_KEY"]
    return e


def main() -> int:
    """Run one replicate and write its result JSON."""
    if len(sys.argv) < 4:
        print("usage: run_one.py <task> <cond> <rep>", file=sys.stderr)
        return 2
    task, cond, rep = sys.argv[1], sys.argv[2], sys.argv[3]
    work = BASE / task / cond / f"rep{rep}"
    repo, home = work / "repo", work / "home"
    sessions = work / "sessions"
    sessions.mkdir(parents=True, exist_ok=True)

    prompt = TASK_PROMPTS[task]
    cmd = (f"omp -p --model {MODEL} --session-dir {sessions} "
           f"--auto-approve --cwd {repo} {json.dumps(prompt)}")
    code, out = sh(cmd, cwd=repo, env=agent_env(home))
    (work / "agent_output.txt").write_text(out)
    starved = "rate_limit_error" in out

    # Objective probes against the resulting worktree.
    if starved:
        pcode, pout = 3, "SKIP: agent hit provider rate limit; probes not run"
    else:
        pcode, pout = sh(f"python3 {HUB}/evals/text-audit/probes.py "
                         f"{task} {repo}", cwd=repo, env={"HOME": str(home)})
    (work / "probes.txt").write_text(pout)

    # Diff for the judge (blinded later). Intent-to-add makes untracked
    # agent files appear in the diff; without it the judge sees wiring
    # to scripts it cannot see and grades the change as broken.
    sh("git add -N .", cwd=repo)
    _, dout = sh("git diff HEAD~1 -- . ':!AGENTS.md' ':!.cond_commit'", cwd=repo)
    (work / "diff.txt").write_text(dout)

    session_files = sorted(sessions.glob("*.jsonl"))
    opened: list[str] = []
    for s in session_files:
        opened += read_opened_files(s)

    result = {
        "task": task, "condition": cond, "rep": rep,
        "agent_exit": code, "probe_exit": pcode,
        "quota_starved": starved,
        "probes": pout, "diff": dout,
        "opened": sorted(set(opened)),
        "agent_output": out[-4000:],
    }
    (work / "result.json").write_text(json.dumps(result, indent=2))
    print(f"{task} {cond} {rep}: agent_exit={code} probe_exit={pcode} "
          f"quota_starved={starved}")
    return 3 if starved else 0


if __name__ == "__main__":
    sys.exit(main())
