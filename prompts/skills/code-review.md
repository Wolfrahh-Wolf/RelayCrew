# Assignment: `code-review`

- Group: Code Quality
- Used by agents: reviewer
- Purpose: Find real defects and report them with evidence, without editing the code.

## Frontmatter (copy exactly)

```yaml
---
name: code-review
description: "Use when reviewing a change for correctness, maintainability, performance, architecture fit and baseline security, and reporting findings by severity."
---
```

## Out of scope (name the owner, do not teach it)

- In-depth security audit: security-engineering
- Performance tuning technique: the relevant engineering skill

## Research targets

- Documented behaviour of APIs used in the diff

## References: exactly 5 files

| File | Must cover |
|---|---|
| `references/correctness.md` | Logic, edge cases, concurrency, error paths, data integrity, requirement match. |
| `references/maintainability.md` | Readability, complexity, duplication, naming, test quality. |
| `references/performance-review.md` | Review lens for hot paths, queries, memory and network cost. |
| `references/architecture-review.md` | Boundaries, coupling, consistency with ARCHITECTURE.md and ADRs. |
| `references/review-checklist.md` | Ordered checklist including baseline security, severity rules and the finding format. |

## Deliver

Produce `skill-source/code-review/SKILL.md` and every reference above, 6 files in total, in the output format. Run the self-check before you answer.
