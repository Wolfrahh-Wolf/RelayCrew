# Test Authoring

Case design, doubles, and unit/integration structure for Jest 30, Vitest 5, pytest 9, `unittest.mock`, Hypothesis 6, fast-check, and Testcontainers for Node. Mock reset/restore semantics changed across majors — confirm runner APIs with context7; the project's runner and layout win.

## Rules & Decisions

### Deriving cases
- Every case traces to a criterion or a named risk; if the criterion is silent (what happens at 35.5, at exactly 10 MB), mark it open and ask — never assert a guess.
- One representative per equivalence class, plus on, just-inside, and just-outside each ordered boundary (two-sided range: up to six cases; one-sided: three). Inclusive versus exclusive is a requirement question.
- Always probe: sizes (0, 1, limit, limit+1), empty/single/many collections, expiry instant ±1 unit, month ends, leap day, DST, money in integer minor units, Unicode, whitespace-only, double submit, stale data, wrong role, other tenant's data, pre-change records.
- Decision tables for combined conditions (one case per row; an unfillable row is an open question); state models for history-dependent behavior (every valid transition, plus invalid events in risky states like cancel-after-ship or pay-twice).
- Property tests for whole-domain rules (parsing, encoding, normalizing, money arithmetic) where the rule can be stated without re-implementing the function; skip for business examples and slow tests. Record the seed or shrunk counterexample and pin it as a plain example; constrain generators to the domain instead of filtering most inputs away; keep `numRuns` modest in routine suites. fast-check integer ranges take a constraints object (`fc.integer({ min: 0, max: 100 })`) — confirm for the installed major.

### Real or double
Default real. Replace only when the collaborator is slow, non-deterministic, side-effecting (email, charge, writes outside temp), unavailable, or its failure is hard to trigger. Order: real, then fake (working in-memory), then stub (canned input), then spy/mock only when the outgoing call is the specified behavior.
- Never mock: the unit under test, pure functions, value objects, private helpers, or a large third-party client at full surface (wrap it in an adapter you own, double the adapter, test the adapter once against the real library at a higher level).
- Prefer outcome assertions over calls; assert only the arguments that matter; no "called N times" or call order unless the spec says so. Stub data must look real: correct types, edge values, the real error types.
- Keep doubles honest: Python `create_autospec`, `patch(..., autospec=True)`, `spec_set`; TypeScript doubles typed against the real interface; `spyOn` on a real object over a free-standing `fn()`; share a contract test between the fake and the real implementation. A fake needing its own tests means use the real dependency one level up.

### Runner mechanics and traps
| Runner | Trap | Rule |
|---|---|---|
| Jest | `jest.mock` is hoisted; factory may only use out-of-scope variables named `mock*` | Use `jest.requireActual` for partial mocks |
| Jest | `restoreAllMocks` restores only `spyOn` mocks; assigned `jest.fn()` leaks | `spyOn`, or config `restoreMocks`/`resetMocks`/`clearMocks` |
| Vitest | `vi.mock` hoisted; factory runs before top-level code | `vi.hoisted(() => ({ fn: vi.fn() }))`; partial: `importOriginal` |
| Vitest | `vi.setSystemTime` and `vi.stubGlobal` persist across tests | Reset in `afterEach`, or `unstubGlobals`/`vi.unstubAllGlobals()` |
| Vitest | `spyOn` on a module export does not redirect calls inside that module | Inject the dependency or mock the module |
| pytest | Patched where defined, not where looked up | `monkeypatch.setattr(notify, "send_email", fake)` in the importing module |
| pytest | `monkeypatch.setattr("pkg.mod.name", v)` raises if missing | `raising=False` only when intended |
| `unittest.mock` | Wrong-signature calls pass on bare `Mock` | `create_autospec`; `AsyncMock` for coroutines |

