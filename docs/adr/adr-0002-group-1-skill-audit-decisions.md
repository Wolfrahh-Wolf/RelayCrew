# ADR-0002: Group 1 Skill Audit Decisions

Status: **Accepted**
Date: 2026-12-01
Scope: `docs/skill-audits/group-1-core-implementation-engineering.md` (`frontend-engineering`, `backend-engineering`, `api-engineering`, `database-engineering`)

## Decisions

| ID | Decision | Action | One-line Justification |
|---|---|---|---|
| 1.1 | `[ADDRESSED]` | Replace `frontend-engineering/references/stack-react-nextjs.md` with React 19 / Next.js App Router client & rendering rules | File was an accidental copy of Next.js backend rules, violating skill boundaries. |
| 1.2 | `[IGNORED]` | Leave as-is | Self-contained a11y/reflow reminders in `state-and-ui-ux.md` prevent blind spots under the 2–4 reference load cap. |
| 1.3 | `[ADDRESSED]` | Trim numeric CWV thresholds and `< 50 ms` / `transform` detail from `frontend-engineering/SKILL.md` | Tier 2 should hold high-level guardrails while `accessibility-and-perf.md` holds numeric targets. |
| 2.1 | `[ADDRESSED]` | Trim numeric Argon2id/bcrypt parameters from `backend-engineering/SKILL.md` and point to `auth-and-authorization.md` | Avoids repeating exact numeric cost parameters across Tier 2 and Tier 3. |
| 2.2 | `[IGNORED]` | Leave as-is | Server-side error mapping and transactional idempotency storage belong in `error-handling-and-resilience.md` when `api-engineering` is not loaded. |
| 2.3 | `[IGNORED]` | Leave as-is | Application/ORM-side pooling and N+1 rules in `caching-and-performance.md` complement `database-engineering` without contradiction. |
| 3.1 | `[IGNORED]` | Leave as-is | Atomic Redis counter and `Retry-After` backoff rules keep `rate-limiting.md` actionable as a single reference. |
| 3.2 | `[IGNORED]` | Leave as-is | `rest-and-contracts.md` covers HTTP contract headers while `caching-and-performance.md` covers cache layers. |
| 4.1 | `[IGNORED]` | Leave as-is | One-line pool-cap pitfall in `queries-indexing-perf.md` protects DB capacity without duplicating Little's Law sizing. |
| 4.2 | `[IGNORED]` | Leave as-is | `api-engineering` owns the HTTP cursor contract while `queries-indexing-perf.md` owns SQL keyset/index mechanics. |
