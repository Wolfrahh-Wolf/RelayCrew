# Assignment: `api-engineering`

- Group: Software Engineering
- Used by agents: architect, implementer, reviewer, security-auditor
- Purpose: Design consistent, compatible, well-specified interfaces.

## Frontmatter (copy exactly)

```yaml
---
name: api-engineering
description: "Use when designing, documenting or changing APIs: REST, GraphQL, OpenAPI contracts, versioning, validation, pagination and rate limiting."
---
```

## Out of scope (name the owner, do not teach it)

- Server implementation: backend-engineering
- Human-facing API guides: technical-documentation
- API attack testing: security-engineering

## Research targets

- OpenAPI specification current version
- RFC 9110 HTTP semantics
- RFC 9457 problem details
- graphql

## References: exactly 7 files

| File | Must cover |
|---|---|
| `references/rest.md` | Resource modelling, methods, status codes, idempotency, pagination, filtering, error format. |
| `references/graphql.md` | Schema design, resolvers, N+1, pagination, errors, query cost limits, evolution. |
| `references/api-contracts.md` | Contract-first process and docs/API-CONTRACTS.md; consumers, compatibility, contract tests. |
| `references/openapi.md` | Writing and validating OpenAPI documents, reuse, examples, code generation. |
| `references/versioning.md` | Breaking change rules, strategies, deprecation and sunset. |
| `references/validation.md` | Schema validation at boundaries, allow lists, coercion, error reporting. |
| `references/rate-limiting.md` | Algorithms, keys, headers, distributed limits, client backoff. |

## Deliver

Produce `skill-source/api-engineering/SKILL.md` and every reference above, 8 files in total, in the output format. Run the self-check before you answer.