Everything a test changes (patches, spies, fake timers, env, globals, temp files, handlers) must be undone by the framework mechanism (config option, fixture teardown, `monkeypatch`, `afterEach`), not a reset at the end of the body, which a failure skips.

### Fixtures, clocks, randomness
- Inline the values that explain the expectation; builders/factories with overrides for the rest (`makeOrder({ isMember: true })`); minimal data (one user, one order); no shared mutable fixtures at module or session scope; fake values (`sam@example.test`), never real data or secrets. Setup longer than the test means too many collaborators.
- Time: inject a clock (`now()` or clock object) first; fake runtime timers only when code reads `Date.now()` or `setTimeout` directly. Pin the zone; test expiry one unit before, at, and after; use async advance variants for promise-based code; never compute `now` in the test with the same call the code makes.
- Randomness and ids: inject the generator; assert length, range, uniqueness; normalize generated ids and timestamps before whole-object comparison.
- Network safety net: a pytest autouse fixture or a Jest/Vitest setup file that fails any real outbound request in unit tests.

### Unit structure and variance
- Keep real collaborators when pure and cheap; replace only I/O, slow, or non-deterministic ones (see Real or double).

| Variance source | Control |
|---|---|
| Time, time zone, DST | Inject a clock or pass the instant; pin the zone |
| Random values, generated ids | Inject or seed; assert properties, not exact output |
| Locale, currency formatting | Set explicitly in the test |
| Filesystem | Runner temp dir (pytest `tmp_path`) |
| Env vars and globals | Set and restore inside the test |
| Float money | Integer minor units, or a tolerance matcher for true floats |
| Map/set iteration order | Sort or compare as sets |
| Network | Not allowed in a unit test |

