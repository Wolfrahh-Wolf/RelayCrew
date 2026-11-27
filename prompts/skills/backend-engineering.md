# Assignment: `backend-engineering`

- Group: Software Engineering
- Used by agents: implementer, reviewer, debugger
- Purpose: Build correct, secure, observable server-side behaviour.

## Frontmatter (copy exactly)

```yaml
---
name: backend-engineering
description: "Use when building, reviewing or debugging server code: Node.js, Express, Python backends, authentication, authorization, errors, caching and performance."
---
```

## Out of scope (name the owner, do not teach it)

- API contract design: api-engineering
- Schema and queries: database-engineering
- Auditing auth for vulnerabilities: security-engineering

## Research targets

- express
- flask
- fastapi
- node.js

## References: exactly 8 files

| File | Must cover |
|---|---|
| `references/nodejs.md` | Runtime model, event loop, async errors, streams, processes, graceful shutdown, configuration. |
| `references/express.md` | Current major version routing, middleware order, async error handling, project layout, hardening hooks. |
| `references/python-backend.md` | Flask and FastAPI structure, dependency handling, WSGI/ASGI, validation, async pitfalls. |
| `references/authentication.md` | Implementing sessions, tokens, password storage, OAuth/OIDC flows, using vetted libraries. |
| `references/authorization.md` | Implementing RBAC and ABAC, object-level checks, deny by default, tenancy. |
| `references/error-handling.md` | Error taxonomy, boundaries, mapping to responses, retries, timeouts, safe messages. |
| `references/caching.md` | Cache layers, keys, TTL, invalidation, stampedes, what must not be cached. |
| `references/backend-performance.md` | Profiling, concurrency, pooling, N+1, backpressure, load testing. |

## Deliver

Produce `skill-source/backend-engineering/SKILL.md` and every reference above, 9 files in total, in the output format. Run the self-check before you answer.
