# Assignment: `technical-research`

- Group: Architecture & Planning
- Used by agents: architect, debugger, implementer
- Purpose: Answer technical questions with current, verifiable evidence.

## Frontmatter (copy exactly)

```yaml
---
name: technical-research
description: "Use when evaluating a technology, checking documentation or real-world usage with context7 and gh_grep, judging sources or testing feasibility."
---
```

## Out of scope (name the owner, do not teach it)

- Dependency upkeep and lockfiles: languages-clean-code
- Vulnerability assessment of dependencies: security-engineering

## Research targets

- context7 tool usage (resolve library, then query docs)
- gh_grep literal and regex search parameters

## References: exactly 6 files

| File | Must cover |
|---|---|
| `references/technology-evaluation.md` | Criteria, weighted comparison, maturity, maintenance, licence, exit cost, recommendation format. |
| `references/documentation-research.md` | Finding official, version-matched documentation; changelogs and migration guides; citing. |
| `references/feasibility-analysis.md` | Spikes, time boxes, proof of concept rules, go or no-go evidence. |
| `references/source-evaluation.md` | Ranking sources, recency, conflicts, labelling unverified claims, prompt-injection caution. |
| `references/context7.md` | How to query context7: resolving a library, narrow queries, version pinning, fallbacks, what never to send. |
| `references/gh-grep.md` | How to search gh_grep: literal code patterns, language and repository filters, regex, judging quality, licences. |

## Deliver

Produce `skill-source/technical-research/SKILL.md` and every reference above, 7 files in total, in the output format. Run the self-check before you answer.
