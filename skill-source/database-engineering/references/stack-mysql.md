# Stack: MySQL

InnoDB types, online DDL, locking, replication and plan traps (assumes MySQL 8.4 LTS or 9.7 LTS, current LTS at writing; 26.x is Innovation; the project's locked version wins).
Context7 slugs: `/websites/dev_mysql_doc`.

## Rules & Decisions

### Release track
| Need | Use | Why |
|---|---|---|
| Production default | 9.7 LTS (8.4 LTS if already there) | Stable behavior, fixes only |
| Newest features, can upgrade every quarter | 26.x Innovation | Calendar `YY.M.P.U` versioning; support ends at the next Innovation release; behavior changes and removals land here |

- The version number does **not** reveal the track: `26.7`, `26.10` are Innovation.
- Upgrades into the 26.x lineage start only from 9.7.x LTS.
- 9.0+ removed `mysql_native_password`: verify driver auth support before upgrading.

### Types and charset
| Need | Use | Avoid | Why |
|---|---|---|---|
| Text | `utf8mb4` + `utf8mb4_0900_ai_ci` | `utf8`/`utf8mb3` | No 4-byte characters |
| Instants | `DATETIME(6)` in UTC | `TIMESTAMP` for far dates | `TIMESTAMP` ends in 2038 and converts by session time zone |
| Money | `DECIMAL(p,s)` | `FLOAT`/`DOUBLE` | Rounding |
| PK | `BIGINT` auto-increment, or `BINARY(16)` UUIDv7 | `CHAR(36)`/UUIDv4 | Clustered PK is copied into every secondary index |

- Mismatched charset/collation or type across join columns disables index use.

### Online DDL
| Change | Request | Note |
|---|---|---|
| Add/drop column | `ALGORITHM=INSTANT` | Do not add `LOCK=NONE`. 9.7 caps row versions at 255 (older 8.x: 64 `(unverified)`); not for `ROW_FORMAT=COMPRESSED` |
| Add secondary index | `ALGORITHM=INPLACE, LOCK=NONE` | Replica applies it after the source, causing lag |
| Change column type | COPY (blocks writes) | Use expand/backfill/contract or `gh-ost`/`pt-online-schema-change` |
| Grow `VARCHAR` | `INPLACE` only within the same length-prefix size | Crossing 255 bytes forces COPY (utf8mb4: 63 → 64 chars) |

- Always state `ALGORITHM` so an unsupported change **fails** instead of silently copying.
- Online DDL still needs a metadata lock at start and end. `lock_wait_timeout` defaults to 1 year: set it to a few seconds and retry.
- DDL commits implicitly; a failed multi-statement migration is **not** rolled back. One change per file.

### Transactions and replication
- Default isolation is `REPEATABLE READ`: locking reads take gap/next-key locks. Unindexed `UPDATE`/`DELETE` locks far more rows than it changes.
- Retry deadlock (`1213`) as a whole transaction. Lock wait timeout (`1205`) rolls back only the statement by default: roll back explicitly.
- `Seconds_Behind_Source` can read 0 while stale; use heartbeat rows or `performance_schema` replication tables.
- Read-your-writes: read from source, or `WAIT_FOR_EXECUTED_GTID_SET(gtid, timeout)` on the replica.
- Chunk backfills (≈1–5k rows per transaction) and throttle on lag.

### EXPLAIN and pooling
- `EXPLAIN ANALYZE` **executes** the query. Compare estimated vs actual rows.
- Investigate `type: ALL`/`index` on large tables, `Using temporary`, `Using filesort`, and a `key_len` shorter than the composite index.
- `max_connections` defaults to 151: budget across all app instances. Keep pool max lifetime below `wait_timeout` and any proxy idle timeout.

### Failure modes (agent codegen)

- Claims jobs with `SELECT ... FOR UPDATE` without `SKIP LOCKED` — workers serialize on the same row; add `SKIP LOCKED` (8.0+).
- Relaxes `sql_mode` (e.g., drops `STRICT_TRANS_TABLES`) to make bad inserts "work" — silent truncation/conversion corrupts data; fix types and data instead.
- Filters hot paths on `JSON` columns without generated columns + indexes — extraction in `WHERE` is a scan; materialize the hot path.
- Picks `TIMESTAMP` for `created_at`/`updated_at` by habit — 2038 limit and session-time-zone conversion; prefer `DATETIME(6)` UTC per the types table.

## Patterns & Pitfalls

```sql
-- Bad: algorithm chosen silently; may wait on a metadata lock and queue all traffic
ALTER TABLE orders ADD INDEX idx_user (user_id);
-- Good
SET SESSION lock_wait_timeout = 3;
ALTER TABLE orders ADD INDEX idx_user (user_id), ALGORITHM=INPLACE, LOCK=NONE;
```

| Pitfall | Effect | Fix |
|---|---|---|
| `INSERT IGNORE` for idempotency | Also hides truncation and constraint errors | `INSERT ... AS new ON DUPLICATE KEY UPDATE` |
| `VALUES()` in upsert | Deprecated | Row alias (`new.col`) |
| `OFFSET` pagination on large tables | Scans skipped rows | Keyset on indexed columns |
| Relying on triggers during FK cascades | Cascades do not fire them | Delete children explicitly |

## Checks

- [ ] `SELECT VERSION();` and release track confirmed before using version-gated behavior.
- [ ] DDL declares `ALGORITHM`, sets `lock_wait_timeout`, and was timed on production-sized data.
- [ ] Transactions retry on `1213`; replica reads tolerate lag.
- [ ] All tables and connections use `utf8mb4` with consistent collation.
