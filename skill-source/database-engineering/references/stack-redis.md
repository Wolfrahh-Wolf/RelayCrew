# Stack: Redis

Eviction, persistence, atomicity, stampede and messaging traps (assumes Redis Open Source 8.12, latest stable at writing; managed services and forks differ; the deployed version wins).
Context7 slugs: `/redis/docs`.

## Rules & Decisions

### License and edition
| Version | License |
|---|---|
| 7.2 and earlier | BSD-3 |
| 7.4–7.8 | RSALv2 or SSPLv1 (not open source) |
| 8.0+ | RSALv2, SSPLv1 or AGPLv3 (your choice) |

- AGPL or source-available terms may be disallowed by policy: check before upgrading. Valkey is the BSD fork; do not assume newer commands match.

### Eviction and memory
| Use | `maxmemory-policy` |
|---|---|
| Pure cache | `allkeys-lfu` or `allkeys-lru`; `allkeys-lrm` (8.6+) evicts least recently modified |
| Mixed cache + durable keys | `volatile-*`, or better: separate instances |
| Queues, sessions that must not vanish, locks | `noeviction` |

- Set `maxmemory` with headroom for fork copy-on-write. Give cache keys a TTL; a plain `SET` removes an existing TTL (use `KEEPTTL`).

### Persistence
| Need | Setting | Loss window |
|---|---|---|
| Disposable cache | None or RDB | Since last snapshot |
| Sessions, queues | AOF `appendfsync everysec` | About 1 s |
| Source of truth | Use a database | — |

- Replication is asynchronous: failover can lose acknowledged writes.

### Atomicity
| Need | Use |
|---|---|
| Set if absent with expiry | `SET k v NX PX ms` |
| Compare-and-set / delete | `SET ... IFEQ`, `DELEX` (8.4+), else Lua |
| Multi-key logic | Lua/Functions, or `WATCH` + `MULTI` |

- `MULTI` does not roll back on a command error.
- Cluster: multi-key commands need one hash slot (`{tag}`).
- A lock needs a unique value, TTL and compare-on-release; for correctness use a fencing token in the protected store.

### Messaging
| Need | Use |
|---|---|
| Fire-and-forget fan-out | Pub/Sub (offline subscribers lose messages) |
| Delivery, replay, consumer groups | Streams: `XACK`, reclaim pending, trim |
| Retry-safe publish | `XADD` with `IDMP`/`IDMPAUTO` (8.6+) |

### Failure modes (agent codegen)

- Builds queues with lists (`LPUSH`/`BLPOP`) where delivery matters — no ack/reclaim; a crashed worker loses the job. Streams consumer groups (`XACK`, reclaim) are the delivery contract (Messaging table).
- Builds locks with `SETNX` + a separate `EXPIRE` — a crash between the two leaves a lock that never expires; `SET k v NX PX ms` is atomic (Atomicity table).
- Runs `MONITOR` on a busy production instance — streams every command with real overhead; diagnose with `slowlog`, `INFO`, `CLIENT LIST`.
- Treats `SCAN` as an exact snapshot — under concurrent writes keys can be missed or returned twice; make consumers idempotent.

## Patterns & Pitfalls

- **Stampede:** add TTL jitter, let one caller rebuild (`SET NX` lock), serve stale meanwhile.

```text
Bad:  INCR rl:u1            then EXPIRE rl:u1 60   (crash between = key never expires)
Good: MULTI; SET rl:u1 0 EX 60 NX; INCR rl:u1; EXEC
```

| Pitfall | Effect | Fix |
|---|---|---|
| `KEYS`, big `SMEMBERS`/`HGETALL` | Blocks the server | `SCAN` family, paginate |
| `DEL` of a huge key | Latency spike | `UNLINK` |
| Hot or oversized keys | One shard saturates | Split; detect with `HOTKEYS` (8.6+) |
| No client timeouts | Requests hang | Connect/command timeouts, backoff |
| Exposed instance | Takeover | ACLs, TLS, private network |

## Checks

- [ ] Server version and license confirmed (`INFO server`).
- [ ] `maxmemory` and policy match the data's loss tolerance.
- [ ] Cache miss, restart and failover paths tested.
- [ ] Alerts on evictions, memory, `slowlog` and pending stream entries.
