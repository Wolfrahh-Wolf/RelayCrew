# Assignment: `system-architecture`

- Group: Architecture & Planning
- Used by agents: architect
- Purpose: Produce the simplest design that meets the quality attributes, with trade-offs recorded.

## Frontmatter (copy exactly)

```yaml
---
name: system-architecture
description: "Use when designing or changing system structure, component boundaries, data flow, scalability or design patterns, or when recording an architecture decision."
---
```

## Out of scope (name the owner, do not teach it)

- API shapes: api-engineering
- Schema design: database-engineering
- Writing ARCHITECTURE.md prose conventions: technical-documentation
- Threat modelling: security-engineering

## Research targets

- Architecture decision record formats
- Resilience patterns in the project stack

## References: exactly 5 files

| File | Must cover |
|---|---|
| `references/architecture-patterns.md` | Layered, modular monolith, hexagonal, event-driven, microservices; when each fits and fails. |
| `references/system-design.md` | Method: constraints, boundaries, interfaces, data flow, failure modes, trade-off analysis. |
| `references/scalability.md` | Capacity estimates, statelessness, partitioning, replication, queues, load balancing, resilience. |
| `references/design-patterns.md` | Practical creational, structural and behavioural patterns, and over-engineering warnings. |
| `references/adr.md` | When to write an ADR, docs/adr/ numbering, template, status and supersession. |

## Deliver

Produce `skill-source/system-architecture/SKILL.md` and every reference above, 6 files in total, in the output format. Run the self-check before you answer.
