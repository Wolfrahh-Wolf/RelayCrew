# Skill Audit: Group 3 — Architecture & Delivery

Scope: `architecture-planning`, `git-version-control`, `devops-deployment` (`SKILL.md` + `references/*.md`).

---

## 1. `architecture-planning`

### 1.1 `[ADDRESSED]` `SKILL.md` duplicates ADR, estimation, and spike rules from its references
- **Affected:** `architecture-planning/SKILL.md` (lines 45–49), `system-design-and-adrs.md` (lines 56–57), `task-breakdown-and-estimation.md` (line 50), `tech-evaluation-and-spikes.md` (lines 12–20, 51)
- **Issue:** `SKILL.md` repeats ADR status/supersession mechanics, `low/likely/high` estimate format, hard-gate-before-scoring, and spike-discard rules already in the references.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave procedural mechanics in the references.
- **Fix:** Updated 3 lines in `SKILL.md` with cross-links: ADR status → `system-design-and-adrs.md`, estimates/spikes → `task-breakdown-and-estimation.md`, technology hard gates → `tech-evaluation-and-spikes.md`. Kept the high-level principles intact.

### 1.2 `[ADDRESSED]` `system-design-and-adrs.md` duplicates retry and health-check rules from `backend-engineering`
- **Affected:** `architecture-planning/references/system-design-and-adrs.md` (lines 38–40), `backend-engineering/references/error-handling-and-resilience.md` (lines 36–39, 48)
- **Issue:** Both files state one-layer bounded jittered retries for idempotent ops and separate liveness vs. readiness probes.
- **Hint:** Keep architectural failure-mode table guidance in `system-design-and-adrs.md` and link to `backend-engineering` for retry/probe implementation rules.
- **Fix:** Added `backend-engineering`/`error-handling-and-resilience.md` cross-links to retry and health-check lines. Kept architectural failure-mode table guidance intact.

## 2. `git-version-control`

### 2.1 `[ADDRESSED]` Default commit-casing rule conflicts with `templates/project/AGENTS.md`
- **Affected:** `git-version-control/references/git-and-gh-workflow.md` (line 52), `templates/project/AGENTS.md` (line 127)
- **Issue:** `git-and-gh-workflow.md` defaults to `lowercase` description (`fix(billing): cost is $5`), whereas `templates/project/AGENTS.md` mandates capitalized type and capitalized description (`Feat(scope): Capitalized Description`).
- **Hint:** Note in `git-and-gh-workflow.md` that `AGENTS.md` overrides the lowercase default, or align the default casing.
- **Fix:** Updated description casing note to clarify that `AGENTS.md` (Title Case) overrides the lowercase default used in examples only. No other files in the repo conflict with `AGENTS.md` casing.

### 2.2 `[IGNORED]` `SKILL.md` duplicates exact flags and syntax from `git-and-gh-workflow.md`
- **Affected:** `git-version-control/SKILL.md` (lines 34–42), `git-version-control/references/git-and-gh-workflow.md`
- **Issue:** `SKILL.md` repeats specific flags (`--force-with-lease=<ref>:<expected-sha>`, `--match-head-commit`, `--method GET`, `--body-file`) and branch/commit templates already in `git-and-gh-workflow.md`.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave exact CLI flags in `git-and-gh-workflow.md`.
- **Decision:** **No change.** Exact flags in `SKILL.md` serve as practical guardrails for engineers. The cross-reference table in the same file points to `git-and-gh-workflow.md` for full details. Acceptable overlap.

## 3. `devops-deployment` & Cross-Skill

### 3.1 `[ADDRESSED]` `SKILL.md` duplicates detailed rules from all three references
- **Affected:** `devops-deployment/SKILL.md` (lines 37–48), `containers-and-envs.md`, `cicd-pipelines.md`, `release-rollback-monitoring.md`
- **Issue:** `SKILL.md` repeats Dockerfile/Compose specifics (`version:`, `service_healthy`, `down -v`), GitHub Actions specifics (`permissions: {}`, SHA pinning, `${{ }}`), SemVer/tag rules, and probe/replica rules already in the references.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave implementation specifics in the references.
- **Fix:** Rewrote the Standards section: replaced implementation-specific details (Compose `version:`, `service_healthy`, SHA pinning details, probe I/O specifics) with principle-based statements + cross-links to `containers-and-envs.md`, `cicd-pipelines.md`, `release-rollback-monitoring.md`. Kept high-level principles (immutable digest, env vars from secret store, smoke test, rehearsed rollback, symptom alerting).

### 3.2 `[ADDRESSED]` `release-rollback-monitoring.md` overlaps with `database-engineering` and `backend-engineering`
- **Affected:** `devops-deployment/references/release-rollback-monitoring.md` (lines 30, 45–47), `database-engineering/references/schema-and-migrations.md`, `backend-engineering/references/error-handling-and-resilience.md` (line 48)
- **Issue:** Repeats expand → migrate → contract schema-migration steps (`database-engineering`) and liveness/readiness probe rules (`backend-engineering`).
- **Hint:** Keep release/rollback orchestration in `release-rollback-monitoring.md` and link to `database-engineering` and `backend-engineering` for schema and probe mechanics.
- **Fix:** Added cross-links to `database-engineering`/`schema-and-migrations.md` (schema migration steps) and `backend-engineering`/`error-handling-and-resilience.md` (probe handler code). Content retained — these are release orchestration rules that reference implementation details.
