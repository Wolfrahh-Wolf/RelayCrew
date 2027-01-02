# Stack: Go

HTTP service traps for net/http, chi and Gin (assumes Go 1.26–1.27, latest stable at writing; `go.mod` and the project's locked version win).
Context7 slugs: `/golang/go`.

## Rules & Decisions

### Router
| Need | Use | Watch |
|---|---|---|
| Method + path params only | `http.ServeMux` (1.22+ `(unverified)`: `"GET /items/{id}"`, `r.PathValue`) | Behavior follows the `go` directive in `go.mod` |
| Route groups, stdlib-shaped middleware | chi | IP-rewriting middleware trusts client headers; enable only behind a proxy that overwrites them |
| Binding/validation framework already in use | Gin | Trusts all proxies by default: call `SetTrustedProxies`; `c.Abort*` does not `return` |

### Server and client limits
- `http.ListenAndServe` and a zero `http.Server` have **no timeouts**. Set `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout` (above the LB idle timeout).
- `WriteTimeout` kills SSE/long downloads: override per request with `http.NewResponseController(w).SetWriteDeadline`.
- Cap bodies with `http.MaxBytesReader`. 1.27 adds `Server.MaxHeaderValueCount`.
- `http.DefaultClient` has no timeout: set `Client.Timeout` or a context deadline, and reuse one `Transport` (`MaxIdleConnsPerHost` defaults to 2).
- `database/sql` defaults to unlimited open and 2 idle connections: set `SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`.

### Context lifecycle
- `r.Context()` is canceled when the client disconnects **or the handler returns**. Work that outlives the request needs `context.WithoutCancel(ctx)` plus its own timeout, tracked for shutdown.
- Gin: pass `c.Copy()` to goroutines, never `c`; pass `c.Request.Context()` to I/O.
- Always `defer cancel()`. Fan-out: `errgroup.WithContext` + `SetLimit`; `sync.WaitGroup.Go` (1.25+ `(unverified)`) when there are no errors to collect.

### Runtime and post-cutoff changes
- 1.25+ `(unverified)`: `GOMAXPROCS` follows cgroup CPU limits; drop `automaxprocs` unless pinned older.
- 1.26+: Green Tea GC is the default; re-baseline GC tuning. Set `GOMEMLIMIT` below the container limit (leave ~10%).
- 1.27: `goroutineleak` profile is GA (`/debug/pprof/goroutineleak`). Serve pprof on an internal listener only.
- 1.27: `encoding/json` is backed by the v2 implementation; v1 behavior is kept but **error text changes** (never match on it). `encoding/json/v2` rejects duplicate names and invalid UTF-8.
- 1.27: stdlib `uuid` package; generic methods (not on interfaces).

### Failure modes (agent codegen)

- Registers handlers on `http.DefaultServeMux` or other global state — build an explicit `ServeMux` per server; the default mux leaks across tests.
- Uses `time.After` inside a loop's `select` — each call allocates a timer that lives until it fires; use `time.NewTimer` + `Stop` or a per-iteration context.
- Copies `sync.Mutex`/`sync.WaitGroup` by value (structs with locks passed around) — `go vet` copylocks catches it; hold by pointer.
- Forgets `defer rows.Close()` on `database/sql` queries — connections never return to the pool.

## Patterns & Pitfalls

```go
// Bad: main exits as soon as Shutdown closes the listener; in-flight requests die
go func() { <-ctx.Done(); srv.Shutdown(context.Background()) }()
log.Fatal(srv.ListenAndServe())

// Good
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()
errc := make(chan error, 1)
go func() { errc <- srv.ListenAndServe() }()
select {
case err := <-errc:
    return err
case <-ctx.Done():
}
sctx, cancel := context.WithTimeout(context.Background(), 25*time.Second)
defer cancel()
return srv.Shutdown(sctx)
```

| Pitfall | Effect | Fix |
|---|---|---|
| Unbuffered result channel, caller times out | Sender goroutine leaks | Buffer 1, or `select` on `ctx.Done()` |
| Returning a nil `*MyErr` as `error` | `err != nil` is true | Return literal `nil` |
| `%w` on a driver/vendor error at a public boundary | Internal type becomes API contract | `%v`, or map to a domain sentinel |
| Panic in a spawned goroutine | Whole process crashes; HTTP recovery does not cover it | `recover` inside the goroutine |
| `log.Fatal`/`os.Exit` after startup | Deferred cleanup never runs | Return the error to `main`, exit once |
| Logging and returning the same error | Duplicate noise | Log once, at the boundary |
| `Shutdown` with WebSocket/hijacked connections | They are not closed or awaited | `RegisterOnShutdown` + own tracking |

## Checks

- [ ] Go version confirmed in `go.mod`/CI image before using 1.27 APIs.
- [ ] Server, client and DB pool all have explicit limits.
- [ ] Every goroutine has an owner, an exit path and a shutdown wait.
- [ ] `go test -race ./...` passes; shutdown drains within the container orchestrator's grace period.
