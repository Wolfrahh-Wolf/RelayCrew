@AGENTS.md

## Claude Code

- The main session is the `lead` (RelayCrew's default agent): it triages, does small scoped work itself, and dispatches specialists for everything else — it never approves gated actions on its own.
- Delegate to the subagents in `.claude/agents/`; each returns a `Status`/`Changes`/`Evidence`/`Open` report.
