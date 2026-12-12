---
name: software-maintenance
description: Maintain local developer software — package managers, CLIs, runtimes, agent tools — with compatibility checks and rollback awareness. Use when the user says "upgrade", "update this tool", mentions brew/npm/pip global installs, version conflicts, or maintaining locally installed software.
metadata:
  author: local
  version: "1.0.0"
  last_reviewed: "2026-10-16"
  source: ""
  local_only: true
---

# Software Maintenance

Maintain software installed on this laptop.

## Before changing

- Identify the tool, version, installation source, and owner.
- Check current configuration and dependent tools before upgrading.
- Prefer the existing package manager and project conventions.
- Avoid global upgrades when a project-local change is sufficient.

## During

- Preserve user configuration and uncommitted work.

## After

- Run the narrowest health check first, then a broader check when risk warrants it.
- State version changes and compatibility risks clearly.

Do not remove old versions or caches unless the user asks and the exact targets are known.

## Homebrew on Apple Silicon: `/usr/local` warnings are NOT brew's files

Homebrew lives at `/opt/homebrew` on Apple Silicon, but `brew doctor` still scans
`/usr/local/lib` and `/usr/local/include` and reports "Unexpected dylibs" /
"Unbrewed header files". Those come from separate manual/Intel-era installs
(root-owned `rustc`/`cargo` from 2020, `node_modules`, `docker`), not from
Homebrew. Do not delete them during a brew upgrade — they are root-owned and
outside brew's management. Report them as observations only.

## `brew doctor` remediation that is safe to apply unattended

- Deprecated tap `homebrew/services`: safe to `brew untap` — the command lives in
  Homebrew core now, and brew warns the tap's `master` branch will become a hard
  error. Verify with `brew services list` before and after; output must be identical.
- Deprecated/disabled casks (e.g. `chatgpt-atlas`): do NOT auto-uninstall. The app
  is usually already gone from `/Applications`, leaving a dangling symlink in
  `Caskroom`. Uninstalling is a destructive action needing explicit confirmation.
- `brew cleanup --dry-run` returning empty means there is nothing to reclaim.
- After `brew upgrade`, verify the upgraded binary functionally (e.g. `git init` +
  `commit` + `clone` in a temp dir), not just by version string.
