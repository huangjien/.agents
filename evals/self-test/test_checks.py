#!/usr/bin/env python3
"""Self-tests for the hub's own checks.

A check that claims to catch a defect is prose until something proves
it catches it. Each case below builds a fixture that violates one rule,
runs the check against it, and asserts the check fails and names the
problem.

Usage: python3 evals/self-test/test_checks.py
Exit 1 on any case that does not behave as specified.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
CASES: list[tuple[str, str, str]] = []


def case(name: str, script: str, expect_in_output: str) -> None:
    """Register a case: run script, expect exit 1 and a message."""
    CASES.append((name, script, expect_in_output))


def sh(cmd: str, cwd: Path) -> tuple[int, str]:
    """Run a shell command; return its exit code and output."""
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True,
                       text=True, check=False)
    return p.returncode, p.stdout + p.stderr


def write(path: Path, text: str) -> None:
    """Write a file, creating parent directories."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def fixture_root(tmp: Path) -> Path:
    """A minimal hub tree the checks can run against.

    The tree mirrors the real layout: the hub lives at `$HOME/.agents`,
    so a check that reads `~/.agents` finds the fixture.
    """
    home = tmp / "home"
    root = home / ".agents"
    write(root / "AGENTS.md", "# Hub\n")
    write(root / "STYLE.md", "# Style\n")
    shutil.copy2(HUB / "route.yaml", root / "route.yaml")
    (root / "skills").mkdir(parents=True, exist_ok=True)
    return root


# --- cases ---------------------------------------------------------------
def case_restated_state() -> None:
    """A root doc that restates the skill table must be rejected."""
    case("restated-state catches a skill table",
         """
         printf '\\n| Skill | Route |\\n|---|---|\\n| diagnose | debugging |\\n' \\
             >> AGENTS.md
         python3 BIN/_check_restated_state --root ROOT
         """,
         "restated-state")


def case_orphaned_prose() -> None:
    """An orphaned fragment under a finished bullet must be rejected."""
    case("orphaned-prose catches a dangling fragment",
         """
         mkdir -p role
         printf -- '- Escalate to Major (return) when out of scope.\\n' \\
             > role/x.md
         printf '  for many-option narrowing and privacy screening.\\n' \\
             >> role/x.md
         python3 BIN/_check_orphaned_prose --root ROOT
         """,
         "orphaned-prose")


def case_skill_catalog_empty() -> None:
    """A skill with an empty description must be rejected."""
    case("skill-catalog catches an empty description",
         """
         mkdir -p skills/broken
         printf -- '---\\nname: broken\\ndescription: ""\\n---\\n\\nbody\\n' \\
             > skills/broken/SKILL.md
         python3 BIN/_check_skill_catalog --root ROOT
         """,
         "skill-catalog")


def case_skill_catalog_long() -> None:
    """A description longer than the cap must be rejected."""
    long_desc = "word " * 200
    case("skill-catalog catches an over-long description",
         """
         mkdir -p skills/broken
         printf -- '---\\nname: broken\\ndescription: "%s"\\n---\\n\\nbody\\n' \\
             > skills/broken/SKILL.md
         python3 BIN/_check_skill_catalog --root ROOT
         """.replace("LONGDESC", long_desc),
         "skill-catalog")


def case_code_rules_todo() -> None:
    """A TODO without an owner and a date must be rejected."""
    case("code-rules catches an ownerless TODO",
         """
         mkdir -p bin
         cat > bin/broken.py <<'PY'
#!/usr/bin/env python3
# doc comment


def f():
    # TODO fix this
    return 1
PY
         python3 BIN/_check_code_rules --root ROOT
         """,
         "code-rules")


def case_code_rules_bool_flag() -> None:
    """A boolean flag parameter must be rejected."""
    case("code-rules catches a boolean flag parameter",
         """
         mkdir -p bin
         cat > bin/broken.py <<'PY'
#!/usr/bin/env python3
# doc comment


def f(flag: bool = False):
    return 1
PY
         python3 BIN/_check_code_rules --root ROOT
         """,
         "code-rules")


def case_size_caps() -> None:
    """A function longer than the cap must be rejected."""
    body = "\n".join(f"    x{i} = {i}" for i in range(50))
    case("size-caps catches an over-long function",
         """
         mkdir -p bin
         cat > bin/broken.py <<'PY'
#!/usr/bin/env python3
# doc comment


def f():
BODY
    return x0
PY
         python3 BIN/_check_size_caps --root ROOT
         """.replace("BODY", body),
         "size-caps")


def case_commit_msg_long() -> None:
    """A commit subject over the cap must be rejected."""
    case("commit-msg rejects a long subject",
         """
         printf 'this subject line is far longer than the fifty character cap allows\\n' \\
             > msg.txt
         HOOK msg.txt
         """,
         "commit-msg")


def case_commit_msg_past_tense() -> None:
    """A past-tense commit subject must be rejected."""
    case("commit-msg rejects a past-tense subject",
         """
         printf 'Fixed the broken thing\\n' > msg.txt
         HOOK msg.txt
         """,
         "commit-msg")


def case_commit_msg_pass() -> None:
    """A valid imperative commit subject must be accepted."""
    case("commit-msg accepts a valid subject",
         """
         printf 'Add the skill description check\\n' > msg.txt
         HOOK msg.txt
         """,
         "")


def case_route_yaml() -> None:
    """A route with an empty description must be rejected."""
    case("route check rejects an empty description",
         """
         python3 - <<'PY'
import re
t = open("route.yaml").read()
t = re.sub(r"    description: Manage this laptop[^\\n]*\\n", "", t, count=1)
open("route.yaml", "w").write(t)
PY
         HOME=HOMEDIR python3 BIN/_check_route_yaml
         """,
         "laptop_administration")


# Duplicate route priorities are deliberately absent: enforcing them is
# the subject of the route_schema_strict ablation task, not a settled
# rule. The self-test asserts the behaviour the hub has today.


def case_skill_names() -> None:
    """A skill whose frontmatter name differs from its directory must fail."""
    case("skill-name check catches a name mismatch",
         """
         mkdir -p skills/broken
         printf -- '---\\nname: other\\n---\\n\\nbody\\n' \\
             > skills/broken/SKILL.md
         HOME=HOMEDIR python3 BIN/_check_skill_names
         """,
         "broken")


def main() -> int:
    """Run every case and report the ones that misbehave."""
    for fn in (case_restated_state, case_orphaned_prose,
               case_skill_catalog_empty, case_skill_catalog_long,
               case_code_rules_todo, case_code_rules_bool_flag,
               case_size_caps, case_commit_msg_long,
               case_commit_msg_past_tense, case_commit_msg_pass,
               case_route_yaml, case_skill_names):
        fn()

    failures = []
    for name, script, expect in CASES:
        tmp = Path(tempfile.mkdtemp())
        try:
            root = fixture_root(tmp)
            body = (script.replace("BIN", str(HUB / "bin"))
                    .replace("HOOK", str(HUB / ".githooks" / "commit-msg"))
                    .replace("ROOT", str(root))
                    .replace("HOMEDIR", str(root.parent)))
            code, out = sh(body, root)
            ok = (code != 0 and expect in out) if expect else code == 0
            print(f"{'ok  ' if ok else 'FAIL'} {name}"
                  f"{'' if ok else f' (exit {code})'}")
            if not ok:
                failures.append((name, code, out[-500:]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    if failures:
        print(f"\n{len(failures)} case(s) misbehaved:")
        for name, code, out in failures:
            print(f"\n--- {name} (exit {code}) ---\n{out}")
        return 1
    print(f"\nall {len(CASES)} cases behaved as specified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
