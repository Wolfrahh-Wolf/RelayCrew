# Assignment: `sdlc-workflows`

- Group: Delivery & Project Operations
- Used by agents: orchestrator, implementer
- Purpose: Provide step-by-step playbooks that coordinate the other skills without repeating them.

## Frontmatter (copy exactly)

```yaml
---
name: sdlc-workflows
description: "Use for end-to-end procedures: feature development, bug fixing, onboarding an existing project and large codebase refactoring."
---
```

## Out of scope (name the owner, do not teach it)

- Handoff, verification, approvals, triage: these are rules in AGENTS.md; link, never restate differently
- Techniques owned by other skills: name the skill instead

## Research targets

- Incremental delivery and strangler pattern practices

## References: exactly 4 files

| File | Must cover |
|---|---|
| `references/feature-development.md` | From request to done, with stage inputs, outputs and exit checks. |
| `references/bug-fixing.md` | Reproduce, diagnose, fix, add regression test, verify, document. |
| `references/project-onboarding.md` | Discovering stack and commands, filling AGENTS.md placeholders, bootstrapping docs/ without inventing facts. |
| `references/codebase-refactoring.md` | Safety net, incremental plan, checkpoints, rollback. |

## Deliver

Produce `skill-source/sdlc-workflows/SKILL.md` and every reference above, 5 files in total, in the output format. Run the self-check before you answer.