- Error paths: assert the specific type, code, or user-visible message (not the stack); assert no partial state (nothing written or sent); test permission-denied wherever the spec restricts actors.
- Async: always `await` or return the promise; a missing `await` passes without checking (enable `@typescript-eslint/no-floating-promises` and run `tsc --noEmit`). Assert rejections explicitly: `await expect(fn()).rejects.toThrow(...)`; pytest `with pytest.raises(...)` (async tests need the project's async plugin; confirm with context7).
- Parametrize one behavior over many inputs (`it.each`/`test.each`, `@pytest.mark.parametrize` with `pytest.param(..., id=...)`); no branching logic inside a table test.

### Integration tests
Use one when the risk is in the interaction (a wrong query, missing constraint, transaction not rolling back) or a unit test would need a fake that re-implements the dependency.

| Preference order for a dependency | Note |
|---|---|
| 1. Real engine in a disposable instance (container or embedded) | Same dialect, constraints, transaction behavior |
| 2. Different engine (in-memory SQLite for Postgres) | Only for dialect-neutral logic; state the substitution in the report |
| 3. Provider sandbox with env-supplied test credentials | Only when the criterion needs the real provider |
| 4. Local stand-in server you control | For third parties without a sandbox; never call a live third party |

If the dependency is unavailable, mark the criterion `not tested` with the reason; never fake silently and report `pass`.

### Containers and databases
- Pin the image to the production major (`postgres:16-alpine`), never `latest`; wait through the library's wait strategy, not a sleep; take the random host port from the library, never hard-code `5432`.
- Start once per file or run (global setup), isolate inside; stop in teardown. No container runtime available: escalate, do not fall back to a shared database. New container libraries or images are dependency changes needing approval.
- Build the schema by running the project's real migrations; a hand-written test schema drifts.

| DB isolation | Strength | Weakness |
|---|---|---|
| Transaction rollback per test | Fastest, no cleanup code | Cannot test code that commits or uses its own connection; hides commit-time constraint failures |
| Truncate/delete in teardown | Works with committing code | Slower; must know every touched table and FK order |
| Database or schema per worker/file | Parallel-safe | Slower start |
| Fresh container per file | Strongest | Slowest |

Pick the cheapest correct strategy; parallel workers never share mutable tables. Test what only a real DB shows: unique/check constraints, FK integrity, full rollback on a failed step.

### Contracts and safety
- Take status codes, shape, error codes, and auth behavior from `docs/API-CONTRACTS.md` or the OpenAPI file, not from current output; assert only what consumers depend on; cover invalid body, missing credentials, insufficient scope, not found, upstream failure mapping.
- Go through the real HTTP layer (random-port app or the framework's in-process helper) so routing, middleware, and serialization count. Code and contract disagree: report and ask; change neither silently.
- Guard against destruction: read connection settings from env names in `.env.example`; refuse to run unless the host is local or the DB name carries a test marker; fail loudly naming the guard. Never run migrations, truncation, or drops against shared, staging, or production databases.
- Separate integration tests by directory, suffix (`*.integration.test.ts`), or marker (`@pytest.mark.integration`; register it and use `--strict-markers`).

## Patterns & Pitfalls

```ts
// Bad: asserts internals; passes when the hash call happens even if the result is wrong
const repo = { save: jest.fn(), findByEmail: jest.fn().mockResolvedValue(null) };
await new UserService(repo as any, hasher as any).register('sam@example.test', 'pw');
expect(repo.save).toHaveBeenCalledWith({ email: 'sam@example.test', password: 'h' });

// Good: in-memory fake, outcome assertion
const users = new InMemoryUsers();
await new UserService(users, new FakeHasher()).register('sam@example.test', 'correct horse');
expect((await users.findByEmail('sam@example.test'))!.passwordHash).not.toBe('correct horse');
```

```python
# Bad: hand-rolled fake dict "database" - passes while the real constraint is missing
repo = {}; repo["A-1"] = 2; repo["A-1"] = 1   # no UNIQUE violation ever raised

# Good: real engine, fresh per test, asserts the constraint (pytest 9.2)
@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, sku TEXT NOT NULL UNIQUE, qty INTEGER NOT NULL CHECK (qty > 0))")
    yield c
    c.close()

@pytest.mark.integration
def test_duplicate_sku_is_rejected(conn):
    conn.execute("INSERT INTO orders (sku, qty) VALUES ('A-1', 2)")
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        conn.execute("INSERT INTO orders (sku, qty) VALUES ('A-1', 1)")
```

| Pitfall | Effect | Fix |
|---|---|---|
| Expected value computed with the production formula | Passes while behavior is wrong | Hand-computed literal from the requirement |
| Parametrizing unrelated behaviors into one table | One failure hides the rest | One behavior per test or table |
| Property that copies the implementation | Tests the code, not the rule | State an oracle or invariant the code does not define |
| Unrecorded property seed | Shrunk counterexample lost | Pin it as an example test |
| Rollback isolation for code that commits | Test never sees commit behavior | Truncate or per-worker DB |
| `TRUNCATE` helper against a non-disposable DB | Data loss | Environment guard; only on a DB the test file created |
| Cleanup only on success | State leaks into later tests | `afterEach`, fixture `yield`, or `finally` |
| `--forceExit` for a hanging Jest run | Hides leaked handles | `--detectOpenHandles`, close the handle |
| Asserting call counts and private state in a unit | Refactors break it | Assert returned value or visible effect |
| Missing `await` | Passes without checking | Lint rule plus `tsc --noEmit` |

## Checks

- [ ] Every class has a case, every ordered boundary has on/inside/outside cases, open questions are listed.
- [ ] Each double has a stated reason, is bound to the real signature, and restores automatically.
- [ ] Time and randomness come from an injected source or a restored fake; no live network.
- [ ] Each unit test has one act, a literal expectation, and a behavior name.
- [ ] Integration tests use the real engine (or state the substitution), pinned images, random ports, real migrations.
- [ ] Cleanup runs on failure; the guard refuses non-local targets; contract expectations trace to the documented contract.
- [ ] Mocking APIs were confirmed against the installed major version.