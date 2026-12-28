---
name: obsidian-vault
description: Operate on huangjien's Obsidian vault at ~/workspace/huangjien/obsidian-vault — structure conventions, manual git sync to the private repo, Notion-import cleanup, and link hygiene. Use when the user mentions Obsidian, the vault, notes (笔记), or asks to clean, format, or sync notes.
---

# Obsidian Vault (huangjien)

## Vault facts

- Vault: `~/workspace/huangjien/obsidian-vault`. Sync: **manual** git → private repo `github.com/huangjien/notes` (remote `origin`). The `github-sync` plugin points at the same remote, manual mode.
- NEVER commit vault content to any public repo. The vault leaked once to the public profile repo `huangjien/huangjien` (history scrubbed 2026-12-19; backup tag `backup-pre-rewrite` lives in that repo's clone). The outer repo gitignores `obsidian-vault/`.
- Layout: `Notes/` (curated), `Novel/`, `Personal/` (private), `Daily/`, `Archive/` (the user's triage dump — treat as read-only unless asked), `Templates/`, `Attachments/` plus `Archive/_Attachments/` (imported images/PDFs).
- Plugins: Templater, Dataview, Linter, github-sync. Daily notes use `Templates/Daily.md`.

## Editing rules

- Load the `obsidian-markdown` skill before writing wikilinks, callouts, or embeds.
- Wikilinks over tags; tags only for status (`#todo`, `#draft`). Link by basename so links survive moves.
- New web clippings: extract with the `defuddle` skill, never raw HTML paste.

## Notion-import cleanup (recurring patterns)

- Boilerplate lines: `[Notion](notion://…)` and standalone `**Tags**` → delete. `**URL** [t](<u>)` → `> 来源：[t](u)`.
- Callout lines `> [!warning|info] … unavailable offline …` or `No body blocks in the local snapshot` → delete (that content lives only in the Notion cloud).
- Stray single spaces between two CJK characters are import line-wrap artifacts → remove. Keep CJK↔Latin boundary spaces.
- Full-line numbered bold pseudo-headings `**N、题**：` → `## N、题` (title ≤ 40 chars). Never touch inline bold.
- Skip fenced code blocks and frontmatter in every bulk text transform. `[[${…}]]` in Thymeleaf notes is template syntax, not a wikilink.

## Link hygiene

- A dead wikilink becomes plain text (keep the alias). An embed whose target file exists anywhere in the vault is ALIVE — check the filesystem (any file type), not just `.md` stems. Past bug: 260 live embeds stripped by an .md-only check; reverted.
- Run `python3 references/linkcheck.py <vault-or-subdir>` before AND after bulk edits. The before-number is the baseline; the after-number must not rise.

## Verify and finish

- Bulk edits end with: linkcheck baseline→after, a clear commit message, `git push` in the vault repo.
- Deleting notes needs either an explicit user instruction or the stub rule (after stripping Notion boilerplate: zero real text AND zero embeds).
