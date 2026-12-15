# Global Agent Adapters

`~/.agents/` is the source of truth for shared agent behavior.

No single native agent format fits every client. Instead, the installer
connects the hub to each client. It does this only where the client
supports a compatible global convention.

## Shared layers

- `AGENTS.md`: universal engineering and safety rules.
- `route.yaml`: Major routing policy.
- `skills/`: reusable workflows.
- `opencode/subagent/`, `copilot/agents/`: the spawn roles.
- `bin/`: local verification and maintenance commands.

## Adapter policy

- OpenCode receives native agent symlinks.
- Codex, pi, Gemini, and Copilot receive instruction adapters or their native global files when available.
- The installer preserves existing tool-specific files. It reports conflicts instead of silently replacing them.

## Add a role

1. Add the role file to `~/.agents/opencode/subagent/` and
   `~/.agents/copilot/agents/`, one file per frontmatter dialect.
2. Register the role in `route.yaml` under `spawn_roles:`.
3. Run `~/.agents/install.sh`.
4. Run `~/.agents/bin/verify-global-agents`.
5. Test the role in each client that supports native subagents.
