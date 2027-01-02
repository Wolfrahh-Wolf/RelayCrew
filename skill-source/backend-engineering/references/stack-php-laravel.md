# Stack: PHP + Laravel

Eloquent, queue, config and upgrade traps (assumes Laravel 13.x, latest stable at writing, PHP 8.3+; `composer.lock` wins).
Context7 slugs: `/laravel/docs`.

## Rules & Decisions

### Support
| Version | Status |
|---|---|
| 13 | Current; bug fixes to Q3 2027, security to 2028-03-17 |
| 12 | Security only; ends 2027-02-24 |
| 11 and older | End of life |

### Laravel 13 upgrade traps (post-cutoff)
| Change | Action |
|---|---|
| `cache.serializable_classes` defaults to `false` in the new config | Allow-list cached classes, or cache arrays |
| Default cache/Redis prefixes and session cookie name are hyphenated | Set `CACHE_PREFIX`, `REDIS_PREFIX`, `SESSION_COOKIE` or users are logged out and caches miss |
| CSRF middleware is now `PreventRequestForgery` with origin checks | Update exclusions and tests |
| `upsert` with empty `uniqueBy` throws | Pass the unique columns |
| MySQL `DELETE ... JOIN` now keeps `ORDER BY`/`LIMIT` | May throw `QueryException`; rewrite |

### Eloquent
| Need | Use |
|---|---|
| Stop N+1 | `with` / `loadMissing`; `Model::preventLazyLoading()` outside production |
| Counts | `withCount`, not `->relation->count()` |
| Large sets | `chunkById` / `lazyById`; `chunk` skips rows while updating the filter column |

- `$request->all()` into `create` with `$guarded = []` is mass assignment: use `validated()`.
- MySQL `upsert` conflicts on any unique index, not only `uniqueBy` `(unverified)`.
- Builder `update`/`delete` do not fire model events.

### Config, queues, long-running workers
- `env()` returns `null` outside config files once `config:cache` runs: read through `config()`.
- Dispatch with `->afterCommit()` (or set it on the connection) inside transactions.
- Jobs run at least once: idempotent, `$tries`/`backoff`, `failed()`. `retry_after` must exceed the job `timeout`.
- Restart workers on deploy (`queue:restart`). Under Octane, singletons and statics leak across requests.

### Migrations
- Back up, review `migrate --pretend`, use `--force` only in the deploy pipeline. Expand → backfill → contract; for MySQL see `database-engineering`/stack-mysql.md.

### Failure modes (agent codegen)

- Reads raw `$request->input()`/`$request->all()` for fields not covered by validation rules — only `validated()` output crosses the boundary.
- Wires route-model binding or `findOrFail` without a policy or tenant scope — IDOR (Pitfalls table).
- Writes destructive `Schema::` migrations (drop/rename) without expand-backfill-contract and `--pretend` review.
- Caches serialized objects/relations assuming the default allow-list — Laravel 13 defaults `cache.serializable_classes` to `false` (upgrade table).

## Patterns & Pitfalls

```php
// Bad: check-then-write race, mass assignment
if ($item->stock > 0) { $item->decrement('stock'); }
Order::create($request->all());
// Good
$ok = Item::whereKey($id)->where('stock', '>', 0)->decrement('stock');
abort_unless($ok, 409);
Order::create($request->validated());
```

| Pitfall | Effect | Fix |
|---|---|---|
| Route model binding without a policy | IDOR | `authorize` / scoped bindings |
| `whereRaw` with interpolation | SQL injection | Bindings |
| `APP_DEBUG=true` in production | Leaks secrets | `false`; test it |
| `firstOrCreate` without a unique index | Duplicate rows under load | Add the index; use `createOrFirst` |
| Passing loaded models with many relations to jobs | Bloated payload, stale data | `#[WithoutRelations]` or pass IDs |
| `sync` queue in tests only | Serialization bugs ship | Cover one real queue round trip |
| Catching inside `DB::transaction` and continuing | Partial commit | Let it throw |

## Checks

- [ ] Laravel and PHP versions confirmed in `composer.lock` and runtime.
- [ ] No lazy loading in changed endpoints.
- [ ] `config:cache` and `route:cache` succeed.
- [ ] Queued jobs are idempotent and dispatched after commit.
