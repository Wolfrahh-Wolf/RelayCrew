# Skill Audit: Core Pack — Model-Knowledge Overlap (70% Test)

Scope: all 13 `pack: core` skills (`SKILL.md` + 55 `references/*.md`, ~720 + ~4,240 lines).
The 13 Anthropic-derived `extras` skills are out of scope by instruction — do not touch.

Criteria (user, 2027-01-02): flag any skill/reference where the model already knows
~70% or more of the facts on its own. Content the model does not know (version-pinned
traps, recent editions, RelayCrew process) is the keep side. **All findings are
`[FLAGGED]` — nothing changed; deliberate and work later.**

Method: read all 13 core SKILL.md routers in full; read core references in depth
(architecture-planning ×4, code-review, debugging, git, project-ops, security ×5,
api ×4, testing ×4, tech-doc ×2, devops ×3, database ×7, backend core ×3, frontend
core ×2); sampled all 16 `stack-*` files by character and line count.

---

## 1. Per-skill verdict

| Skill | Ref lines | Model knowledge | Verdict |
|---|---|---|---|
| project-ops | 174 | ~15% — pure RelayCrew workflow | Keep fully; highest-value skill by the test |
| git-version-control | 45 | ~70% — but traps (`gh api -f` POST flip, `--dry-run` pushes, PS quoting) are the delta | Keep fully |
| debugging | 99 | ~75% craft; discipline caps + command set are the delta | Keep |
| code-review | 54 | ~70%; already delta-only, dense | Keep |
| backend-engineering | 659 | stacks <60% (Express 5 paths, Next 15 CVE-2025-29927, Spring 4, Django 6.1 `fetch_mode`, Rails 8.1, Laravel 13); core 3 refs dense defaults | Keep fully |
| frontend-engineering | 593 | stacks <65% (Angular 22 zoneless, Svelte 5 runes, Vue 3.5/3.6, Next 15/16); state/a11y ~75% but version-pinned | Keep fully |
| database-engineering | 569 | stacks <65% (PG18 `uuidv7()`, MySQL 26.x Innovation, SQLite 3.51.3 WAL bug, Redis 8 AGPL); engine-neutral refs ~80% known | Keep; Tier 2 trims possible |
| security-engineering | 445 | ~75% fundamentals, but editions pinned to Top 10:2025 / API Top 10:2023 / ASVS 5.0 (recent renumbering); audit matrices are working equipment | Keep fully |
| devops-deployment | 297 | ~70%; recent traps (tj-actions CVE-2025-30066, `GITHUB_TOKEN` tag-trigger gap, Postgres 18 image layout) | Keep |
| architecture-planning | 369 | **~80–85% known** | **Tier 1 flags ×3** |
| api-engineering | 345 | **~85% known** | **Tier 1 flags ×2** |
| testing-engineering | 397 | **~85–90% known** | **Tier 1 flags ×3** |
| technical-documentation | 194 | ~80% (Keep a Changelog, Diátaxis); ownership map is the delta | **Tier 1 flag ×1** |

Key insight: the overlap concentrates in decision-pinning tables, not knowledge
recaps. Deleting flagged content would not save model knowledge — it would make
defaults inconsistent between sessions. Trimming (not deleting) is the aligned
move per the repo's own delta-only rule (AGENTS.md tier 3: assume a senior engineer).

Note: stack files load only for the project's actual runtime, so unused stacks cost
zero at execution time. Trim value is per-load tokens and drift risk, not corpus size.

## 2. `[FLAGGED]` Tier 1 — nine files where the model already knows ≥~80%

Estimated combined trim savings: ~250–300 lines (~6–7% of core reference lines).
"Must stay" = RelayCrew process or decision-forcing defaults; deleting them changes behavior.

