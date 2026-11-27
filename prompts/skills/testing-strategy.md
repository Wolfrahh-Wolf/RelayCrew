# Assignment: `testing-strategy`

- Group: Testing & Validation
- Used by agents: tester, reviewer
- Purpose: Give the cheapest reliable evidence that behaviour meets acceptance criteria.

## Frontmatter (copy exactly)

```yaml
---
name: testing-strategy
description: "Use when planning, writing or running tests: unit, integration, end-to-end, Playwright, regression and coverage."
---
```

## Out of scope (name the owner, do not teach it)

- Test-first cycle, test doubles and fixtures: test-driven-development
- Security testing: security-engineering

## Research targets

- playwright
- jest or vitest
- pytest

## References: exactly 7 files

| File | Must cover |
|---|---|
| `references/test-pyramid.md` | Level selection, risk-based allocation, anti-patterns. |
| `references/unit-testing.md` | Scope, structure, naming, determinism, boundaries and error paths. |
| `references/integration-testing.md` | Real dependencies, containers, databases, contracts, isolation and cleanup. |
| `references/e2e-testing.md` | Critical journeys, environments, test data, flakiness control. |
| `references/playwright.md` | Locators, assertions, fixtures, auth state, traces, CI, using the Playwright MCP against local or test environments only. |
| `references/regression-testing.md` | Reproduce before fix, selection, suite upkeep, quarantine rules. |
| `references/test-coverage.md` | Meaning and limits of coverage, branch coverage, thresholds, gap analysis. |

## Deliver

Produce `skill-source/testing-strategy/SKILL.md` and every reference above, 8 files in total, in the output format. Run the self-check before you answer.
