# Skill Audit: Group 1 — Core Implementation Engineering

Scope: `frontend-engineering`, `backend-engineering`, `api-engineering`, `database-engineering` (`SKILL.md` + `references/*.md`).

---

## 1. `frontend-engineering`

### 1.1 `[ADDRESSED]` `stack-react-nextjs.md` contains backend content instead of React/Next.js frontend rules
- **Affected:** `frontend-engineering/references/stack-react-nextjs.md` (entire file)
- **Issue:** File is titled `# Stack: Next.js Backend (App Router)` and covers Route Handlers, Server Actions, DAL, Prisma, and `nodejs`/`edge` runtimes—violating `frontend-engineering/SKILL.md` ("Do not use for: Next.js server code, Route Handlers, and Server Actions").
- **Hint:** Replace with React 19 / Next.js App Router client/rendering rules (Server vs Client Components, `'use client'` boundaries, hydration, `next/image`, `next/link`, `next/font`).
- **Fix:** Complete rewrite — replaced with React 19/Next.js 15+ client-side rules (Server vs Client Components, hydration, `next/image`, `next/link`, `next/font`, Suspense, RSC protocol, source-of-truth notes).

### 1.2 `[ADDRESSED]` Duplicated UI/a11y rules between `state-and-ui-ux.md` and `accessibility-and-perf.md`
- **Affected:** `frontend-engineering/references/state-and-ui-ux.md`, `frontend-engineering/references/accessibility-and-perf.md`
- **Issue:** Both references repeat 320 CSS px reflow, `:focus-visible` (>= 3:1 contrast, not hidden by sticky UI), `aria-describedby` for field errors, and `aria-live="polite"` / `role="alert"` rules.
- **Hint:** Keep accessibility mechanics (WCAG SCs, focus, ARIA, contrast, reflow) in `accessibility-and-perf.md` and link from `state-and-ui-ux.md`.
- **Fix:** Removed a11y duplicates from `state-and-ui-ux.md`; added `:focus-visible`/`aria-describedby`/`aria-live`/reflow cross-links to `accessibility-and-perf.md`.

### 1.3 `[ADDRESSED]` `SKILL.md` duplicates Core Web Vitals & animation rules from references
- **Affected:** `frontend-engineering/SKILL.md` (lines 46–47), `accessibility-and-perf.md` (lines 42–47, 52)
- **Issue:** `SKILL.md` repeats exact p75 thresholds (`LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1`), `transform`/`opacity` animation rule, and `< 50 ms` main-thread task rule already in `accessibility-and-perf.md`.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave numeric/implementation details in `accessibility-and-perf.md`.
- **Fix:** Removed 2 redundant lines (CWV thresholds, animation rule) from `SKILL.md`; replaced with cross-link reference.

## 2. `backend-engineering`

### 2.1 `[ADDRESSED]` `SKILL.md` duplicates password-hashing parameters from `auth-and-authorization.md`
- **Affected:** `backend-engineering/SKILL.md` (line 42), `auth-and-authorization.md` (line 18)
- **Issue:** Both files state exact `Argon2id (m>=65536, t>=3, p>=4)` and `bcrypt (cost>=12)` parameters.
- **Hint:** Keep the algorithm requirement in `SKILL.md` and leave numeric cost parameters in `auth-and-authorization.md`.
- **Fix:** Removed exact params from `SKILL.md` line 42; kept algorithm names with cross-link to `auth-and-authorization.md`.

### 2.2 `[ADDRESSED]` `error-handling-and-resilience.md` overlaps with `api-engineering` on RFC 9457 and `Idempotency-Key`
- **Affected:** `backend-engineering/references/error-handling-and-resilience.md` (lines 19, 40), `api-engineering/SKILL.md` (lines 39, 41)
- **Issue:** `error-handling-and-resilience.md` defines RFC 9457 `application/problem+json` fields and `Idempotency-Key` HTTP semantics (24 h TTL, 422 on mismatch), which `backend-engineering/SKILL.md` excludes as `api-engineering` territory.
- **Hint:** Keep HTTP contract shapes (`problem+json`, `Idempotency-Key` status/headers) in `api-engineering` and link to it from `error-handling-and-resilience.md`.
- **Fix:** Removed RFC 9457 field definition and Idempotency-Key HTTP semantics from `error-handling-and-resilience.md`; added cross-links to `api-engineering`. Added "See also" section pointing back to `api-engineering`.

