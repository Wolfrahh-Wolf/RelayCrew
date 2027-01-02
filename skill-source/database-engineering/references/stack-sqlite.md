# Stack: SQLite

Concurrency, durability, backup and migration traps (assumes SQLite 3.55.x, latest stable at writing; the version actually loaded at runtime wins).
Context7 slugs: `/sqlite/sqlite`.

## Rules & Decisions

### Version floor
- **WAL corruption bug:** 3.7.0–3.51.2 can corrupt data when two connections write or checkpoint at once. Require 3.51.3+, or the backports 3.50.7 / 3.44.6.
- Bindings often bundle or dynamically link their own library: check `SELECT sqlite_version();` from the app.

### Fit
| Workload | Choice |
|---|---|
| One host, read-heavy, short writes | SQLite |
| Several app hosts writing, or network filesystem | Client/server database (WAL does not work over NFS/SMB) |

### Connection pragmas (set on **every** connection, except WAL which persists)
| Pragma | Value | Why |
|---|---|---|
| `journal_mode` | `WAL` | Readers do not block the writer |
| `busy_timeout` | 5000 ms | Default is 0: immediate `SQLITE_BUSY` |
| `foreign_keys` | `ON` | Off by default |
| `synchronous` | `NORMAL` (WAL) or `FULL` | `NORMAL` can lose last commits on power loss, without corruption |

### Single writer
- Use `BEGIN IMMEDIATE` for any transaction that writes. A deferred read-to-write upgrade can return `SQLITE_BUSY` without honoring `busy_timeout`.
- One write connection (or a queue) plus a read pool. Never hold a transaction across network I/O.
- Long readers block checkpoints and the `-wal` file grows: monitor it.

### Schema
- Types are affinities: use `STRICT` tables (3.37+ `(unverified)`).
- `INTEGER PRIMARY KEY` is the rowid; add `AUTOINCREMENT` only if IDs must never be reused.
- No native date or boolean type: pick one encoding (UTC ISO-8601 or epoch) and keep it.
- `ALTER TABLE` is limited. Rebuild: `foreign_keys=OFF` outside the transaction → create new → copy → drop → rename → `foreign_key_check` → commit → re-enable.

### Backup
| Need | Use |
|---|---|
| Point-in-time copy | Online backup API or `VACUUM INTO` |
| Continuous off-host replication | Litestream (verify config against the installed version) |
| Never | `cp` of a live database file |

### Failure modes (agent codegen)

- Sets `PRAGMA foreign_keys=ON` inside an open transaction — silently ignored; set it per connection before any transaction starts.
- Uses deferred (`BEGIN`) transactions for writes — the read→write upgrade can fail with `SQLITE_BUSY` despite `busy_timeout`; use `BEGIN IMMEDIATE` (Single writer section).
- Runs `VACUUM` without checking free disk — it needs roughly 2× the database size transiently; check headroom first, or use `VACUUM INTO` for a copy-style compaction.
- Builds `ATTACH DATABASE` paths from input — writes a database file anywhere the process can write; never let user data reach ATTACH.

## Patterns & Pitfalls

```sql
-- Bad: upgrade from read to write can fail with SQLITE_BUSY
BEGIN;
SELECT stock FROM item WHERE id = ?;
UPDATE item SET stock = stock - 1 WHERE id = ?;
COMMIT;
-- Good: one atomic statement, or BEGIN IMMEDIATE when logic is needed
UPDATE item SET stock = stock - 1 WHERE id = ? AND stock > 0 RETURNING stock;
```

| Pitfall | Effect | Fix |
|---|---|---|
| Deleting `-wal`/`-shm` files | Lost commits or corruption | Leave them; close cleanly |
| Insert loop in autocommit | One sync per row | Batch in one transaction |
| `INSERT OR REPLACE` as upsert | Deletes the row, cascades | `ON CONFLICT ... DO UPDATE` |
| `LIKE` expecting Unicode case folding | Only ASCII folds by default | ICU or a normalized column |
| `:memory:` per pooled connection | Each sees a different database | One connection, or a shared-cache URI |
| No index on child foreign keys | Parent deletes scan the child | Index them; check `EXPLAIN QUERY PLAN` |
| Forking with an open connection | Corruption risk | Open after fork |

## Checks

- [ ] Runtime SQLite version confirmed to include the WAL fix.
- [ ] Pragmas applied per connection and asserted in a test.
- [ ] Concurrent-write test shows no unhandled `SQLITE_BUSY`.
- [ ] A restore from backup has been rehearsed; `PRAGMA integrity_check` passes.