### 2.1 `[FLAGGED]` `testing-engineering/references/test-design-and-doubles.md` (102 lines)
- **Known:** equivalence classes, boundaries, decision tables, state testing, property-based shapes (round trip/invariant/idempotence/oracle/metamorphic), doubles taxonomy (dummy/stub/spy/mock/fake) — textbook material.
- **Must stay:** "criterion silent → mark open, never assert a guess"; honest-doubles rules (`create_autospec`, `spec_set`, typed doubles, contract test shared between fake and real); never-mock list.
- **Trim:** the case-derivation and property-shape tables compress to pointers.

### 2.2 `[FLAGGED]` `testing-engineering/references/unit-and-integration.md` (102 lines)
- **Known:** AAA structure, naming conventions, variance-control ideas, runner command tables (Vitest/Jest/pytest one-file/by-name/shuffle/durations).
- **Must stay:** dependency preference order (real engine → different engine → sandbox → stand-in); "mark `not tested` with reason; never fake silently and report `pass`"; async/float-money assertions discipline.
- **Trim:** the runner command table and AAA prose.

### 2.3 `[FLAGGED]` `testing-engineering/references/strategy-and-tdd.md` (94 lines)
- **Known:** level selection, red-green-refactor mechanics, risk allocation intuition.
- **Must stay:** **Mode A/B tester↔implementer handoff protocol** (high RelayCrew value); red-test handoff payload list; quarantine rules referenced from `e2e-and-playwright.md`.
- **Trim:** TDD cycle tutorial prose.

### 2.4 `[FLAGGED]` `api-engineering/references/rest-and-contracts.md` (86 lines)
- **Known:** resource design, status-code semantics, cursor vs offset pagination, RFC 9457 problem+json, boundary validation.
- **Must stay:** "pick `400` *or* `422` once, project-wide, and document it"; contract-first workflow ownership (API-CONTRACTS.md ↔ guides); `ETag`/`If-Match` concurrency rule; money-in-minor-units.
- **Trim:** resource/status recap tables.

### 2.5 `[FLAGGED]` `api-engineering/references/graphql.md` (86 lines)
- **Known:** schema design, DataLoader mechanics, Relay connections, nullability rules.
- **Must stay:** abuse-control defaults (depth 7–10, cost ~1000, persisted queries, introspection off); per-request loader creation (cross-user leak); `userErrors` vs top-level `errors` split.
- **Trim:** schema-design and naming recap.

### 2.6 `[FLAGGED]` `architecture-planning/references/requirements-and-acceptance.md` (97 lines)
- **Known:** EARS forms, requirement syntax, gap-elicitation techniques, ambiguity patterns.
- **Must stay:** assumption register (ID/statement/confirmation path/owner); "only the user sets `approved`"; conflicts quoted and escalated, never silently resolved; `docs/PRD.md` ownership.
- **Trim:** EARS/gap-table recap.

### 2.7 `[FLAGGED]` `architecture-planning/references/system-design-and-adrs.md` (93 lines)
- **Known:** architecture style selection, capacity math, simplicity pass.
- **Must stay:** failure-mode table format (one row per external dependency); `docs/ARCHITECTURE.md` + `docs/adr/` conventions; "distributed monolith → merge it" escalation.
- **Trim:** style-selection and capacity recap.

### 2.8 `[FLAGGED]` `architecture-planning/references/task-breakdown-and-estimation.md` (88 lines)
- **Known:** INVEST, vertical slicing, estimation methods (relative, three-point, spike-first).
- **Must stay:** task-plan row schema (Outcome/Needs/Verification/Files/Size/Approval); ">12 tasks or >50% scope drift → stop and re-scope"; acyclic-plan + disjoint-files rule.
- **Trim:** INVEST and slicing recap.

### 2.9 `[FLAGGED]` `technical-documentation/references/readme-changelog-sync.md` (99 lines)
- **Known:** README section order, Keep a Changelog format, entry style.
- **Must stay:** **proving-commands safety table** (safe-local / destructive / remote-writing / needs-secrets); `.env.example` + README table in the same change; manifest-wins-over-README rule.
- **Trim:** README/changelog format recap.

## 3. `[FLAGGED]` Tier 2 — borderline, observe only (no trim recommendation yet)

