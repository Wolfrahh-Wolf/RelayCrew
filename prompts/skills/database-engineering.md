# Assignment: `database-engineering`

- Group: Software Engineering
- Used by agents: architect, implementer, reviewer, debugger
- Purpose: Keep data correct, performant, and safely changeable.

## Frontmatter (copy exactly)

```yaml
---
name: database-engineering
description: "Use when designing, reviewing, or debugging data layers: PostgreSQL, MongoDB, schemas, migrations, queries, indexes, or database performance."
---
```

## Out of scope (name the owner, do not teach it)

- Application caching and connection pooling: load backend-engineering
- Release and deployment rollback: load devops-deployment

## References: exactly 4 files

| File | Must cover |
|---|---|
| `references/stack-postgres.md` | PostgreSQL types, transactions, locking, and version traps. |
| `references/stack-mongodb.md` | MongoDB document modeling, transactions, and version traps. |
| `references/schema-and-migrations.md` | Schema design, safe migrations, and rollback. |
| `references/queries-indexing-perf.md` | Query optimization and indexing. |

## Deliver

Produce `skill-source/database-engineering/SKILL.md` and every reference above, 5 files in total, in the output format. Run the self-check before you answer.
