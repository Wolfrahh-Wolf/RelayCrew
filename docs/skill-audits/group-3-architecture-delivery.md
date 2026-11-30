# Skill Audit: Group 3 — Architecture & Delivery

Scope: `architecture-planning`, `git-version-control`, `devops-deployment` (`SKILL.md` + `references/*.md`).

---

## 1. `architecture-planning`

### 1.1 `SKILL.md` duplicates ADR, estimation, and spike rules from its references
- **Affected:** `architecture-planning/SKILL.md` (lines 45–49), `system-design-and-adrs.md` (lines 56–57), `task-breakdown-and-estimation.md` (line 50), `tech-evaluation-and-spikes.md` (lines 12–20, 51)
- **Issue:** `SKILL.md` repeats ADR status/supersession mechanics, `low/likely/high` estimate format, hard-gate-before-scoring, and spike-discard rules already in the references.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave procedural mechanics in the references.

### 1.2 `system-design-and-adrs.md` duplicates retry and health-check rules from `backend-engineering`
- **Affected:** `architecture-planning/references/system-design-and-adrs.md` (lines 38–40), `backend-engineering/references/error-handling-and-resilience.md` (lines 36–39, 48)
- **Issue:** Both files state one-layer bounded jittered retries for idempotent ops and separate liveness vs. readiness probes.
- **Hint:** Keep architectural failure-mode table guidance in `system-design-and-adrs.md` and link to `backend-engineering` for retry/probe implementation rules.

## 2. `git-version-control`

### 2.1 Default commit-casing rule conflicts with `templates/project/AGENTS.md`
- **Affected:** `git-version-control/references/git-and-gh-workflow.md` (line 52), `templates/project/AGENTS.md` (line 127)
- **Issue:** `git-and-gh-workflow.md` defaults to `lowercase` description (`fix(billing): cost is $5`), whereas `templates/project/AGENTS.md` mandates capitalized type and capitalized description (`Feat(scope): Capitalized Description`).
- **Hint:** Note in `git-and-gh-workflow.md` that `AGENTS.md` overrides the lowercase default, or align the default casing.

### 2.2 `SKILL.md` duplicates exact flags and syntax from `git-and-gh-workflow.md`
- **Affected:** `git-version-control/SKILL.md` (lines 34–42), `git-version-control/references/git-and-gh-workflow.md`
- **Issue:** `SKILL.md` repeats specific flags (`--force-with-lease=<ref>:<expected-sha>`, `--match-head-commit`, `--method GET`, `--body-file`) and branch/commit templates already in `git-and-gh-workflow.md`.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave exact CLI flags in `git-and-gh-workflow.md`.

## 3. `devops-deployment` & Cross-Skill

### 3.1 `SKILL.md` duplicates detailed rules from all three references
- **Affected:** `devops-deployment/SKILL.md` (lines 37–48), `containers-and-envs.md`, `cicd-pipelines.md`, `release-rollback-monitoring.md`
- **Issue:** `SKILL.md` repeats Dockerfile/Compose specifics (`version:`, `service_healthy`, `down -v`), GitHub Actions specifics (`permissions: {}`, SHA pinning, `${{ }}`), SemVer/tag rules, and probe/replica rules already in the references.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave implementation specifics in the references.

### 3.2 `release-rollback-monitoring.md` overlaps with `database-engineering` and `backend-engineering`
- **Affected:** `devops-deployment/references/release-rollback-monitoring.md` (lines 30, 45–47), `database-engineering/references/schema-and-migrations.md`, `backend-engineering/references/error-handling-and-resilience.md` (line 48)
- **Issue:** Repeats expand → migrate → contract schema-migration steps (`database-engineering`) and liveness/readiness probe rules (`backend-engineering`).
- **Hint:** Keep release/rollback orchestration in `release-rollback-monitoring.md` and link to `database-engineering` and `backend-engineering` for schema and probe mechanics.
