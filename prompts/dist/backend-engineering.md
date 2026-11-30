# RelayCrew Skill Authoring Brief (v2 — Delta-Only Spec)

You are writing **one skill** for RelayCrew. Follow this spec strictly so skills stay minimal, non-redundant, and effective across **OpenCode**, **Claude Code**, and **Antigravity**.

## 1. Core Principles

1. **Delta-only knowledge:** Assume the agent is a senior engineer. Do **not** teach basic language syntax, textbook SOLID/OOP, or standard HTTP verbs. Teach only opinionated defaults, decision tables, version-specific traps, and anti-footguns.
2. **Single source of truth:** Global rules (triage, handoff, report format, `context7`/`gh_grep` policy, approvals, docs sync, safety) live in `AGENTS.md`. Never repeat them in `SKILL.md` or `references/`.
3. **Platform-neutral:** Never name platform-specific tool names (`view_file`, `Bash`, etc.); say "search the code", "run the command".
4. **Splitting rule:** Split a reference *only* when it exceeds **160 lines** or mixes **two independent task triggers** where loading one drags in unused noise. Every split file must be self-contained with zero overlapping rules.
5. **Version & safety discipline:** Check current versions via `context7` / `gh_grep` / official docs; mark unconfirmed claims `(unverified)`. Never include real secrets, tokens, PII, or internal hostnames (`<API_TOKEN>` only).

---

## 2. `SKILL.md` Template

- **Target:** **45–75 lines** (~2.0–3.5 KB) · **Hard cap:** **100 lines** (~4.5 KB).
- Use **exactly** these level-two headings in this order:

~~~~markdown
---
name: <copy from assignment>
description: "<copy from assignment, character for character>"
---

# <Skill Title>

<1–2 sentences: what this skill achieves.>

## When to use

- <concrete triggers>

## Do not use for

- <topic>: load `<owning-skill>`.

## References

Open only what the task needs (1 `stack-*` ref + 1–3 task refs, max 4 total).

| Read | When |
|---|---|
| [references/<name>.md](references/<name>.md) | <exact task signal> |

## Standards

- <8–12 non-negotiable, testable domain rules. No AGENTS.md duplicates.>

## Verification

- [ ] <4–7 concrete yes/no checks or commands.>
~~~~

*(Optional: add a 1–2 line `Research:` note inside `## Standards` only if specific `context7`/`gh_grep` queries are critical for this skill.)*

---

## 3. `references/*.md` Template

- **Target:** **70–130 lines** (~3.5–6.5 KB) · **Hard cap:** **160 lines** (~8 KB).
- **Do NOT include** `## Contents`, `## Sources`, `## Verify with context7 and gh_grep`, or redundant `## Common mistakes` / `## Checklist` sections that just restate `## Guidance`.
- Start with `# <Reference Title>` and 1 sentence stating scope + assumed versions. Use flexible, high-signal headings such as:
  - `## Rules & Decisions` (decision tables, thresholds, opinionated defaults)
  - `## Patterns & Pitfalls` (non-obvious traps with minimal bad → good code)
  - `## Checks` (only if extra reference-specific verification is needed beyond `SKILL.md`)

---

## 4. Ownership Map

Each topic has one home. If your text touches another skill's topic, write one line naming that skill and stop.

| Skill | References it owns |
|---|---|
| `architecture-planning` | requirements-and-acceptance, system-design-and-adrs, task-breakdown-and-estimation, tech-evaluation-and-spikes |
| `frontend-engineering` | stack-react-nextjs, stack-jinja-html, state-and-ui-ux, accessibility-and-perf |
| `backend-engineering` | stack-node-express, stack-python-backend, stack-nextjs-backend, stack-java, stack-cpp, auth-and-authorization, error-handling-and-resilience, caching-and-performance |
| `api-engineering` | rest-and-contracts, openapi-and-versioning, graphql, rate-limiting |
| `database-engineering` | stack-postgres, stack-mongodb, schema-and-migrations, queries-indexing-perf |
| `testing-engineering` | strategy-and-tdd, unit-and-integration, e2e-and-playwright, test-design-and-doubles |
| `code-review` | review-guide |
| `debugging` | debugging-playbook |
| `security-engineering` | threat-model-and-owasp, auth-api-data-security, secrets-and-deps, infra-and-cicd-security, audit-reporting |
| `git-version-control` | git-and-gh-workflow |
| `devops-deployment` | containers-and-envs, cicd-pipelines, release-rollback-monitoring |
| `technical-documentation` | readme-changelog-sync, specs-and-api-docs |
| `project-ops` | onboarding-and-playbooks, tasks-and-memory |

---

## 5. Output Format & Self-Check

Deliver `skill-source/<skill>/SKILL.md` and `skill-source/<skill>/references/*.md` (only the assigned files). Before finishing, verify:
- [ ] `SKILL.md` is ≤ 100 lines (target 45–75) with exact frontmatter and required headings.
- [ ] Every reference is ≤ 160 lines (target 70–130), self-contained, and delta-only.
- [ ] Zero `AGENTS.md` or cross-file rule duplication.
- [ ] All relative links resolve; no secrets or `TODO`/`TBD` placeholders.

---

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
