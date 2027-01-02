# Stack: Svelte + SvelteKit

Runes, load/actions, SSR and SvelteKit 3 migration traps (assumes Svelte 5.x + SvelteKit 3.x, latest stable at writing; many projects are still on Kit 2; the project's locked version wins).
Context7 slugs: `/sveltejs/svelte`, `/sveltejs/kit`.

## Rules & Decisions

### Runes
| Need | Use | Avoid |
|---|---|---|
| Local state | `$state` (`$state.raw` for large, replace-only data) | Deep proxies on big arrays |
| Derived value | `$derived` / `$derived.by` | `$effect` that assigns state |
| Sync with the outside world (DOM, subscriptions) | `$effect` with a cleanup return | `$effect` for data flow |
| Props | `let { value = $bindable() } = $props()` | `export let` in runes code |

- Effects do not run during SSR. Reads after `await` or inside `setTimeout` are not tracked.
- `$state` objects are proxies: use `$state.snapshot` before `structuredClone` or third-party APIs.
- Destructuring a reactive object copies values; reactivity is lost.
- Shared state lives in `.svelte.ts`; export an object or getters, not a reassigned `$state` binding.

### Data and mutations
| Need | Use |
|---|---|
| Secrets, DB, cookies | `+page.server.ts` `load` |
| Public API also usable on the client | Universal `+page.ts` `load` with the provided `fetch` |
| Form mutation that works without JS | Form `actions` + `use:enhance` |
| Typed client-to-server calls | Remote functions (still **experimental**, needs opt-in) |

- Server module-level variables are shared across users: keep per-request data in `event.locals`.
- A layout guard does not protect actions or `+server` handlers: authorize in each (or in `handle`).
- Untracked `load` inputs do not rerun: read `params`/`url` inside `load`, or use `depends`.

### SvelteKit 3 (post-cutoff)
| Kit 2 | Kit 3 |
|---|---|
| `svelte.config.js` | Options passed to `sveltekit()` in `vite.config.ts` |
| `$lib` | `#lib` via `package.json` `imports`, with file extensions |
| `$app/stores` | Removed: `$app/state` |
| `$app/environment` | `$app/env` |
| `$env/*` | Deprecated: `$app/env/private`, `$app/env/public` |
| `error(400, { message, code })` | `error(400, message, { code })` |
| `redirect(307, externalUrl)` | Needs `{ external: true }` or an origin allowlist |
| `invalidateAll` | `refreshAll` |
| `csrf.checkOrigin` | `csrf.trustedOrigins` |
| `src/params/*` | `src/params.ts` with `defineParams` |

- `handleError` now receives **expected** errors too: filter before alerting.
- `goto` rejects unresolvable URLs; use `window.location` for external ones.
- Cookie `path` now defaults to `/`; set it explicitly for scoped cookies.
- Minimums: Node 22.17, TypeScript 6, Svelte 5.57.1, Vite 8.0.12. Migrate with `npx sv migrate sveltekit-3`.

### Svelte 5.62 deprecations (Dec 2026)
- Deprecated: `use:` actions (→ `{@attach}`), `class:` directives (→ `class` attribute), legacy pre-runes mode, and `{#await}` blocks when `experimental.async` is on. Confirm against the locked Svelte version before migrating.

### Failure modes (agent codegen)

- Emits pre-runes syntax: `$:` reactive statements, `export let`, `$store` auto-subscriptions, `<slot>`/`$$props` — runes + snippets are the current contract, and Kit 3 removes `$app/stores` entirely.
- Mixes Kit 2 and Kit 3 APIs in one project (`$lib` vs `#lib`, old `error()` signature) — pick per the locked major (Kit 3 table above).
- Uses `use:` actions or `class:` directives in new code — deprecated in Svelte 5.62+ (→ `{@attach}`, `class` attribute).

## Patterns & Pitfalls

```svelte
<script lang="ts">
  let { items } = $props();
  // Bad: extra render pass, wrong during SSR
  let total = $state(0);
  $effect(() => { total = items.reduce((s, i) => s + i.price, 0); });
  // Good
  const sum = $derived(items.reduce((s, i) => s + i.price, 0));
</script>
```

| Pitfall | Effect | Fix |
|---|---|---|
| Browser globals at top level | SSR crash or mismatch | `onMount` or `browser` guard |
| Sequential `await`s in `load` | Waterfall | `Promise.all` |
| `try/catch` around `redirect`/`error` | Swallows control flow | Rethrow (`isRedirect`, `isHttpError`) |

## Checks

- [ ] Svelte and Kit majors confirmed in the lockfile before choosing Kit 2 or 3 APIs.
- [ ] No state-syncing `$effect`s.
- [ ] Every action and endpoint authorizes on its own.
- [ ] `svelte-check` and a production build pass.
