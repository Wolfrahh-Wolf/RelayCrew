# Stack: Ruby on Rails

ActiveRecord, migration, Puma/Sidekiq and callback traps (assumes Rails 8.1.x, latest stable at writing, Ruby 3.2+; 7.2 is EOL; `Gemfile.lock` wins).
Context7 slugs: `/rails/rails`, `/sidekiq/sidekiq`.

## Rules & Decisions

### Loading
| Need | Use |
|---|---|
| Show associated records | `preload` (separate queries) |
| Filter/sort on the association | `eager_load`, or `joins` when records are not read |
| Let Rails choose | `includes` (+ `references` for string conditions) |
| Fail on lazy loads | `strict_loading` |
| Count already loaded / not loaded | `size`; `count` always queries |

- `where`/`order`/`find_by` on a preloaded association queries again: define a scoped association.
- Large sets: `find_each`/`in_batches` (ignores arbitrary ordering).

### Migration safety (PostgreSQL)
| Change | Safe form |
|---|---|
| Index | `disable_ddl_transaction!` + `algorithm: :concurrently` |
| Foreign key | `add_foreign_key ..., validate: false`, then `validate_foreign_key` separately |
| `NOT NULL` | `add_check_constraint ..., validate: false` → validate → `change_column_null` |
| Remove column | Ship `self.ignored_columns += ["x"]` first, drop next deploy |
| Rename/type change | Add, dual-write, backfill, switch, drop |

Set `lock_timeout` for DDL. Keep backfills out of schema migrations. MySQL: see `database-engineering`/stack-mysql.md.

### Puma, jobs, Sidekiq
- DB `pool` ≥ threads per process (Puma `RAILS_MAX_THREADS`, or Sidekiq concurrency). Total connections = pool demand × processes × hosts.
- More Puma threads help I/O-bound work only; scale CPU with workers.
- Jobs run at least once: make them idempotent. Pass IDs and JSON primitives, not objects or symbol keys.
- Enqueue after commit (`after_commit`, or per-job `enqueue_after_transaction_commit`).

### Rails 8.x (post-cutoff for many models)
- **8.0+** `(unverified)`**:** `params.expect(user: [:name, :email])` returns 400 on malformed input; prefer it to `require.permit`. Never `permit!`.
- **8.1:** `ActiveJob::Continuable` splits long jobs into resumable `step`s with cursors.
- **8.1:** built-in Sidekiq Active Job adapter is deprecated; use the `sidekiq` gem's adapter (7.3.3+).
- **8.1:** global `active_job.enqueue_after_transaction_commit` config is removed.
- **8.1:** associations can be marked deprecated; structured events via `Rails.event.notify`.
- Solid Queue is the new-app default; check which backend the project actually runs.

### Callbacks
- `update_all`, `delete_all`, `insert_all`, `upsert_all`, `update_column` skip callbacks; validations are skipped too.
- External side effects belong in `after_commit` or an explicit service, not `after_save`.
- A `before_*` callback halts only with `throw :abort`.

### Failure modes (agent codegen)

- Calls association methods (`record.comments.count`, `record.author.name`) inside view/serializer loops — N+1; preload per the Loading table.
- Writes irreversible `change` migrations (`remove_column` without a block, destructive `change_column`) — the migration table covers safe forms; reversibility is the gap.
- Uses `redirect_to` with user-supplied paths — open redirect; allow-list or use named routes.
- Reaches for `permit!`, `default_scope`, or unscoped `Record.find(params[:id])` to move fast — all three are standing traps above.

## Patterns & Pitfalls

```ruby
# Bad: worker may run before commit; uniqueness races
after_save { WelcomeJob.perform_later(self) }
validates :email, uniqueness: true

# Good: plus a unique index, and rescue ActiveRecord::RecordNotUnique
after_create_commit { WelcomeJob.perform_later(id) }
```

| Pitfall | Effect | Fix |
|---|---|---|
| `default_scope` | Leaks into joins and `new` | Named scopes |
| `Record.find(params[:id])` | IDOR across tenants | `current_user.records.find` |
| String interpolation in `where`/`order` | SQL injection | Placeholders, allowlist sort keys |
| `return` out of a `transaction` block | Behavior differs by version | Exit normally or raise |
| `ActiveRecord::Rollback` in a nested transaction | Swallowed, outer commits | `requires_new: true` |

## Checks

- [ ] Rails, Ruby and job backend versions confirmed in `Gemfile.lock`.
- [ ] Changed list endpoints show no N+1 (`strict_loading` or query assertions).
- [ ] Migrations are safe with old code running and set `lock_timeout`.
- [ ] Jobs are idempotent and enqueued after commit.
