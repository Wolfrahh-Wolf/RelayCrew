# Contracts and Versioning

Delta rules for REST contracts, error semantics, the contract-first workflow, OpenAPI authoring, breaking-change triage, and deprecation signalling (RFC 9110, RFC 9457, RFC 8594, RFC 9745; Zod 4 / Pydantic 2 examples, `package.json` wins).

## Rules & Decisions

### Status code pins
| Situation | Code | Trap |
|---|---|---|
| Parsed but fails schema or business validation | `422` | Pick `400` *or* `422` for validation once, project-wide, and document it; syntax errors are `400`/`415`, never `422` |
| Optimistic-lock or duplicate-key conflict | `409` (`412` with `If-Match`) | Prefer `ETag` + `If-Match` for concurrent updates |
| Same `Idempotency-Key`, different payload | `422` (or `409`; be consistent) | Compare a payload hash, not just the key |
| Throttled / overloaded | `429` / `503` + `Retry-After` | Retry only these two classes automatically |

- `PUT` replaces the whole resource; `PATCH` is idempotent only as field-replace (RFC 7396; arrays replace wholesale). Async work: `202` + `Location` to a status resource, never a held-open request.
- Timestamps are RFC 3339 UTC strings; money is integer minor units plus a currency code, never a float. IDs are opaque strings even when the DB uses integers, so storage can change without a version bump.

### Pagination and idempotency defaults
- Cursor pagination (opaque cursor over a unique indexed sort key such as `(created_at, id)`) by default; server default 20, max 100, enforced; no `total` on large tables unless explicitly requested; unknown query parameters rejected with `400`; sort always ends with a unique tiebreaker.
- Filter parameters: allow-list field names and operators; never accept raw SQL/regex/JS expressions.
- Idempotency: store `(key, requestHash, response)` with a unique insert *before* the side effect; a crash between reserve and effect must not double-charge.

### Errors and boundary validation (RFC 9457)
- `application/problem+json`; `type` is a stable URI (use `about:blank` only if none exists), `title` does not vary per occurrence, `detail` does. One shared `ProblemDetails` schema backs all error responses.
- Report **all** field errors in one response; map library errors (`ZodError`, Pydantic `ValidationError`) at the route boundary so raw internals never reach the global handler.
- Allow-list strict schemas (`.strict()` / `extra="forbid"`); reject unknown fields, do not silently strip them. Coerce only at the boundary and explicitly; never coerce `""` to `null`/`0`, truncate over-length strings, or accept `NaN`/`Infinity`.
- Do not validate responses at runtime; enforce response shape through contract tests.

### Concurrency and caching
- Return a strong `ETag` on mutable resources; require `If-Match` on `PUT`/`PATCH`/`DELETE` and answer `412` on mismatch (`428` if the header is required but absent). This replaces ad hoc `version` fields in request bodies.
- Authenticated or user-scoped `GET` responses: HTTP cache headers (`Cache-Control`, `Vary`) per `backend-engineering/references/caching-and-performance.md`.

### Contract-first workflow
1. Architect drafts resources, schemas, error codes in `docs/API-CONTRACTS.md` and the matching OpenAPI document; consumers review before implementation merges.
2. Consumers write Pact tests asserting **types and structure**, never literal values; consumers must ignore unknown response fields (tolerant reader).
3. Provider CI runs Pact verification on every PR and gates merge (`can-i-deploy` if a broker exists).
4. A flaw found during implementation goes back to the architect; breaking fixes need user awareness.

### OpenAPI version and traps
| Situation | Declare | Why |
|---|---|---|
| Default, tooling unknown | `3.1.1` (or patch `3.1.2`) | Widest linter/generator support; full JSON Schema 2020-12 |
| `QUERY` method, streaming media types, hierarchical tags needed | `3.2.0` (released Sep 2025) | First-class in 3.2; check every tool in the chain first |

- Never declare a version older than the features used; never bump the minor without confirming Spectral, the codegen tool, and the docs renderer all accept it (verify via `context7`). Generators stuck on 3.0.3: `nullable: true` and boolean `exclusiveMinimum` apply there.
- 3.1 composition traps: nullable is `type: [string, "null"]` (never `nullable: true`); close composed objects with `unevaluatedProperties: false`, not `additionalProperties: false`; `discriminator.propertyName` must be `required` in every `oneOf` branch.
- Unique, stable `operationId` per operation — renaming it is breaking for generated clients; treat it as public API. Declare `security` globally, override per operation; public endpoints get `security: []` explicitly.
- Lint with `spectral lint` + `spectral:oas` (promote warnings to errors gradually); TS types via `openapi-typescript` regenerated in CI, never hand-edited; `openapi-generator` v7+ for multi-language SDKs (older versions mis-handle 3.1 `type` arrays); TypeSpec-emitted specs are committed and diffed in review.

