# Stack: .NET (ASP.NET Core + EF Core)

API style, EF Core, DI lifetime and upgrade traps (assumes .NET 10 LTS, latest LTS at writing; .NET 11 STS is current; `global.json` and package versions win).
Context7 slugs: `/dotnet/aspnetcore`, `/dotnet/entityframework.docs`.

## Rules & Decisions

### Release choice
| Need | Use |
|---|---|
| Production default | .NET 10 LTS (to November 2028) |
| Need C# 15 / EF Core 11, can upgrade within two years | .NET 11 STS |
| .NET 8 or 9 | Out of support since 2026-11-10: plan the upgrade |

- EF Core 11 requires .NET 11.

### API style
| Situation | Use |
|---|---|
| New HTTP API | Minimal APIs with route groups and `TypedResults` |
| Heavy MVC filters, views, existing controllers | Controllers |

- Do not mix styles for one resource. Validation is not automatic in minimal APIs unless configured: confirm it runs.

### DI lifetimes
| Lifetime | For | Trap |
|---|---|---|
| Singleton | Stateless, thread-safe | Capturing a scoped service (`DbContext`) |
| Scoped | `DbContext`, per-request | Resolving from root provider |
| Transient | Cheap, stateless | Disposables held until scope ends |

- In `BackgroundService`, create a scope per unit of work. Enable `ValidateScopes` and `ValidateOnBuild`.
- Use `IHttpClientFactory` or a long-lived `HttpClient`, not one per call.

### EF Core
- Read paths: project to DTOs or `AsNoTracking()`.
- Lazy loading hides N+1; use projection or `Include`. Several collection `Include`s: consider `AsSplitQuery` (not a single snapshot unless in a transaction).
- `ExecuteUpdate`/`ExecuteDelete` bypass the change tracker, interceptors on save and concurrency tokens you do not filter on.
- One `DbContext` is not thread-safe: no parallel queries on it.
- Apply migrations as a deploy step (script or bundle), not `Migrate()` at app startup on many instances.

### EF Core 11 / .NET 11 changes (post-cutoff)
- `Migrate()` throws when no migrations are found.
- Split queries throw on concurrent modification instead of returning empty collections.
- `Microsoft.Data.SqlClient` 7.0: Entra ID authentication is a separate package.
- ASP.NET Core: OpenAPI 3.2 by default; `ConcurrencyLimiter` removed.
- Hardware minimums rose: check deploy targets.

### Failure modes (agent codegen)

- Wraps async EF/HTTP calls in `.Result`/`.Wait()`/"sync wrappers" — thread-pool starvation (Pitfalls table).
- Interpolates user input into `FromSqlRaw`/`ExecuteSqlRaw` — SQL injection; use `FromSqlInterpolated` or parameters.
- Registers `DbContext`/scoped services as singletons, or resolves them from the root provider in `BackgroundService` without creating a scope (DI table).
- Uses `EnsureCreated()` instead of migrations — fine for a throwaway, wrong for anything that evolves; this project applies migrations as a deploy step.

## Patterns & Pitfalls

```csharp
// Bad: blocks a thread, ignores cancellation, tracks entities
var orders = db.Orders.Include(o => o.Lines).ToListAsync().Result;
// Good
var orders = await db.Orders
    .Where(o => o.UserId == userId)
    .Select(o => new OrderDto(o.Id, o.Lines.Count))
    .ToListAsync(ct);
```

| Pitfall | Effect | Fix |
|---|---|---|
| `.Result` / `.Wait()` | Thread-pool starvation | `await` all the way |
| `async void` | Unobserved crash | Return `Task` |
| Client-side evaluation before filtering (`AsEnumerable`) | Loads the table | Filter in the query |
| No concurrency token | Lost updates | Row version, handle `DbUpdateConcurrencyException` |

## Checks

- [ ] Target framework and EF Core versions confirmed.
- [ ] `CancellationToken` flows from endpoint to database.
- [ ] Generated SQL reviewed for changed queries; migration script reviewed.
- [ ] Nullable warnings and analyzers clean.