### 2.3 `[ADDRESSED]` `caching-and-performance.md` overlaps with `database-engineering` on PgBouncer and N+1 queries
- **Affected:** `backend-engineering/references/caching-and-performance.md` (lines 35, 41)
- **Issue:** Covers PgBouncer transaction-mode traps (session state, advisory locks, prepared statements) and SQL N+1 query remediation, which belong to `database-engineering`.
- **Hint:** Keep application-level pool sizing/timeouts in `caching-and-performance.md` and link PgBouncer/SQL query mechanics to `database-engineering`.
- **Fix:** Removed PgBouncer trap detail and N+1 SQL remediation from `caching-and-performance.md`; replaced with cross-links to `database-engineering`. Added "See also" section pointing to `api-engineering/rate-limiting.md`.

## 3. `api-engineering`

### 3.1 `[ADDRESSED]` `rate-limiting.md` overlaps with `backend-engineering` on Redis internals and client retry/backoff
- **Affected:** `api-engineering/references/rate-limiting.md` (lines 49–60, 64–75), `backend-engineering` (`caching-and-performance.md`, `error-handling-and-resilience.md`)
- **Issue:** `rate-limiting.md` specifies Redis `EVALSHA`/cluster hash-tag implementation and client retry/jitter/backoff rules, despite `api-engineering/SKILL.md` excluding middleware, caching, and handler wiring.
- **Hint:** Keep rate-limit contract, partition keys, and headers in `rate-limiting.md`; move/link Redis atomic counter mechanics and retry/backoff to `backend-engineering`.
- **Fix:** Removed Redis `EVALSHA`/Lua/cluster rules and client retry/backoff rules from `rate-limiting.md`; added cross-links to `backend-engineering`. Content moved to `caching-and-performance.md` (Redis) and `error-handling-and-resilience.md` (client backoff). Added "See also" to both backend files.

### 3.2 `[ADDRESSED]` `rest-and-contracts.md` duplicates HTTP `Cache-Control` / `Vary` rules
- **Affected:** `api-engineering/references/rest-and-contracts.md` (line 44), `backend-engineering/references/caching-and-performance.md` (lines 12, 84)
- **Issue:** Both references state the same `Cache-Control: private`/`no-store` and `Vary: Authorization` rules for authenticated `GET` responses.
- **Hint:** Keep HTTP cache-header semantics in one place (either `api-engineering` for contract headers or `backend-engineering` for caching) and cross-link.
- **Fix:** Replaced 1 line (Cache-Control/Vary rules) in `rest-and-contracts.md` with cross-link to `backend-engineering/references/caching-and-performance.md`.

## 4. `database-engineering` & Cross-Skill

### 4.1 `[IGNORED]` `queries-indexing-perf.md` duplicates connection-pool sizing rules
- **Affected:** `database-engineering/references/queries-indexing-perf.md` (line 80), `stack-postgres.md` (line 41), `backend-engineering/references/caching-and-performance.md` (lines 34–35)
- **Issue:** Pool-sizing guidance (`instances × pool_size < max_connections`) appears in three separate references across two skills.
- **Hint:** Keep DB-side `max_connections` / PgBouncer limits in `database-engineering` (`stack-postgres.md`) and app-side Little's Law pool sizing in `backend-engineering` (`caching-and-performance.md`).
- **Decision:** **No change.** Each occurrence is within scope of its reference: app-side sizing in backend, DB-side limits in DB, pitfall warning in DB queries. Overlap in reference files is acceptable when each stays within its skill's scope.

### 4.2 `[ADDRESSED]` `queries-indexing-perf.md` duplicates keyset pagination rules from `api-engineering`
- **Affected:** `database-engineering/references/queries-indexing-perf.md` (lines 34–42), `api-engineering/references/rest-and-contracts.md` (lines 25–27, 74)
- **Issue:** Both references repeat cursor/keyset pagination, avoiding `OFFSET`, and avoiding `COUNT(*)` on large tables.
- **Hint:** Keep HTTP cursor/page-size contract in `api-engineering` and SQL/Mongo index/tiebreaker mechanics in `database-engineering`.
- **Fix:** Trimmed keyset pagination section in `queries-indexing-perf.md` to SQL-specific mechanics only; added cross-link to `api-engineering` for HTTP cursor contract.
