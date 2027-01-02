# Stack: Rust (axum + tokio)

Async, state, error and shutdown traps (assumes Rust 1.101 / edition 2024, latest stable at writing, axum 0.8.x, tokio 1.x; `rust-toolchain.toml` and `Cargo.lock` win).
Context7 slugs: `/tokio-rs/axum`, `/tokio-rs/tokio`.

## Rules & Decisions

### Where work runs
| Work | Use |
|---|---|
| Async I/O | `.await` on the runtime |
| Blocking I/O, short CPU bursts | `tokio::task::spawn_blocking` |
| Sustained CPU | `rayon` or a dedicated pool, bounded by a semaphore |
| Never on a worker thread | `std::thread::sleep`, sync DB/HTTP clients, password hashing |

- `spawn_blocking` tasks cannot be aborted once running.
- `std::sync::Mutex` is fine for short critical sections; never hold its guard across `.await`. Use `tokio::sync::Mutex` only when you must.

### Cancellation
- Dropping a future cancels it at the last `.await`: a client disconnect or `tokio::time::timeout` can leave multi-step work half done. Use transactions, or move must-finish work to a tracked task.
- `select!` in a loop recreates futures: check each branch is cancel-safe.
- Dropping a `JoinHandle` detaches the task; its panic goes unnoticed. Use `JoinSet` or `TaskTracker`.

### axum
- 0.8 path syntax is `/{id}` and `/{*rest}` `(unverified)`.
- 0.9.0 is prepared but unreleased (at writing): `axum::serve` moves to a separate crate, `tower-log` leaves default features, and nested-router fallbacks merge — stay on 0.8.x unless the project opts in `(unverified)`.
- Body-consuming extractors (`Json`, `Bytes`) come **last**.
- Shared dependencies go in `State<AppState>` (cheap `Clone`); avoid `Extension` for required state, it fails at runtime.
- `Router::layer` wraps outside-in (last added runs first); `ServiceBuilder` runs top to bottom.
- Set explicit body limits, request timeouts and concurrency limits (`tower-http`, `tower`).

### Errors and types
| Layer | Use |
|---|---|
| Library/domain | `thiserror` enum |
| Binary/top level | `anyhow` with `.context()` |
| HTTP boundary | One error type implementing `IntoResponse`; log the cause, return a safe message |

- No `unwrap`/`expect` on request paths. Integer overflow wraps in release unless `overflow-checks` is set: use `checked_*` for money and sizes.
- Do not fight the borrow checker with blanket `clone()` of large data; use `Arc` or restructure.

### Failure modes (agent codegen)

- Reaches for `clone()` band-aids instead of restructuring when the borrow checker rejects — `Arc`, scoped borrows, or owned DTOs (see Errors and types).
- Uses `unwrap()`/`expect()` on `.get()`/parse/lock results in request paths — reserve them for startup infallibles.
- Spawns tasks without tracking (`JoinSet`/handles) — panics and client cancellations go unnoticed (see Cancellation).
- Trusts pre-0.8 axum examples (`/:id` paths, extractor-order mistakes) — verify against the locked minor; the 0.9 migration notes are above.

## Patterns & Pitfalls

```rust
// Bad: blocks a runtime worker
let ok = verify_password(&pw, &hash);
// Good
let ok = tokio::task::spawn_blocking(move || verify_password(&pw, &hash))
    .await
    .map_err(AppError::internal)?;
```

```rust
let listener = tokio::net::TcpListener::bind(addr).await?;
axum::serve(listener, app)
    .with_graceful_shutdown(shutdown_signal()) // handle SIGTERM, not only ctrl_c
    .await?;
```

| Pitfall | Effect | Fix |
|---|---|---|
| `std` lock guard across `.await` | Non-`Send` error or deadlock | Scope the guard |
| Unbounded channels | Memory grows under load | Bounded `mpsc` |
| `join_all` over user input | Unlimited concurrency | `buffer_unordered(n)` |
| `panic = "abort"` with a recovery layer | Recovery never runs | Keep unwinding |

## Checks

- [ ] Toolchain, edition and axum minor confirmed in the repo.
- [ ] No blocking calls in async paths.
- [ ] `cargo clippy --all-targets -- -D warnings`, `cargo test`, `cargo audit` pass.
- [ ] Shutdown drains requests and tracked tasks.
