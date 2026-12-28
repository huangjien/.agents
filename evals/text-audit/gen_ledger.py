#!/usr/bin/env python3
"""Generate evals/text-audit/ledger.yaml — the classification ledger.

Every agent-facing file gets one entry:

  class: code | enforce | judgment | human | vendor

  code      — restates code, types, or another file. Delete the prose.
  enforce   — mechanically enforceable. Move to a check, then delete.
  judgment  — irreducible judgment call. Keep, but only if concise.
  human     — written for a human reader, not loaded by an agent.
  vendor    — upstream-synced reference corpus, not hub prose.

Plus an optional `note` explaining the call, and `action` naming the
check that now enforces it (for class `enforce`).

This file regenerates the ledger. Hand overrides live in
evals/text-audit/overrides.yaml and always win.
"""
import importlib.util
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

import yaml

HUB = Path(__file__).resolve().parents[2]
OUT = HUB / "evals" / "text-audit" / "ledger.yaml"
OVERRIDES = HUB / "evals" / "text-audit" / "overrides.yaml"

_loader = SourceFileLoader("inv", str(HUB / "bin" / "_audit_text_inventory"))
spec = importlib.util.spec_from_loader("inv", _loader)
inv = importlib.util.module_from_spec(spec)
_loader.exec_module(inv)

# --- default classification by location ---------------------------------
# (prefix, class, note). First match wins; order is longest-first.
RULES: list[tuple[str, str, str]] = [
    ("skills/claude-api/shared/", "vendor", "upstream reference corpus"),
    ("skills/claude-api/", "vendor", "upstream reference corpus"),
    ("skills/canvas-design/canvas-fonts/", "vendor", "upstream font corpus"),
    ("skills/obsidian-markdown/", "vendor",
     "upstream obsidianmd/obsidian-skills"),
    ("skills/defuddle/", "vendor", "upstream obsidianmd/obsidian-skills"),
    ("skills/claude-api/SKILL.md", "code",
     "restates API docs the skill body links to"),
    ("wiki/patterns/", "judgment", "failure pattern, read on demand"),
    ("wiki/", "human", "session record, not agent context"),
    ("memory/", "judgment", "project memory, read on demand"),
    ("adapters/", "code", "restates install.sh wiring"),
    ("mcp/", "judgment", "tool-specific agent instruction"),
    ("skills/", "judgment", "skill playbook, loaded on demand"),
    ("copilot/", "judgment", "role definition, loaded on demand"),
    ("route.yaml", "code", "the routing table itself"),
    ("AGENTS.md", "judgment", "always-on root instruction"),
    ("STYLE.md", "judgment", "style standard"),
    ("README.md", "human", "human-facing overview"),
]


def default_class(rel: str) -> tuple[str, str]:
    """Return (class, note) for a path relative to the hub root."""
    for prefix, cls, note in RULES:
        if rel == prefix or rel.startswith(prefix):
            return cls, note
    return "judgment", ""


def main() -> int:
    """Write the ledger from defaults plus hand overrides."""
    overrides = {}
    if OVERRIDES.is_file():
        overrides = (yaml.safe_load(OVERRIDES.read_text()) or {}).get(
            "files", {}) or {}
    files = {}
    for p in inv.collect():
        r = inv.rel(p)
        cls, note = default_class(r)
        entry = {"class": cls}
        if note:
            entry["note"] = note
        ov = overrides.get(r)
        if ov:
            entry.update(ov)
        files[r] = entry
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(yaml.safe_dump(
        {"files": dict(sorted(files.items()))},
        sort_keys=False, allow_unicode=True, width=100))
    print(f"wrote {OUT.relative_to(HUB)}: {len(files)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
