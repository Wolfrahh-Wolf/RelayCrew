# Stack: Vue

Composition API reactivity, SSR and Nuxt data-fetching traps (assumes Vue 3.5.x, latest stable at writing, and Nuxt 4.x; 3.6 is in RC, not yet stable; the project's locked version wins).
Context7 slugs: `/vuejs/docs`, `/nuxt/nuxt`.

## Rules & Decisions

### Reactivity
| Need | Use | Avoid |
|---|---|---|
| Default state | `ref` | `reactive` for values that get reassigned |
| Derived value | `computed` (pure) | `watch` that writes another ref |
| Side effect on known source | `watch` | `watchEffect` when deps sit after an `await` (not tracked) |
| Large immutable data | `shallowRef`, replace the value | Deep `ref` |
| Destructure a store or reactive object | `toRefs` / `storeToRefs` | Plain destructuring (loses reactivity) |

- Features marked 3.5+ below are `(unverified)` against release notes; confirm on the locked version.
- **3.5+:** destructured `defineProps` **is** reactive, but passing one to `watch` or a composable needs a getter: `watch(() => id, ...)`, `useX(() => id)`.
- Refs in arrays, `Map`s or `shallowRef` are not auto-unwrapped; in templates only top-level refs are.
- `watch(obj.x, ...)` passes a value: use `() => obj.x`. A deep watcher gets the same object as old and new.
- Stale async: abort in `onWatcherCleanup` (3.5+, call before the first `await`).
- Watchers created after an `await` or in callbacks are not auto-stopped.
- **3.5+:** prefer `useTemplateRef`, `useId`.
- **3.6 (RC):** Vapor Mode is pre-release; do not adopt or write rules on it without an explicit ask.

### SSR and hydration
- Module-level `ref`/store singletons leak state between requests: use per-app Pinia or Nuxt `useState`.
- `window`, `localStorage`, `Date.now()`, `Math.random()`, locale formatting in render cause mismatches: move to `onMounted` / `<ClientOnly>`, or pass server values in the payload.
- Invalid HTML nesting (`<div>` in `<p>`) also mismatches.
- Intentional differences: `data-allow-mismatch` (3.5+), as narrow as possible.

### Nuxt data fetching
| Need | Use |
|---|---|
| SSR data for render | `useFetch` / `useAsyncData` |
| User-triggered mutation | `$fetch` in the handler |
| SSR call needing the user's cookies | `useRequestFetch` |
| Shared configured client | `createUseFetch` (4.4+) |

- `$fetch` in `setup` fetches twice (server, then client).
- **Nuxt 4:** `data` is a `shallowRef` (nested mutation does not re-render), defaults are `undefined`, and calls sharing a key share refs and must use matching `handler`, `transform`, `pick`, `default`.
- Include every varying input in the key.
- Payload is visible to the client: `pick`/`transform` away private fields. 4.6+ offers `serialize: false`.
- `runtimeConfig.public` ships to the browser.
- Nuxt 3 reached end of life on 2026-07-31. Nuxt 4.6 needs Node `^22.22.3 || ^24.15.0 || >=26`.
- Nuxt 4.6 `nuxt/server` imports take a different event shape from the auto-imported h3 helpers: do not mix them.

### Failure modes (agent codegen)

- Emits Vue 2 / Options API patterns from older training data (`Vue.extend`, `filters`, `this.$set`, mixins for cross-cutting state) — Composition API + `<script setup>` is the contract.
- Writes `watchEffect`/`watch` whose dependencies sit after an `await`, or creates watchers inside callbacks — neither is tracked nor auto-stopped (Reactivity bullets above).
- Reassigns a `reactive()` object returned from an async loader and expects the template to update — replace with a new value or use `Object.assign` (Pitfalls table).
- Reaches for Vapor Mode (3.6 RC) or assumes 3.6 behavior on a 3.5 lockfile — 3.6 is pre-release; the locked version wins.

## Patterns & Pitfalls

```ts
// Bad: fetched twice, stale when route changes
const user = ref(await $fetch(`/api/users/${route.params.id}`))

// Good
const { data: user, error } = await useFetch(() => `/api/users/${route.params.id}`)
```

| Pitfall | Effect | Fix |
|---|---|---|
| `state = reactive(await load())` | Template keeps the old proxy | `ref`, or `Object.assign` |
| `v-for` keyed by index on a mutable list | State sticks to the wrong row | Stable ID |
| `useFetch` inside a click handler | Composable misuse, shared/stale state | `$fetch` |
| `computed` with side effects or mutation | Order-dependent bugs | Return a new value (`toSorted`, copy) |
| Mutating a prop object | Silent parent mutation | Emit, or `defineModel` |

## Checks

- [ ] Vue/Nuxt versions confirmed in the lockfile.
- [ ] No hydration warnings on a hard reload of changed pages.
- [ ] No request-specific state at module scope.
- [ ] Payload checked for secrets and oversized data.
