# Stack: Next.js Backend (App Router)

Breaking shifts and trust-boundary traps for Next.js 15+ App Router (`package.json` wins).
Context7 slugs: `/vercel/next.js`.

## Rules & Traps

- **Caching flip (Next.js 15+):** `fetch()`, `GET` Route Handlers, and Client Router Cache are **uncached (`no-store` / `staleTime: 0`) by default** — never assume 14.x `force-cache`. Pick explicitly per query: `no-store`, `next: { revalidate: N }`, or `next: { tags: [...] }` + `revalidateTag(...)`. Never cache user-scoped reads using `cookies()`/`headers()`.
- **Async dynamic APIs (mandatory in 15+):** `cookies()`, `headers()`, `draftMode()`, `params`, and `searchParams` are **async** — always `await` them.
- **Runtime selection:** default `export const runtime = 'nodejs'` (required for DB pools, Argon2/bcrypt, Prisma, Node APIs). Use `edge` only for stateless header/geo routing or lightweight `middleware.ts`.
- **Server Action security:** **every `'use server'` function is a public HTTP POST endpoint.** Never rely on UI hiding or `middleware.ts` alone (CVE-2025-29927 middleware-bypass risk) — re-verify authn, authz, and Zod validation inside every Server Action, Route Handler, and DAL call.
- **Data Access Layer (DAL):** isolate DB queries and secrets in `import 'server-only'` modules returning explicit DTOs — never pass raw ORM rows across the RSC boundary into Client Components.
- **Next.js traps:**
  - `redirect()` and `notFound()` work by throwing (`NEXT_REDIRECT`) — call them **outside** `try/catch` (or rethrow `isRedirectError`).
  - Cache `new Pool()` / `new PrismaClient()` on `globalThis` in non-production to prevent HMR connection exhaustion.
  - `NEXT_PUBLIC_*` env vars are inlined into client JS at build time — keep secrets unprefixed and `server-only`.

## Failure Modes (Agent Codegen)

- Applies `dynamic = 'force-dynamic'` or blanket `cache: 'no-store'` to silence caching bugs — pick the strategy per query (caching bullet above).
- Mutates in Server Actions without `revalidatePath`/`revalidateTag`/`redirect` — cached reads serve stale data after the action.
- Puts `'use server'` on shared/util modules — every export in such a module becomes a public POST endpoint; keep action modules action-only.
- Ships containers with `next start` + full `node_modules` — use `output: 'standalone'` unless the project documents another deploy mode.

## Upgrade Traps (15 → 16)

| Change | Action |
|---|---|
| Turbopack stable, default for `next dev`/`next build` | Verify build config; `experimental.turbopack` moves to top-level `turbopack` |
| `middleware.ts` convention → `proxy.ts` | Codemod migrates; rename the file and re-check matchers/auth |
| Synchronous `cookies()`/`headers()`/`draftMode()` access removed (15's compat shim gone) | All dynamic APIs must be awaited (Rules above) |
| `next lint` → ESLint CLI; `experimental_ppr` route config removed | Update scripts/config; the official codemod handles most |

## Checks

- [ ] Next.js version in `package.json` verified (`context7` or official docs).
- [ ] Every Server Action, Route Handler, and DAL function enforces authn, authz, and Zod validation.
- [ ] Server-only DB/secret modules import `'server-only'`; no `redirect()` trapped inside `try/catch`.
