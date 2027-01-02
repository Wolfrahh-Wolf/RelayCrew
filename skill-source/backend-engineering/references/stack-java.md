# Stack: Java (Spring Boot)

Non-obvious traps and defaults for Java 21/25 LTS + Spring Boot 3.x/4.x (project toolchain and Boot version win).
Context7 slugs: `/spring-projects/spring-boot`.

## Rules & Traps

- **Build/version:** read `maven.compiler.release` / Gradle `java.toolchain.languageVersion` (use `release`, not `source`+`target`). Commit and run `mvnw`/`gradlew`. Avoid `--enable-preview` in prod without approval (structured concurrency is preview through Java 25; scoped values are final). Manage versions via Boot BOM — no ranges or `LATEST`.
- **Spring wiring:** constructor injection (`final` fields, no field `@Autowired`); thin controllers returning DTO `record`s (never JPA entities); `@ConfigurationProperties` records + `@Validated`; `RestClient`/`WebClient` with explicit connect + read timeouts; single `@RestControllerAdvice` mapping to `ProblemDetail` (no 5xx message leaks).
- **Critical Spring traps:**
  - `@Transactional` is proxy-based: **self-invocation** (`this.save()`), `private`/package-private methods, and `@PostConstruct` bypass it. Checked exceptions do **not** roll back by default — set `rollbackFor` or throw unchecked.
  - `spring.jpa.open-in-view` defaults to `true` (holds DB connection through rendering) — set `false` and use fetch joins/`@EntityGraph`. Never use `FetchType.EAGER` on collections.
  - `@Scheduled` is single-threaded by default; define bounded `TaskExecutor`s for `@Async`/`@Scheduled` + `AsyncUncaughtExceptionHandler` + ShedLock/DB lock for multi-instance idempotency.
  - Expose only `health`, `info`, metrics via Actuator (separate management port or auth). Enable `server.shutdown=graceful` + `spring.lifecycle.timeout-per-shutdown-phase=30s` (< container orchestrator termination grace).
  - HikariCP default max pool = **10**; size per `caching-and-performance.md` with `connectionTimeout` < request timeout.
  - Never use `spring.jpa.hibernate.ddl-auto=update` outside local dev (`validate` + Flyway/Liquibase).
- **Concurrency:** `spring.threads.virtual.enabled=true` (Java 21+, Boot 3.2+) for blocking I/O only — never pool virtual threads or run CPU work on them; bound downstream load with a `Semaphore`/pool. JDK 21–23 pins carrier threads on `synchronized` around blocking calls (JEP 491 fixed most in JDK 24+). Never swallow `InterruptedException` (`Thread.currentThread().interrupt()`). Give `CompletableFuture` an explicit executor (not common pool).
- **API safety:** `List.copyOf` (not `Collections.unmodifiableList` view); `Collectors.toMap` requires merge function; `@Cacheable` needs Caffeine `maximumSize` + `expireAfterWrite`; exclude sensitive fields from `@ToString`.

## Failure Modes (Agent Codegen)

- Puts Lombok `@Data`/`@EqualsAndHashCode` on JPA entities — lazy-collection hazards and JSON cycles; keep entities out of APIs and use DTO `record`s.
- Assumes `@Transactional`'s proxy rules stop at transactions — `@Cacheable`, `@Async`, and `@Retry` have the same self-invocation/visibility bypass.
- Spawns raw `Thread`s or `Executors.newFixedThreadPool` for async work instead of Spring-managed bounded executors.
- Returns entities or `Map<String, Object>` from controllers instead of typed DTO records.

## Upgrade Traps (Boot 3.x → 4.0)

| Change | Action |
|---|---|
| Java 17+ baseline; Spring Framework 7.x required | Set the toolchain; let the Boot BOM pick the Framework version |
| Boot 3.x deprecations removed | Migrate off deprecated properties/APIs before upgrading; check the 4.0 release notes |
| Jakarta EE 11 / Servlet 6.1 baseline | Verify servlet-API dependencies and starters align |
| Kotlin 2.2+, GraalVM native-image v25+ | Bump only if the project uses them |

## Checks

- [ ] Build uses `release`/toolchain, BOM-managed exact versions, and wrapper; `./mvnw -B verify` or `./gradlew check` passes.
- [ ] No entity returned from controllers; `open-in-view=false`; `@Transactional` rollback covered by integration test.
- [ ] Timeouts/bounds set on HTTP clients, executors, and locks; graceful shutdown + probes configured.
- [ ] Boot/JDK-specific properties verified against locked version (`context7` or official docs).
