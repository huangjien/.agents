# Major Agent System

A cross-tool agent routing system with one entry point: **Major**. Major
classifies user intent, then dispatches to a matching skill through the
rules in [`route.yaml`](./route.yaml).

`~/.agents/` is the canonical hub. Client-specific directories are
adapters, not separate sources of truth.

## Quick start

```bash
# 1. Install symlinks across the supported tools
~/.agents/install.sh

# 2. (OpenCode) Switch to Major as your default agent
#    /agents → select "major"
```

For VS Code Copilot setup notes, read
`copilot/copilot-instructions.md`.

## What you get

| Path | Purpose |
|---|---|
| `AGENTS.md` | Cross-tool standards, read by every tool |
| `route.yaml` | Routing rules — the single source of truth for who-does-what |
| `skills/` | The skill library `route.yaml` dispatches to |
| `opencode/`, `copilot/` | Tool-specific role definitions |
| `adapters/` | Client integration notes |
| `bin/` | Verification and maintenance commands |
| `install.sh` | One-shot installer (idempotent) |
| `.github/workflows/hub-ci.yml` | CI pipeline |

Run `bin/test-hub` to check the hub's own consistency. It verifies the
route schema, skill frontmatter, model separation, prose style, secret
scan, size caps, and code rules.

## How routing works

```
user message
     │
     ▼
┌─────────────────┐
│      MAJOR      │  ← reads route.yaml, classifies intent
└────────┬────────┘
         │
         ▼ skills-first: load the matched skill in-context
         │ (only under spawn conditions)
         ▼ spawn for context isolation
   researcher (fan-out search)   reviewer (fresh verification,
                                  different model family than author)
```

Major classifies and dispatches. Simple things (greetings, identity
questions, one-line factoids) it handles directly.

## Editing the system

- **Change routing**: edit `route.yaml`. The YAML is read live; no
  reinstall needed.
- **Tune Major's behavior**: edit `opencode/agent/major.md` (OpenCode) or
  `copilot/major.agent.md` (Copilot).
- **Tune cross-tool behavior**: edit `AGENTS.md`.
- **Add a skill**: create `skills/<name>/SKILL.md`. Its frontmatter
  `name:` must match the directory name.
- **Add a spawn role**: write the role in both dialects under
  `opencode/subagent/` and `copilot/agents/`, register it in
  `route.yaml`, then re-run `install.sh`.

Verification roles must run on a different model family than authoring.
`bin/_check_model_separation` enforces this across pi, OpenCode, and
Copilot.

## Skills

`skills/` is the single source of truth for agent skills. Each skill gets
one directory with a `SKILL.md`. Skill bodies load on demand; the
frontmatter `description` is the index.

VS Code and GitHub Copilot discover these natively. Copilot also reads
`~/.copilot/skills/`.

### Skill evolution wiki

`wiki/` accumulates failure and success patterns and compiles them into
audited skill edits. The `skill-wiki` skill drives it. The wiki never
enters always-on context. See `wiki/README.md`.

## Uninstall

```bash
# Remove symlinks (source files in ~/.agents/ are untouched)
rm ~/.config/opencode/agent/major.md
rm ~/.config/opencode/agents/{reviewer,researcher}.md
rm ~/.copilot/agents/{reviewer,researcher}.agent.md
rm ~/AGENTS.md

# Optionally remove the source entirely
rm -rf ~/.agents/
```

## Design principles

1. **One source of truth** — everything in `~/.agents/`, tools read via
   symlink.
2. **Classify, don't guess** — Major never acts on complex requests
   without classifying first.
3. **Delegate, don't hoard** — anything matching a subagent's domain is
   delegated.
4. **Cost-aware** — tier hints in `route.yaml` guide model choice.
5. **No silent delegation** — always announce before invoking.
6. **Idempotent install** — re-running `install.sh` is always safe.
