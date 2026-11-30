# Rate Limiting

Delta rules for choosing algorithms, partition keys, headers, distributed counters, and client backoff for HTTP APIs (RFC 9110 `429`/`Retry-After`; IETF RateLimit headers draft; Redis 7+).

## Rules & Decisions

### Where and in what order
- Enforce limits **before** auth-heavy work, DB access, or downstream calls; a limiter after the query protects nothing.
- Layer them; one layer is never enough:

| Layer | Limit | Protects |
|---|---|---|
| Edge / gateway | Per-IP burst + global concurrency | Scrapers, floods, pre-auth endpoints |
| Application | Per API key / user / tenant quota | Fair use, paid tiers |
| Outbound | Per-dependency budget and circuit breaker | Third-party quotas, your own services |

- Pre-auth endpoints (login, signup, password reset, OTP) get a **stricter** per-IP **and** per-account limit; account-keyed limits stop distributed guessing against one user.
- Expensive operations (exports, search, GraphQL) use a **cost-weighted** limiter (tokens = cost), not flat request counts.

### Algorithm choice
| Goal | Use | Trap |
|---|---|---|
| Allow bursts, then sustain a rate | Token bucket | Capacity `C` sets worst-case burst; size it deliberately |
| Smooth, exact per-window quota | Sliding window (log or counter) | Log variant stores one entry per request: memory scales with limit |
| Cheapest approximate limit | Fixed window | Up to `2×limit` across a boundary |
| Cap in-flight work, not rate | Concurrency limiter (semaphore) | Needed for slow endpoints; rate limits don't bound parallelism |

Default: token bucket at the edge, sliding-window counter per key in the app.

### Partition keys
| Key | Use when | Never |
|---|---|---|
| API key | Partner/developer APIs | Log or echo the key in limiter state names; hash it |
| User ID (verified) | Authenticated user quotas | Take it from a client header or body |
| Tenant ID | Multi-tenant fairness | Rely on it alone, one user can exhaust the tenant |
| IP | Unauthenticated routes | Sole key behind NAT/VPN for authenticated routes; trust `X-Forwarded-For` only from known proxies |

- Priority: API key > verified user > IP. Normalise IPv6 to a `/64` prefix before keying, or one host rotates through addresses.
- Fail mode is a decision: limiter store down → **fail open** for general traffic (availability), **fail closed** for auth/OTP endpoints. Record it in `docs/API-CONTRACTS.md`.

### Response headers
- Always send `Retry-After` (delta-seconds integer) on `429` and `503`; it is the only header with settled semantics.
- Two header families exist; pick one project-wide and document it:
  - **Legacy per-field** (widely deployed, not standardised): `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` (delta-seconds, never an epoch).
  - **IETF draft** (draft-ietf-httpapi-ratelimit-headers, still a draft in 2026): structured `RateLimit-Policy: "burst";q=100;w=60` and `RateLimit` with remaining/reset parameters (exact parameter syntax: verify against the current draft, unverified).
- Send them on successful responses too so clients self-throttle; keep values consistent with the enforcing counter (compute once per request).
- `429` body is `application/problem+json` (see `rest-and-contracts.md`); never reveal other clients' usage.

### Redis implementation rules
- Do read-modify-write in **one atomic unit**: a Lua script (`EVALSHA`) or `INCR`+`EXPIRE` set via a single script. `MULTI/EXEC` alone does not make check-then-act atomic.
- Use Redis server time (`TIME`) inside the script, not client clocks, or skewed app nodes over/under-admit.
- Set a TTL on every key (window + slack); unbounded keys leak memory.
- Cluster: all keys touched by one script must share a hash tag (`rl:{user42}:...`).
- Sliding-window log members must be unique (`now-requestId`), and the log is trimmed on every call.
- Count the request **before** the work for protection; refund on rejected-by-validation only if the policy says so.

### Client backoff (document in the contract)
- Honor `Retry-After` as a floor; add full jitter (random in `[0, delay]`), then exponential growth capped at a max; stop after N attempts (3–5).
- Retry only `429`, `503`, and network errors on idempotent methods; non-idempotent `POST` needs an `Idempotency-Key` first.
- Server escalation: repeated `429` from one key within a window may raise `Retry-After`; do not hand out `Retry-After` > 60s on interactive endpoints.

## Patterns & Pitfalls

```ts
// Bad: non-atomic check-then-act, client clock, no TTL, runs after DB read
const row = await db.user.findUnique(...);
const n = await redis.get(key); if (+n >= LIMIT) return res.sendStatus(429);
await redis.set(key, +n + 1);

// Good: first middleware; one atomic script decides and returns remaining/reset
const [allowed, remaining, resetSec] = await redis.evalSha(TOKEN_BUCKET_SHA, {
  keys: [`rl:{${keyId}}`], arguments: [String(capacity), String(refillPerSec), String(cost)],
}); // script uses redis.call('TIME'), HSET, PEXPIRE
if (!allowed) return res.set('Retry-After', String(resetSec)).status(429).type('application/problem+json').json(problem429);
```

| Pitfall | Effect | Fix |
|---|---|---|
| In-process counter on N instances | Effective limit = limit × N | Shared store or gateway-level limiter |
| Trusting `X-Forwarded-For` blindly | Attacker spoofs a fresh IP each request | Take the right-most trusted hop; configure proxy trust |
| Epoch in `RateLimit-Reset` | Clock-skew errors | Delta-seconds |
| No jitter in client backoff | Synchronized retry storms | Full jitter |
| One global limit for login | Lockout DoS of real users, or no protection per account | Separate per-IP and per-account limits with escalating delay |

## Checks

- [ ] The limiter is the first middleware on every public route; authenticated routes are not keyed by IP alone.
- [ ] Counter updates are atomic, TTL'd, use server time, and share hash tags in cluster mode.
- [ ] A load test shows `429` + `Retry-After` and consistent headers across multiple app instances.
- [ ] Fail-open/closed behavior and the chosen header family are recorded in `docs/API-CONTRACTS.md`.
