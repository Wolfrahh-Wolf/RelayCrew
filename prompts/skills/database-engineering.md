# Assignment: `database-engineering`

- Group: Software Engineering
- Used by agents: architect, implementer, reviewer, debugger
- Purpose: Keep data correct, performant and safely changeable.

## Frontmatter (copy exactly)

```yaml
---
name: database-engineering
description: "Use when designing, querying, indexing or migrating data: relational design, SQL, PostgreSQL, MongoDB, ORMs, transactions and query optimisation."
---
```

## Out of scope (name the owner, do not teach it)

- Application-level caching: backend-engineering
- Database access control audit: security-engineering

## Research targets

- postgresql
- mongodb
- prisma
- sqlalchemy

## References: exactly 9 files

| File | Must cover |
|---|---|
| `references/relational-design.md` | Entities, keys, normalisation, constraints, relationships, deliberate denormalisation. |
| `references/sql.md` | Joins, aggregation, CTEs, window functions, NULL semantics, parameterised queries. |
| `references/postgresql.md` | Types, constraints, roles, extensions, locking behaviour, vacuum, operational checks. |
| `references/mongodb.md` | Document modelling, embedding versus referencing, aggregation, consistency settings. |
| `references/orms.md` | Prisma and SQLAlchemy patterns, loading strategies, raw SQL escape hatches, pitfalls. |
| `references/indexing.md` | Index types, composite order, partial and covering indexes, write cost. |
| `references/query-optimization.md` | Reading EXPLAIN output, statistics, rewriting queries, measuring. |
| `references/transactions.md` | ACID, isolation levels, anomalies, locking, retries, idempotency. |
| `references/migrations.md` | Expand and contract, zero-downtime changes, backfills, rollback, testing on realistic data. |

## Deliver

Produce `skill-source/database-engineering/SKILL.md` and every reference above, 10 files in total, in the output format. Run the self-check before you answer.
