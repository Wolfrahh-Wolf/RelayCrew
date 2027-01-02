# Stack: Angular

Signals, zoneless change detection, standalone and SSR traps (assumes Angular 22.x, latest stable at writing; `package.json` wins).
Context7 slugs: `/angular/angular`.

## Rules & Decisions

### Changed defaults (post-cutoff)
| Version | Change |
|---|---|
| 19 | Components, directives and pipes are standalone by default |
| 21 | Zoneless by default |
| 22 | `OnPush` by default; old `Default` strategy renamed `Eager` |
| 22 | Signal Forms, `resource()`, `httpResource()` stable |
| 22 | `HttpClient` uses fetch by default; incremental hydration on by default |
| 22 | Router `paramsInheritanceStrategy` defaults to `'always'` |

- Angular 22 needs Node 22.22.3+, 24.15+ or 26+, and TypeScript 6.0.
- Run `ng update`; it pins `Eager` on existing components. Do not remove it without converting state to signals.
- Releases are now annual majors.

### Reactivity
| Need | Use | Avoid |
|---|---|---|
| State | `signal` | Plain fields mutated asynchronously |
| Derived | `computed`; `linkedSignal` for resettable local state | `effect` that sets signals |
| Async data from signals | `resource` / `httpResource` | Manual subscribe into fields |
| Streams and event composition | RxJS, bridged with `toSignal` | Nested `subscribe` |
| I/O | `input()`, `output()`, `model()` | Mutating input objects |

- Under zoneless + `OnPush`, assigning a plain field after `await`, `setTimeout` or `subscribe` does **not** render: write a signal or call `markForCheck()`.
- Signals compare by reference: mutate-in-place does not notify. Return a new array/object.
- `httpResource` is for reads; send mutations through `HttpClient`.
- `toSignal` needs an injection context and an `initialValue` or handles `undefined`.

### Templates and DI
- Use `@if`, `@for` (with a stable `track`), `@switch`, `@defer`.
- Unsubscribe with `takeUntilDestroyed` or `async` pipe.
- `providedIn: 'root'` services hold state for the whole app: provide at route or component level when state must reset.

### SSR
- No `window`/`document` in construction or initial render: use `afterNextRender`.
- Server and client must render the same DOM; direct DOM manipulation breaks hydration.

### Failure modes (agent codegen)

- Emits legacy syntax from older Angular: `*ngIf`/`*ngFor`, `@Input()`/`@Output()` decorators, NgModule structure — standalone is the default since 19 and `@if`/signals are the current contract; run `ng update` codemods on major upgrades.
- Keeps Zone.js habits: `fakeAsync`/`tick` tests and components assuming Zone patches `setTimeout`/promises — zoneless is the default since 21.
- Mixes signal `input()`/`model()` with decorator inputs in one component — pick one style per component (project convention).

### Upgrade traps (21 → 22)

| Change | Action |
|---|---|
| `data-*` attributes no longer bind inputs/outputs | Use `[attr.data-value]` for raw attributes; audit template bindings |
| Duplicate input/output/model bindings are compile errors | Fix same-name input+output collisions |
| Stricter not-null diagnostics (nullish coalescing / optional chains) | Existing projects may see new errors — fix the types, don't suppress |

## Patterns & Pitfalls

```ts
// Bad: never re-renders under OnPush/zoneless
items: Item[] = [];
load() { this.api.list().subscribe(r => (this.items = r)); }
// Good
readonly items = httpResource<Item[]>(() => '/api/items');
```

| Pitfall | Effect | Fix |
|---|---|---|
| `track $index` on a reordering list | State moves to wrong row | Track by ID |
| Function calls doing work in templates | Repeated cost | `computed` |
| Reading `resource.value()` in error state | Throws `(unverified)` | Check `hasValue()` / `error()` |
| Writing signals inside `computed` | Runtime error | Keep it pure |
| `effect` reading what it writes | Loops | `linkedSignal` / `computed`, or `untracked` |
| Signal not invoked in a template (`{{ count }}`) | Renders the function | `count()` |
| Tests relying on Zone helpers (`fakeAsync`) | Fail when zoneless | `await fixture.whenStable()` |
| Bypassing sanitizer with user data | XSS | Never `bypassSecurityTrust*` on input |

## Checks

- [ ] Angular major confirmed before relying on defaults.
- [ ] Changed views update after async work without Zone.
- [ ] No hydration errors in an SSR build.
- [ ] `ng build` and tests pass with strict templates.