### Breaking-change triage
| Change | Class |
|---|---|
| Add optional response field, optional query param, new endpoint, enum value on a *request* | Non-breaking |
| Relax a request constraint (optional field, larger max) | Non-breaking |
| Remove/rename field, path, param, `operationId`-bound behavior; change type; optional→required (request) | Breaking |
| Remove or add an enum value on a **response** field clients switch on | Breaking unless the contract says clients must tolerate unknown values |
| Change pagination shape, auth scheme, success status code | Breaking |

- Run an automated spec diff (`oasdiff` or equivalent) in CI against the last released document; a failing diff needs an explicit version bump or approved migration. Adding a required response field "because additive" breaks strict generated clients — add optional/nullable first.

### Versioning and deprecation
- One strategy per API, recorded in `docs/API-CONTRACTS.md`: URL (`/v1`) for public/partner APIs; date or integer header for internal/platform APIs; media-type versioning only with a stated reason. Version at the API surface, not per endpoint; bump major only for breaking change.
- `Deprecation` is a Structured Field **Date**, not an HTTP-date: `Deprecation: @1767225600` (epoch seconds, RFC 9745). `Deprecation: true` and HTTP-date forms are pre-RFC drafts; do not emit them.
- `Sunset` still uses an HTTP-date (RFC 8594) and must not be earlier than the `Deprecation` instant. Send `Link: <docs-url>; rel="deprecation"` and `Link: <new-url>; rel="successor-version"` on every response from the deprecated resource; mark the operation `deprecated: true` and the schema property too.
- Minimum runway (record in the contract): public 12 months, partner 6 months, internal 4 weeks. After sunset return `410` with a problem+json pointing to the replacement. Ship at least one release carrying the headers before removal; track every item in the contract's deprecation log.

## Patterns & Pitfalls

```ts
// Bad: silently strips unknown keys, 200 on error, leaks internals
const body = Schema.parse(req.body);            // throws ZodError -> global handler -> stack trace
res.status(200).json({ error: err.message });

// Good: strict schema, all issues mapped to problem+json at the boundary
const r = CreateOrder.strict().safeParse(req.body);
if (!r.success) {
  return res.status(422).type('application/problem+json').json({
    type: 'https://api.example.com/problems/validation-error',
    title: 'Validation failed', status: 422,
    errors: r.error.issues.map(i => ({ path: '/' + i.path.join('/'), message: i.message })),
  });
}
```

| Pitfall | Effect | Fix |
|---|---|---|
| Idempotency key stored without payload hash | Different request replayed as the first | Store `(key, requestHash, response)`; mismatch → `422`/`409` |
| Idempotency record written after side effect | Crash between = duplicate charge | Reserve the key atomically (unique insert) *before* the side effect |
| `OFFSET` pagination on large or live tables | Slow deep pages; duplicates/skips under inserts | Keyset cursor on `(sort_col, id)` |
| Pact asserting exact strings | Brittle tests on copy changes | Use `like()`/`eachLike()` matchers |
| Missing `operationId` or renamed casually | Generated SDK method names change | Set once; treat as public API |
| Hand-edited generated client | Overwritten on next regeneration | Fix the spec or a template |
| Same-day `Deprecation` and `Sunset` | No migration window | Compute `Sunset` from the runway table |
| Deprecating a field but not marking the schema `deprecated: true` | Docs and SDKs give no warning | Set it on the property and on the operation |

## Checks

- [ ] Each endpoint has a documented status-code table and a problem+json example in `docs/API-CONTRACTS.md`; the validation error class (`400` vs `422`) is the project-wide documented choice.
- [ ] Idempotent `POST` paths are tested with replay, concurrent replay, and payload-mismatch cases; pagination tests cover last page, empty page, over-max `limit`, and inserts between pages.
- [ ] Pact consumer tests exist per consumer and provider verification blocks merge.
- [ ] Declared `openapi` version is supported by the lint, codegen, and docs tools in the repo; `spectral lint` and the spec-diff job pass in CI.
- [ ] Deprecated surfaces emit `Deprecation` (Date), `Sunset`, and both `Link` relations, and appear in the contract log.
- [ ] Verify Spectral/openapi-typescript/generator and Zod/Pydantic behavior against locked versions via `context7`.