# Stack: React & Next.js (Client & Rendering)

Delta rules for React 19 and Next.js 15+ App Router UI: Server vs. Client Components, `'use client'` boundaries, hooks/effects, hydration, and Next.js client primitives (`package.json` wins; server handlers/actions belong to `backend-engineering`).

## Rules & Decisions

### Server vs. Client Components
- Default to **Server Components**; add `'use client'` only at the lowest leaf that needs state, event handlers, browser APIs (`window`, `localStorage`), or React hooks.
- Never mark a layout or page `'use client'` just to wrap interactive children—pass Server Components as `children` or props into a small Client wrapper.
- Props passed across the Server → Client boundary must be serializable (no functions, class instances, Dates without ISO conversion, or raw ORM rows).

### React 19 hooks & effects
- **Derive during render, not in `useEffect`:** computing `filteredItems` or `fullName` in `useEffect` + `useState` causes an extra render pass and stale frames.
- **Effects are for external synchronization only** (DOM measurements, subscriptions, third-party widgets); always return a cleanup function and guard against stale async responses (`ignore` flag or `AbortController`).
- Prefer `useActionState` + `useFormStatus` for form pending/error state, and `useOptimistic` only for low-risk reversible toggles.
- Never suppress `exhaustive-deps` lint warnings; fix unstable object/function deps by moving them inside the effect, hoisting constants, or using `useEffectEvent` (verify React 19.x support via `context7`).

### Hydration & rendering traps
- Server and first client render must produce identical markup: never branch on `typeof window !== 'undefined'`, `Date.now()`, `Math.random()`, or `localStorage` during initial render. Read browser-only state inside `useEffect` or `useSyncExternalStore` (with a server snapshot).
- Keys in lists must be stable, unique IDs—never array indexes on lists that reorder, filter, or insert.
- Wrap lazy-loaded or async subtrees in `<Suspense fallback={...}>` and route segments in `error.tsx` / `loading.tsx` so one slow widget does not block the shell.

### Next.js UI primitives
| Need | Use | Trap |
|---|---|---|
| Images | `next/image` (`width`/`height` or `fill` in sized parent) | Missing `sizes` on `fill` loads full-res; `priority` only on LCP image |
| Navigation | `next/link` (`<Link href>`) | `<a href>` on internal routes forces full reload and drops client state |
| Fonts | `next/font` (`display: 'swap'` / `'optional'`) | External `<link>` font sheets block render and cause CLS |
| Third-party scripts | `next/script` (`afterInteractive` / `lazyOnload`) | Blocking `<script>` in `<head>` degrades INP/LCP |

## Patterns & Pitfalls

```tsx
// Bad: whole page made client just for a search input; derived state in useEffect
'use client';
export default function ProductsPage({ items }: { items: Product[] }) {
  const [q, setQ] = useState('');
  const [filtered, setFiltered] = useState(items);
  useEffect(() => { setFiltered(items.filter(i => i.name.includes(q))); }, [items, q]);
  return <><SearchBox value={q} onChange={setQ} /><ProductGrid items={filtered} /></>;
}

// Good: Server Component shell, tiny Client leaf, derived value computed during render
// ProductFilter.tsx ('use client')
export function ProductFilter({ items }: { items: Product[] }) {
  const [q, setQ] = useState('');
  const filtered = items.filter(i => i.name.includes(q));
  return <><input value={q} onChange={e => setQ(e.target.value)} /><ProductGrid items={filtered} /></>;
}
```

| Pitfall | Effect | Fix |
|---|---|---|
| `'use client'` at layout/page root | Ships entire tree + deps to client bundle | Push `'use client'` down to interactive leaves |
| `useEffect` fetching data that a Server Component could load | Waterfall requests, loading flash | Fetch in Server Component and pass props |
| `Date.now()` / `localStorage` in initial render | React hydration mismatch error | Defer to `useEffect` or `useSyncExternalStore` |
| Missing `AbortController` in `useEffect` fetch | Race condition overwrites newer state | Abort previous request in effect cleanup |

## Checks

- [ ] `'use client'` sits only on interactive leaf components; no non-serializable props cross the RSC boundary.
- [ ] No derived state or avoidable data-fetching in `useEffect`; effects clean up listeners/requests.
- [ ] Zero hydration warnings; list keys are stable IDs; `next/image`, `next/link`, and `next/font` used properly.