- `database-engineering/references/schema-and-migrations.md` (85) — expand/contract known (~80%); defaults table is decision-forcing.
- `database-engineering/references/queries-indexing-perf.md` (89) — ESR/EXPLAIN reading known (~80%); diagnose-first table is the delta.
- `api-engineering/references/rate-limiting.md` (81) — algorithms known (~80%); IETF RateLimit draft is recent (marked unverified in file).
- `api-engineering/references/openapi-and-versioning.md` (92) — 3.1 traps known; OpenAPI 3.2 (Sep 2025) recent; 3.0.3 legacy section trimmable.
- `frontend-engineering/references/accessibility-and-perf.md` (89) — WCAG 2.1 known; 2.2 SCs (2.4.11 focus-not-obscured etc.) partially recent.
- `frontend-engineering/references/state-and-ui-ux.md` (86) — state-category table known (~75%); Zustand 5 / TanStack Query 5 traps version-pinned.
- `architecture-planning/references/tech-evaluation-and-spikes.md` (91) — weighted matrices known (~75–80%); the specific weights (25/15/15/15/10/10/10) are RelayCrew defaults.

## 4. `[FLAGGED]` Structural — stack coverage breadth

16 `stack-*` files (~1,100 lines total): backend ×9 (node-express, python, django,
nextjs-backend, java, go, rust, dotnet, ruby-rails, php-laravel, cpp), frontend ×5
(react-nextjs, vue, svelte, angular, jinja-html), database ×5 (postgres, mongodb,
mysql, sqlite, redis). All fail the 70% test in the **keep** direction (version-pinned,
model knowledge stale or incomplete). Pruning unused stacks is only worth it if the
user's real projects never touch them; runtime cost of unused files is zero (lazy load).
User has not declared their stacks — decision deferred.

## 5. Related items (feed the same later discussion)

- `backend-engineering/references/stack-cpp.md` (19 lines) trips the validator's
  under-20-line warning. It is dense but thin — expand, or accept the warning.
- `docs/TODO.md` item 4.2: catalogue description trimming (~4,349 chars total) and the
  `backend-engineering` description missing the newer stack list. Same "discuss later" bucket.
- Group-4 audit item 1.1 (`specs-and-api-docs.md` overlap with api/database refs) was
  decided **no change**; do not relitigate without new evidence.

## 6. Decision options for the later discussion

- **A — Trim (recommended):** apply the Tier 1 trims above; keep all 13 skills and all
  "must stay" content. ~250–300 lines saved; behavior unchanged; gates re-run.
- **B — Delete:** remove the four most textbook-heavy files (`test-design-and-doubles`,
  `unit-and-integration`, `rest-and-contracts`, `graphql`) entirely. ~400 lines saved but
  loses pinned defaults; requires rewiring `catalogue.yaml`, SKILL.md routers,
  cross-references (`e2e-and-playwright.md` → `strategy-and-tdd.md`, etc.), and
  `tests/test_framework.py` pins.
- **C — Leave as-is:** the overlap is the cost of deterministic defaults.
- **D — Orthogonal:** prune `stack-*` coverage for stacks never used (needs the user's
  stack list; see section 4).

Status: **implemented**. The user approved option A with same-trigger merges: Batch 1 applied
the Tier-1 trims and merged `test-design-and-doubles` + `unit-and-integration` →
`test-authoring.md` and `rest-and-contracts` + `openapi-and-versioning` →
`contracts-and-versioning.md`; Batch 2 applied the Tier-2 trims; Batch 5 ran the light-touch
verification pass over the keep-fully skills (two defects fixed). Option D (stack pruning)
was not taken — stack coverage was kept and enhanced (Batches 3–4). Record: the CHANGELOG
"Audit Batches 1–5" entries. Section 5 leftovers: `stack-cpp.md` has since grown to 27 lines
(Batch 4), so its under-20-line note is moot; TODO 4.2 (description trimming + stack-list
gaps) shipped with the selectable skill groups in `2bbd93d`.