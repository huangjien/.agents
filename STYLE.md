# STYLE.md — Code Style Standard

> A default for agents and subagents. A repo's own linter always wins.
> This doc covers what no tool in this repo can check.

## What the tools already enforce

Do not restate these rules. They are checked, so a violation fails CI.

| Rule | Enforced by |
|---|---|
| Function 40 lines, file 400 lines, 4 parameters, 3 nesting levels | `bin/_check_size_caps` |
| `snake_case` functions, `PascalCase` types, `UPPER_SNAKE` constants, import order, `as any` / `@ts-ignore` bans, TODO owner+date | `ruff.toml`, `bin/_check_code_rules` |
| Frontmatter `name:` equals the skill directory name | `bin/_check_skill_names` |
| `route.yaml` schema, dispatch skill exists on disk | `bin/_check_route_yaml` |
| No credential-shaped literals in tracked files | `bin/_check_secrets` |
| Commit subject ≤ 50 chars, imperative, no trailing period | `.githooks/commit-msg` |
| Prose sentence ≤ 20 words, wordy vocabulary, passive voice | `bin/style-check` |
| Reviewer model differs from the authoring model | `bin/_check_model_separation` |
| Root docs carry no table that restates a machine-readable source | `bin/_check_restated_state` |

Run `bash bin/test-hub` to see them all pass.

## Agents first

Every artifact serves an agent first, then a human. On conflict, the
agent's determinability wins over human readability.

| Decision | Rule |
|---|---|
| Voice | Direct commands (`check X`). No "maybe" / "you could". |
| Structure | Tables over prose. Frontmatter for structured data. |
| Examples | One concrete example beats one abstract rule. |
| Length | Short. 20 words is a floor for prose, not a ceiling. |
| Conflict | Agent determinability over human aesthetics. |

### Exceptions — humans come first here

| Path | Reader |
|---|---|
| `README.md`, `install.sh` | The installer |
| `wiki/notes/` | A future auditor, dated |
| `wiki/patterns/` | Agent and human, on demand |
| `wiki/audits/` | A reviewer |
| `wiki/index.md`, `wiki/logs.md` | Navigation index |
| Commit messages | A reviewer skimming |

Write patterns so an agent can load them: frontmatter plus references.
Notes and audits stay human-only. Feeding notes to an agent inflates the
prompt and reads today's reason as a permanent rule.

## Judgment calls no tool makes

- **Errors are loud.** Raise with context (`ValueError(f"...{got}")`).
  No bare `except:`, no swallowing to keep going. Fail fast at edges.
- **Guard clauses first.** Validate at the top, happy path unindented.
- **No boolean flag parameters.** `render(x, is_mobile=True)` becomes
  two named functions.
- **Magic numbers** get a named constant with the unit in the name
  (`MAX_RETRY_SECONDS = 30`).
- **Comments explain why, never what.** Delete commented-out code; git
  keeps the history.
- **Types over suppressions.** If the types are wrong, fix the types.
- **Imports**: stdlib, then third-party, then local. One group per
  blank line. No wildcards.
- **Docstrings**: exported functions state their contract, not their
  implementation.
- **Bash**: `set -euo pipefail`, quote every `"$var"`, document exit
  codes in the header.
- **Async**: `await` over promise chains. No `await` in a loop unless
  order matters; batch with `Promise.all`.
- **Size**: a function longer than the cap is fine only when it is one
  flat sequence with nothing worth extracting. If you cannot name the
  halves, it is one job; do not split it.
- **Names say the job**: `classify_intent`, not `process_data2`.
  Booleans read as predicates: `is_ready`, `has_errors`.
- **Commits**: imperative subject ≤ 50 chars, no period. Body wraps at
  72. One logical change per commit; never mix refactor and feature.
- **Testing**: every bug fix ships with its failing-first regression
  test. Report coverage of changed files. Justify any drop in one
  sentence.

## Documentation

Apply to hub documents: READMEs, `SKILL.md` bodies, role files, `mcp/`
docs, `AGENTS.md` prose.

- Prefer small verbs: use, make, put, show, check, test, start, stop.
- One word, one meaning. Do not rotate synonyms inside one document.
- Replace wordy forms: "utilize" to "use", "prior to" to "before",
  "in order to" to "to", "carry out" to "do", "make sure" to "check".
- Keep identifiers, paths, and flags byte-exact as in code.
- Max 20 words per sentence. One topic per sentence. Split, do not join.
- Active voice. Imperative for instructions. Present tense.
- No "-ing" instruction forms ("Checking..." to "Check...").
- Requirements stay modal-plain: MUST / DO NOT, or a direct imperative.
- Paragraph ≤ 6 sentences, one purpose. Three or more items to a list.
- No stacked relative clauses. Split into two sentences.
- Tables, code blocks, frontmatter, and headings keep their exact
  content. This section governs prose only.
