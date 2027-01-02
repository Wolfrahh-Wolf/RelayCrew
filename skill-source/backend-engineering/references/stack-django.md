# Stack: Django

ORM, migration, middleware, settings and DRF traps (assumes Django 6.1.x, latest stable at writing, or 5.2 LTS; the project's locked version wins).
Context7 slugs: `/django/django`, `/encode/django-rest-framework`.

## Rules & Decisions

### Query loading
| Situation | Use |
|---|---|
| Forward FK / one-to-one | `select_related("author")` |
| Reverse FK / many-to-many | `prefetch_related(...)`, `Prefetch(queryset=...)` to filter |
| 6.1+: fields accessed unpredictably | `.fetch_mode(models.FETCH_PEERS)` |
| 6.1+: hot path that must not lazy-load | `.fetch_mode(models.FETCH_RAISE)` |

- `.filter()`/`.order_by()` on a prefetched relation issues a new query; filter inside `Prefetch`.
- Guard query counts with `assertNumQueries`.

### Version-gated (post-cutoff for many models)
- **6.0:** Python 3.12+; `DEFAULT_AUTO_FIELD` defaults to `BigAutoField`; built-in CSP; `django.tasks` defines and enqueues tasks but ships **no production worker**.
- **6.1:** drops PostgreSQL 14 and MySQL < 8.4.
- **6.1:** `EMAIL_*` settings, `get_connection()` and `fail_silently` are deprecated; use `MAILERS` and `using=`.
- **6.1:** `select_related()` with no arguments and `values_list(flat=True)` with no field are deprecated.
- **6.1:** `DB_CASCADE`/`DB_SET_NULL`/`DB_SET_DEFAULT` delete in the database; `DB_CASCADE` fires **no** delete signals.
- **6.1:** signed-cookie salt changed; `SIGNED_COOKIE_LEGACY_SALT_FALLBACK=True` only for transition.
- Versions after 6.x are calendar-named: the next is **Django 2028**, not 7.0.

### Migration safety (rolling deploys)
| Change | Safe form |
|---|---|
| Add required column | `db_default=` (5.0+ `(unverified)`) or nullable → backfill → constrain. Plain `default=` is not a DB default, so old code's inserts fail |
| Remove/rename column | Remove from model state first (`SeparateDatabaseAndState`), drop in a later deploy |
| Index on a large Postgres table | `AddIndexConcurrently` with `atomic = False` |
| Data migration | `RunPython` with `apps.get_model`, batched, reverse function, separate from schema |

- Review `sqlmigrate` output. Run `makemigrations --check` in CI.

### Middleware and settings
- Order: `SecurityMiddleware` → static (WhiteNoise) → `Session` → `Common` → `Csrf` → `Authentication` → `Messages`. Anything reading `request.user` goes after authentication.
- Fail startup on a missing `SECRET_KEY`; parse booleans explicitly (`"False"` is truthy); `DEBUG=False` by default. Set `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` (with scheme).
- `SECURE_PROXY_SSL_HEADER` only behind a proxy that strips the client's header.
- Run `check --deploy`.

### DRF pairing
- `DEFAULT_PERMISSION_CLASSES` defaults to `AllowAny`: set a deny-by-default.
- `has_object_permission` is **not** run for list or create: scope `get_queryset()` and validate related IDs in the serializer.
- No `fields = "__all__"` on writable serializers. Nested serializers and `SerializerMethodField` are the usual N+1.
- Set default pagination and throttling. Confirm the DRF release supports the Django version.

### Failure modes (agent codegen)

- Writes `ForeignKey`/`OneToOneField` without `on_delete`, or defaults to `CASCADE` where the domain wants `PROTECT`/`SET_NULL` — ask, don't guess.
- Hand-writes migration files or edits already-applied migrations instead of `makemigrations`.
- Uses `select_related` on m2m/reverse FKs (forward FK and one-to-one only — the loading table above is the contract).
- Accesses related objects inside loops or templates without prefetching — the classic Django N+1.

## Patterns & Pitfalls

```python
# Bad: lost update, and the task can run before the row is committed
item.stock -= 1
item.save()
send_receipt.delay(order.id)

# Good
with transaction.atomic():
    n = Item.objects.filter(pk=item.pk, stock__gt=0).update(stock=F("stock") - 1)
    if not n:
        raise OutOfStock
    transaction.on_commit(lambda: send_receipt.delay(order.id))
```

| Pitfall | Effect | Fix |
|---|---|---|
| `update()`/`bulk_create()` | Skip `save()` and save signals | Do side effects explicitly |
| Catching `IntegrityError` inside `atomic` | Transaction unusable | Put the `try` around a nested `atomic` |
| `get_or_create` without unique constraint | Duplicates under concurrency | Add `UniqueConstraint` |
| Sync ORM in `async def` | `SynchronousOnlyOperation` | `a`-prefixed methods or `sync_to_async` |

## Checks

- [ ] Django, Python, DB and DRF versions confirmed in the lockfile.
- [ ] List endpoints have a query-count test.
- [ ] Migrations work with the previous release still running.
- [ ] `check --deploy` clean; DRF denies by default.
