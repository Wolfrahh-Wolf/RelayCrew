# Stack: Node.js + Express

Runtime and Express 5 traps (assumes Node 22/24/26 LTS + Express 5.x; `.nvmrc` / `engines.node` / lockfile win).
Context7 slugs: `/expressjs/express`, `/nodejs/node`.

## Rules & Traps

- **libuv threadpool:** default 4 threads serve `fs`, `dns.lookup`, `crypto.pbkdf2/scrypt`, and native `argon2`/`bcrypt`; raise `UV_THREADPOOL_SIZE` (before process start, max 1024) on hash-heavy services. Pure-JS `bcryptjs` blocks the event loop — move to `worker_threads`.
- **Saturation metric:** track `perf_hooks.monitorEventLoopDelay()` p99; alert on sustained lag >100 ms.
- **Process policy:** Node ≥15 throws on unhandled rejections by default. Register one `uncaughtException`/`unhandledRejection` handler that logs and triggers graceful shutdown — never resume normal work. Never `.catch(() => {})`.
- **Server timeouts (random 502s):** set `server.keepAliveTimeout` **above** LB idle timeout (ALB 60 s → `65_000`) and `server.headersTimeout` above `keepAliveTimeout`. Lower `server.requestTimeout` (default 300 s) for non-streaming APIs. Global `fetch` (undici) has no total deadline — always pass `AbortSignal.timeout(ms)`.
- **Express 5 breaking shifts:**
  - Async throws/rejections reach error middleware automatically (Express 4 needs wrapper or `next(err)`).
  - Path syntax: no inline regex or bare `*`/`?` — use `/files/*splat` and `/users{/:id}`; validate with schema in handler.
  - `req.body` is `undefined` (not `{}`) when no parser matched; guard before destructuring.
  - Query parser defaults to `simple` (`req.query` is read-only getter); avoid `extended` (prototype-pollution surface).
  - Removed: `app.del`, `req.param()`, `res.json(status, body)`, `res.redirect('back')`. Status must be int 100–999.
- **Middleware order:** `helmet` → request ID + logger → body parsers (explicit `limit`) → auth → routers → 404 → 4-arg error handler (must check `if (res.headersSent) return next(err)`).
- **`trust proxy`:** pass exact hop count/subnet behind a known proxy; `true` allows `X-Forwarded-For` spoofing.
- **Streams & timers:** use `await pipeline(...)` from `node:stream/promises` (not `stream.pipe()`); respect `writable.write() === false` backpressure; call `.unref()` on housekeeping timers so shutdown exits cleanly.
- **App wiring:** split `app.js` (no `listen`) from `server.js` (listen + signals) for `supertest(app)`. Parse `process.env` once at startup (fail fast). Node ≥20.6 supports `node --env-file=.env` for local dev only.

## Failure Modes (Agent Codegen)

- Emits Express 4 route syntax from older training data (`'*'`, inline regex, `app.del`, `req.param()`) — Express 5 rejects these at route registration; use the path syntax above.
- Wraps every async handler in try/catch + `next(err)` boilerplate, or silences errors with `.catch(() => {})` — Express 5 forwards rejections to error middleware automatically.
- Reaches for `bcryptjs` or sync `fs`/`crypto` in request paths — these block the event loop or the libuv pool; keep hashing off the hot path (threadpool note above).
- Sets `trust proxy: true` "because there is a load balancer" — pass the exact hop count or subnet; `true` trusts every `X-Forwarded-*` header.

## Upgrade Traps

| Change | Action |
|---|---|
| Node 22 → 24 LTS: OpenSSL 3.5 at security level 2 | RSA/DSA/DH keys < 2048 bits, ECC < 224 bits, and RC4 fail TLS handshakes — regenerate/replace legacy keys and certs |
| Node 23+ drops 32-bit Windows; 24+ drops 32-bit Linux armv7 | 32-bit targets cannot run the new runtime |
| Node 24 requires macOS 13.5+ | Old dev/CI macOS images need updating |
| Express 4 → 5 | The breaking shifts are listed under Rules & Traps above — run the official codemod, then fix paths, `req.body` guards, and removed APIs |

## Checks

- [ ] Node/Express majors confirmed in lockfile; Express 5 path/`req.body` shifts verified (`context7` or official docs).
- [ ] `keepAliveTimeout`/`headersTimeout` exceed LB idle; every outbound `fetch` uses `AbortSignal.timeout`.
- [ ] Error handler is last, checks `res.headersSent`, and never leaks `err.stack`/`err.message` on 5xx.
- [ ] `SIGTERM` integration test drains in-flight requests, flips readiness, closes pools, exits 0.
