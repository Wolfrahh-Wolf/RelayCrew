# Assignment: `backend-engineering`

- Group: Software Engineering
- Used by agents: implementer, reviewer, debugger
- Purpose: Deliver secure, observable, production-ready server behaviour.

## Frontmatter (copy exactly)

```yaml
---
name: backend-engineering
description: "Use when building, reviewing, or debugging server-side code: Node/Express, Python, Next.js server, Java, C++, auth, error handling, caching, or performance."
---
```

## Out of scope (name the owner, do not teach it)

- HTTP, OpenAPI, or GraphQL contract design and rate-limit headers: load api-engineering
- Schema design, queries, indexes, and migrations: load database-engineering
- Deep threat modeling and vulnerability audits: load security-engineering

## References: exactly 8 files

| File | Must cover |
|---|---|
| `references/stack-node-express.md` | Node.js runtime, Express middleware, async errors, and streams. |
| `references/stack-python-backend.md` | Flask or FastAPI structure, Pydantic, WSGI/ASGI, and async traps. |
| `references/stack-nextjs-backend.md` | Next.js App Router server code, caching, and Edge versus Node runtime. |
| `references/stack-java.md` | Java LTS and Spring Boot structure, concurrency, exceptions, and build tooling. |
| `references/stack-cpp.md` | Modern C++ services, ownership, concurrency, sanitizers, and CMake. |
| `references/auth-and-authorization.md` | Sessions, JWT/OIDC, password hashing, RBAC/ABAC, and tenant checks. |
| `references/error-handling-and-resilience.md` | Error taxonomy, safe error mapping, timeouts, retries, and graceful shutdown. |
| `references/caching-and-performance.md` | Cache layers, TTL and jitter, stampede locks, pooling, N+1, and backpressure. |

## Deliver

Produce `skill-source/backend-engineering/SKILL.md` and every reference above, 9 files in total, in the output format. Run the self-check before you answer.
