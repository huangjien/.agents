# Skill Wiki Index

One line per pattern. Status legend: `candidate` (recorded, not yet
compiled) → `promoted` (compiled into a skill) / `rejected` /
`superseded` (by a refined pattern).

| ID | Title | Status | Models | Domain |
|----|-------|--------|--------|--------|
| PAT-20260906-skill-name-dir-mismatch | VS Code silently skips skills whose frontmatter name ≠ directory name | promoted | — | tooling |
| PAT-20260919-skill-duplication-drift | Identical skills in global + project dirs silently drift after first edit | promoted | — | tooling |
| PAT-20261010-absorbslim-ordering | Tool-retirement migrations need an absorb-then-slim order, not slim-then-absorb | candidate | — | tooling |
| PAT-20261010-skill-renamer-broke-frontmatter | A skill-rename that updates the directory but not the frontmatter `name:` leaves the skill invisible to VS Code | promoted | — | tooling |

## Session Notes

One line per dated session note under `wiki/notes/`. These are the
underlying record for non-pattern observations (consolidations,
retirements, refactors) referenced by later PATs.

| ID | Title | Status | Domain |
|----|-------|--------|--------|
| NOTE-20261010-instructions-consolidation | Consolidated Copilot instruction sources and replaced duplicate routing guidance with a setup-helper stub | recorded | tooling |
| NOTE-20261010-audit-fixes | Codebase audit follow-up: fixed hub consistency and tool-integration issues; a later sweep found one additional path issue | recorded | tooling |
| NOTE-20261010-claude-removal | Retired Claude (deleted ~/.claude/); absorbed Communication/Style into AGENTS.md Part 1; extracted codebase-memory-mcp into ~/.agents/mcp/; slimmed codex/gemini/copilot docs to thin pointers. Refines the absorb-slim-ordering rule. | recorded | tooling |
| NOTE-20261010-workflow-tool-bug | `workflow(name: "codebase-audit", args: {checks: [...]})` validator rejects multi-element `<item>` arrays. 9 attempts rejected. Worked around with direct bash sweep (which also caught P11). Not filed upstream from this session. | recorded | tooling |
| NOTE-20261010-archive-policy | Archive retention: 30-day window after session date unless wiki iteration / audit regression / explicit user ask fires the keep trigger. First eligible prune for today's archives: 2026-11-09. | recorded | tooling |
| NOTE-20261010-workflows-dir | Created `~/.agents/workflows/` for project-level JS workflow scripts. Why top-level rather than under bin/, wiki/, or `~/.pi/`: see note. Wired into AGENTS.md Part 5 file tree + wiki Layout table. | recorded | tooling |
| NOTE-20261010-karpathy-skill-slimmed | karpathy-engineer skill slimmed 78→65 lines (Path A user choice). Removed 4 core-principle sections duplicating AGENTS.md Part 1; kept format, `<thinking>` block, 50-line cap, anti-macro, Chinese persona. Version 1.0.0→2.1.0; lock-file re-hashed. | recorded | tooling |
| NOTE-20261010-copilot-major-and-specialists | Created 10 VS Code Copilot custom agents at `~/.copilot/agents/`: `major` (entry-point orchestrator that uses the `agent` tool to dispatch) + 9 specialists (architect, coder, debugger, reviewer, researcher, tester, doc-writer, laptop-admin, software-maintainer). Each specialist is a thin stub referencing its canonical role at `~/.agents/opencode/subagent/<name>.md` or `~/.agents/agents/<name>.md`. Two dispatch paths: orchestrate via `major`, or pick a specialist directly. | recorded | tooling |
| NOTE-20261010-agent-architecture-simplified | Simplified agent architecture from 3 layers to 2. Merged the 9 specialist wrappers into the L1 role files by adding `tools:` and `color:` frontmatter (OpenCode ignores the new fields, Copilot reads them). Replaced the 9 wrappers at `~/.copilot/agents/` with symlinks to L1. `major.agent.md` stays as a real file (no L1 equivalent — Major is the Copilot-only orchestrator). Original wrappers backed up at `~/.agents/.archive/audit-fix-2026-10-10/l2-wrappers-before-symlink/`. Adding a new specialist now: write L1 file with frontmatter, drop a symlink at `~/.copilot/agents/`. | recorded | tooling |
| NOTE-20261010-clear-tech-comm-skill-v1.0 | Built the `clear-technical-communication` Copilot skill per `~/Downloads/clear-technical-communication-design-plan.md` MVP (plan §14). 5 files (372 lines) at `~/.copilot/skills/clear-technical-communication/` (later moved to `~/.agents/skills/` in v1.2). 12-line global-instructions addendum at `~/.copilot/copilot-instructions.md`. v1.0 shipped 5-deliverable MVP + extensions (templates, strict-mode toggle, CHANGELOG). | recorded | tooling |
| NOTE-20261010-clear-tech-comm-skill-v1.1 | v1.1 after user said "implement all unfinished tasks". Closed all remaining plan items: 5 missing §11 test prompts, all 8 §13 decisions in `DECISIONS.md`, P4-02 cross-check (PASS), P4-04 rollback-exercise (PASS), P3-01..P3-08 via 10 parallel `copilot -p` runs scored against the 8-dimension rubric in `references/eval-results-2026-10-10.md`. **Verdict: PASS** at grand average 4.76/5. One borderline (P9 interactive artifact, completeness=3) noted. Skill at 14 files, 1309 lines. | recorded | tooling |
| NOTE-20261010-clear-tech-comm-skill-v1.2 | User pointed out the new skill was at `~/.copilot/skills/` (per design plan's literal path) instead of `~/.agents/skills/` (where all 55 version-tracked skills live). v1.2: moved to canonical home, added to `.skill-lock.json` (56 skills now), updated the global addendum and all internal path references. Folder hash computed with sha1 of sorted file contents (original installer algorithm no longer in tree; `_note` field documents the deviation). Copilot still discovers it — CLI scope includes `~/.agents/skills/`. Architectural mistake: followed the plan literally without verifying the actual system convention. | recorded | tooling |
| NOTE-20261018-pstack-principles | Studied the 24 engineering principles in cursor/plugins `pstack` (v0.15.26) without installing its skills; distilled each rule with its hard check into a study note. Includes a mapping table against hub Part 1/2 showing which rules the hub already covers, which are missing (attack-the-premise and encode-lessons-in-structure lead the list), and two conflicts to decide (Never Block on the Human vs hub Rules 15–16; pstack's no-em-dash prose rule vs hub Output shape). | recorded | tooling |
| PAT-20261026-channel-profile-grammar-block | Video-factory narrative grammar extends via channel-profile prompt block pairs (draft+review), scoped judging, zero code — never the global prompt or storyboard gen | promoted | — | tooling |
| PAT-20261205-adaptation-fidelity-gate | Literary adaptations: beat-by-beat source comparison + user verdict BEFORE paid asset production (keyframes/takes/voice); flat rewrites discovered post-generation cost 125s H3 + full rework (毛大福). Consistent adaptations state 一致 and skip the table. | candidate | novel-harness |
| PAT-20261212-duplicate-uploader-before-grep | Before installing an uploader or declaring a platform manual-only, grep scripts/ for an existing one — B 站投稿 was already `scripts/bilibili-upload.py`（bare 项目名，人文历史=228，cookie 30 天）；installed duplicate biliup-rs first | candidate | novel-harness |

| PAT-20261219-narrative-performance-future-only | Future narrative performance rules; preserve approved work and source dialogue | promoted | — | video editorial policy |
