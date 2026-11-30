# Skill Audit: Group 1 — Core Implementation Engineering

Scope: `frontend-engineering`, `backend-engineering`, `api-engineering`, `database-engineering` (`SKILL.md` + `references/*.md`).

---

## 1. `frontend-engineering`

### 1.1 `[ADDRESSED]` `stack-react-nextjs.md` contains backend content instead of React/Next.js frontend rules
- **Affected:** `frontend-engineering/references/stack-react-nextjs.md` (entire file)
- **Issue:** File is titled `# Stack: Next.js Backend (App Router)` and covers Route Handlers, Server Actions, DAL, Prisma, and `nodejs`/`edge` runtimes—violating `frontend-engineering/SKILL.md` ("Do not use for: Next.js server code, Route Handlers, and Server Actions").
- **Hint:** Replace with React 19 / Next.js App Router client/rendering rules (Server vs Client Components, `'use client'` boundaries, hydration, `next/image`, `next/link`, `next/font`).

### 1.2 `[IGNORED]` Duplicated UI/a11y rules between `state-and-ui-ux.md` and `accessibility-and-perf.md`
- **Affected:** `frontend-engineering/references/state-and-ui-ux.md`, `frontend-engineering/references/accessibility-and-perf.md`
- **Issue:** Both references repeat 320 CSS px reflow, `:focus-visible` (>= 3:1 contrast, not hidden by sticky UI), `aria-describedby` for field errors, and `aria-live="polite"` / `role="alert"` rules.
- **Hint:** Keep accessibility mechanics (WCAG SCs, focus, ARIA, contrast, reflow) in `accessibility-and-perf.md` and link from `state-and-ui-ux.md`.

### 1.3 `[ADDRESSED]` `SKILL.md` duplicates Core Web Vitals & animation rules from references
- **Affected:** `frontend-engineering/SKILL.md` (lines 46–47), `accessibility-and-perf.md` (lines 42–47, 52)
- **Issue:** `SKILL.md` repeats exact p75 thresholds (`LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1`), `transform`/`opacity` animation rule, and `< 50 ms` main-thread task rule already in `accessibility-and-perf.md`.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave numeric/implementation details in `accessibility-and-perf.md`.

## 2. `backend-engineering`

### 2.1 `[ADDRESSED]` `SKILL.md` duplicates password-hashing parameters from `auth-and-authorization.md`
- **Affected:** `backend-engineering/SKILL.md` (line 42), `auth-and-authorization.md` (line 18)
- **Issue:** Both files state exact `Argon2id (m>=65536, t>=3, p>=4)` and `bcrypt (cost>=12)` parameters.
- **Hint:** Keep the algorithm requirement in `SKILL.md` and leave numeric cost parameters in `auth-and-authorization.md`.

### 2.2 `[IGNORED]` `error-handling-and-resilience.md` overlaps with `api-engineering` on RFC 9457 and `Idempotency-Key`
- **Affected:** `backend-engineering/references/error-handling-and-resilience.md` (lines 19, 40), `api-engineering/SKILL.md` (lines 39, 41)
- **Issue:** `error-handling-and-resilience.md` defines RFC 9457 `application/problem+json` fields and `Idempotency-Key` HTTP semantics (24 h TTL, 422 on mismatch), which `backend-engineering/SKILL.md` excludes as `api-engineering` territory.
- **Hint:** Keep HTTP contract shapes (`problem+json`, `Idempotency-Key` status/headers) in `api-engineering` and link to it from `error-handling-and-resilience.md`.

### 2.3 `[IGNORED]` `caching-and-performance.md` overlaps with `database-engineering` on PgBouncer and N+1 queries
- **Affected:** `backend-engineering/references/caching-and-performance.md` (lines 35, 41)
- **Issue:** Covers PgBouncer transaction-mode traps (session state, advisory locks, prepared statements) and SQL N+1 query remediation, which belong to `database-engineering`.
- **Hint:** Keep application-level pool sizing/timeouts in `caching-and-performance.md` and link PgBouncer/SQL query mechanics to `database-engineering`.

## 3. `api-engineering`

### 3.1 `[IGNORED]` `rate-limiting.md` overlaps with `backend-engineering` on Redis internals and client retry/backoff
- **Affected:** `api-engineering/references/rate-limiting.md` (lines 49–60, 64–75), `backend-engineering` (`caching-and-performance.md`, `error-handling-and-resilience.md`)
- **Issue:** `rate-limiting.md` specifies Redis `EVALSHA`/cluster hash-tag implementation and client retry/jitter/backoff rules, despite `api-engineering/SKILL.md` excluding middleware, caching, and handler wiring.
- **Hint:** Keep rate-limit contract, partition keys, and headers in `rate-limiting.md`; move/link Redis atomic counter mechanics and retry/backoff to `backend-engineering`.

### 3.2 `[IGNORED]` `rest-and-contracts.md` duplicates HTTP `Cache-Control` / `Vary` rules
- **Affected:** `api-engineering/references/rest-and-contracts.md` (line 44), `backend-engineering/references/caching-and-performance.md` (lines 12, 84)
- **Issue:** Both references state the same `Cache-Control: private`/`no-store` and `Vary: Authorization` rules for authenticated `GET` responses.
- **Hint:** Keep HTTP cache-header semantics in one place (either `api-engineering` for contract headers or `backend-engineering` for caching) and cross-link.

## 4. `database-engineering` & Cross-Skill

### 4.1 `[IGNORED]` `queries-indexing-perf.md` duplicates connection-pool sizing rules
- **Affected:** `database-engineering/references/queries-indexing-perf.md` (line 80), `stack-postgres.md` (line 41), `backend-engineering/references/caching-and-performance.md` (lines 34–35)
- **Issue:** Pool-sizing guidance (`instances × pool_size < max_connections`) appears in three separate references across two skills.
- **Hint:** Keep DB-side `max_connections` / PgBouncer limits in `database-engineering` (`stack-postgres.md`) and app-side Little's Law pool sizing in `backend-engineering` (`caching-and-performance.md`).

### 4.2 `[IGNORED]` `queries-indexing-perf.md` duplicates keyset pagination rules from `api-engineering`
- **Affected:** `database-engineering/references/queries-indexing-perf.md` (lines 34–42), `api-engineering/references/rest-and-contracts.md` (lines 25–27, 74)
- **Issue:** Both references repeat cursor/keyset pagination, avoiding `OFFSET`, and avoiding `COUNT(*)` on large tables.
- **Hint:** Keep HTTP cursor/page-size contract in `api-engineering` and SQL/Mongo index/tiebreaker mechanics in `database-engineering`.
