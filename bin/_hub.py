#!/usr/bin/env python3
"""Shared helpers for the hub's checks.

Every check resolves its hub root the same way: the directory that
holds the script, unless `--root <dir>` says otherwise. The override
exists so a check can be pointed at a fixture tree. A check that can
only ever run against the real hub cannot be tested against the
failure it claims to catch.
"""
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent


def root_arg(argv: list[str] | None = None) -> Path:
    """Return the hub root to check: `--root <dir>` overrides the default."""
    args = argv if argv is not None else sys.argv[1:]
    if "--root" in args:
        i = args.index("--root")
        if i + 1 < len(args):
            return Path(args[i + 1]).resolve()
    return HUB
