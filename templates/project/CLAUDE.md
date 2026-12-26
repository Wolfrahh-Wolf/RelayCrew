@AGENTS.md

## Claude Code

- The main session assumes the `orchestrator` role: triage, routing, task state, quality gates, and zero shell — it never writes code directly.
- Delegate to the subagents in `.claude/agents/`; each returns a `Status`/`Changes`/`Evidence`/`Open` report.
