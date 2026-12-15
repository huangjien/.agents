#!/usr/bin/env python3
"""Regression tests for the ablation tooling itself.

Round 1 failed three ways: 16/18 agents starved on provider quota and
the scores were graded anyway; the judge diff omitted untracked files;
the provider key mapping depended on the launching shell. Each failure
mode below is a test.
"""
import importlib
import json
import os
import sys
import tempfile
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HUB / "evals" / "text-audit"))

import apply_prune_rule  # noqa: E402
import judge  # noqa: E402
import run_one  # noqa: E402
import scorecard  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []


def passed(name: str) -> None:
    """Record one passing assertion."""
    RESULTS.append((name, True, ""))
    print(f"ok   {name}")


def failed(name: str, detail: str) -> None:
    """Record one failing assertion."""
    RESULTS.append((name, False, detail))
    print(f"FAIL {name}" + (f": {detail}" if detail else ""))


def expect(name: str, case, detail: str = "") -> None:
    """Record one assertion; `case` is a zero-arg callable (not a flag)."""
    if case():
        passed(name)
    else:
        failed(name, detail)


def set_base(tmp: str) -> None:
    """Point scorecard at a fixture tree and reload it."""
    os.environ["AGENTS_ABLATION_BASE"] = tmp
    importlib.reload(scorecard)


def clear_base() -> None:
    """Restore the real ablation base."""
    os.environ.pop("AGENTS_ABLATION_BASE")
    importlib.reload(scorecard)


def test_quota_starved_detects_rate_limit() -> None:
    """A starved replicate makes the whole task INVALID."""
    with tempfile.TemporaryDirectory() as tmp:
        rep = Path(tmp) / "t1" / "A" / "rep1"
        rep.mkdir(parents=True)
        (rep / "agent_output.txt").write_text(
            "Working...\n429 rate_limit_error usage limit reached\n")
        set_base(tmp)
        try:
            expect("starved task flagged", lambda: scorecard.quota_starved("t1"))
            expect("clean task not flagged", lambda: not scorecard.quota_starved("t2"))
        finally:
            clear_base()


def test_result_json_starved_flag() -> None:
    """quota_starved in result.json is enough, output file or not."""
    with tempfile.TemporaryDirectory() as tmp:
        rep = Path(tmp) / "t1" / "B" / "rep2"
        rep.mkdir(parents=True)
        (rep / "result.json").write_text(json.dumps({"quota_starved": True}))
        set_base(tmp)
        try:
            expect("result.json flag read", lambda: scorecard.quota_starved("t1"))
        finally:
            clear_base()


def test_blind_strips_identifying_markers() -> None:
    """The judge must not see SHAs, condition labels, or run paths."""
    diff = (
        "commit 1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b\n"
        "diff --git a/bin/x b/bin/x\n"
        "+# condition A rep3 was here\n"
        "+path = /Users/x/.agents-ablation/task/A/rep3/repo/bin/x\n"
        "+ref = /Users/x/.agents-ablation/task/B/rep1\n"
    )
    out = judge.blind(diff)
    expect("sha blinded", lambda: "1a2b3c4d" not in out and "<sha>" in out)
    expect("condition marker blinded", lambda: "condition A" not in out)
    expect("rep marker blinded", lambda: "rep3 was" not in out)
    expect("ablation path blinded", lambda: ".agents-ablation" not in out and "<path>" in out)


def test_agent_env_maps_provider_key() -> None:
    """Auth must not depend on which shell launched the matrix.

    Contract: agent_env returns EXTRA vars merged over os.environ by
    sh(); the mapped key is added only when no explicit key exists, so
    an explicit MINIMAX_CODE_API_KEY always wins.
    """
    saved = {k: os.environ.get(k)
             for k in ("MINIMAX_API_KEY", "MINIMAX_CODE_API_KEY")}
    try:
        os.environ.pop("MINIMAX_CODE_API_KEY", None)
        os.environ["MINIMAX_API_KEY"] = "test-key"
        e = run_one.agent_env(Path("/tmp/home"))
        expect("key mapped from MINIMAX_API_KEY", lambda: e.get("MINIMAX_CODE_API_KEY") == "test-key")
        os.environ["MINIMAX_CODE_API_KEY"] = "explicit-key"
        e = run_one.agent_env(Path("/tmp/home"))
        expect("explicit key not clobbered", lambda: "MINIMAX_CODE_API_KEY" not in e)
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_invalid_task_excluded_from_verdict() -> None:
    """task_table returns the INVALID note for a starved task."""
    with tempfile.TemporaryDirectory() as tmp:
        rep = Path(tmp) / "t1" / "A" / "rep1"
        rep.mkdir(parents=True)
        (rep / "agent_output.txt").write_text("rate_limit_error\n")
        set_base(tmp)
        try:
            lines = scorecard.task_table("t1", {})
        finally:
            clear_base()
    expect("invalid note emitted", lambda: any("INVALID" in ln for ln in lines))
    expect("no scores emitted for invalid task", lambda: not any(ln.startswith("|") for ln in lines))


def test_prune_classifies_protected_vs_orphan() -> None:
    """R3: route/check references protect a skill from quarantine."""
    with tempfile.TemporaryDirectory() as tmp:
        hub = Path(tmp)
        for name in ("routed-skill", "checked-skill", "dead-skill"):
            (hub / "skills" / name).mkdir(parents=True)
            (hub / "skills" / name / "SKILL.md").write_text("x")
        (hub / "route.yaml").write_text("routes:\n  - skill: routed-skill\n")
        (hub / "bin").mkdir()
        (hub / "bin" / "_check_x").write_text("see skills/checked-skill/SKILL.md\n")
        # A blanket inventory naming every skill must NOT protect any:
        # otherwise the ledger makes R3 vacuous.
        (hub / "evals").mkdir()
        (hub / "evals" / "ledger.yaml").write_text(
            "files:\n  - skills/dead-skill/SKILL.md\n")
        names = {"routed-skill", "checked-skill", "dead-skill"}
        prot = apply_prune_rule.referenced_names(hub)
        quarantine = sorted(names - prot)
        expect("route target protected", lambda: "routed-skill" in prot)
        expect("check reference protected", lambda: "checked-skill" in prot)
        expect("orphan quarantined", lambda: quarantine == ["dead-skill"],
               f"got {quarantine}")


def test_prune_verdict_threshold() -> None:
    """R1/R2: keep only when the median beats C by >= 2 points."""
    verdicts = {rule: v for rule, _, v in apply_prune_rule.r1_r2_verdict(
        {"A": 5.9, "B": 4.5, "C": 4.0})}
    expect("A kept at +1.9 upper-median aggregate",
           lambda: verdicts["R1"] == "PRUNE")
    expect("B pruned below threshold", lambda: verdicts["R2"] == "PRUNE")
    verdicts = {rule: v for rule, _, v in apply_prune_rule.r1_r2_verdict(
        {"A": 6.5, "B": 4.5, "C": 4.0})}
    expect("A kept at +2.5", lambda: verdicts["R1"] == "KEEP")


def main() -> int:
    """Run every tooling regression test."""
    test_quota_starved_detects_rate_limit()
    test_result_json_starved_flag()
    test_blind_strips_identifying_markers()
    test_agent_env_maps_provider_key()
    test_invalid_task_excluded_from_verdict()
    test_prune_classifies_protected_vs_orphan()
    test_prune_verdict_threshold()
    n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
    if n_fail:
        print(f"OVERALL: FAIL ({n_fail})")
    else:
        print("OVERALL: PASS")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
