# RelayCrew Prompt Engineering Guide

Use this skill to turn rough, informal requests into clean, structured prompts for RelayCrew agent teams.

## What it does

When you paste a messy task description — typos, mixed languages, several outcomes bundled together, incomplete — the **RelayCrew Prompt Engineer** skill produces one structured prompt per outcome that the RelayCrew lead can triage and execute without guessing.

## How to use it

1. **In OpenCode** — load this skill from `docs/relaycrew-prompt-engineering/SKILL.md` when you need to structure a request for the lead.
2. **As a human** — read `SKILL.md` to learn how RelayCrew prompts should be shaped (Goal, Context, Scope, Acceptance criteria, etc.).

## Quick reference

| Section | Content |
|---|---|
| Section 1 | Core rule: zero hallucination |
| Section 2 | RelayCrew digest (lead, agents, classes, risk signals, rules) |
| Section 3 | When to ask first (blocking gaps only) |
| Section 4 | Prompt format — schema, output contract, splitting, Clarification rule |
| Section 5 | Worked examples |

## Key principles

- **One outcome per prompt.** Split multi-outcome inputs (Section 4).
- **Never invent facts.** Ask or omit — never guess; max **2** blocking questions, batched once.
- **No "how".** State the outcome; leave the implementation to agents.
- **Conditional approvals** attach to their task, not separate prompts.
- **Clarification rule** is the last line of every emitted prompt.

See `SKILL.md` for the complete spec.
