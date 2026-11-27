# Assignment: `debugging`

- Group: Debugging & Troubleshooting
- Used by agents: debugger
- Purpose: Prove the root cause with evidence before any fix is proposed.

## Frontmatter (copy exactly)

```yaml
---
name: debugging
description: "Use when a bug, crash, failing test or unexplained behaviour needs reproduction, isolation and root-cause analysis."
---
```

## Out of scope (name the owner, do not teach it)

- End-to-end bug delivery procedure: sdlc-workflows
- Production monitoring setup: devops-deployment

## Research targets

- Exact error messages in gh_grep
- Known issues for the library version in context7

## References: exactly 5 files

| File | Must cover |
|---|---|
| `references/bug-reproduction.md` | Minimal reproduction, environment capture, intermittent failures. |
| `references/fault-isolation.md` | Hypotheses, bisection, git bisect, differential testing. |
| `references/logging-tracing.md` | Using logs, traces and debuggers without leaking data; proposing temporary instrumentation for the implementer, since the debugger edits no source. |
| `references/root-cause-analysis.md` | Causal chains, five whys limits, distinguishing trigger, cause and contributing factor. |
| `references/regression-prevention.md` | Failing test, guard rails, follow-ups and a short post-fix record. |

## Deliver

Produce `skill-source/debugging/SKILL.md` and every reference above, 6 files in total, in the output format. Run the self-check before you answer.
