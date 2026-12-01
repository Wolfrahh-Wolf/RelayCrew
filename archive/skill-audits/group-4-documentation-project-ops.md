# Skill Audit: Group 4 — Documentation & Project Operations

Scope: `technical-documentation`, `project-ops` (`SKILL.md` + `references/*.md`).

---

## 1. `technical-documentation`

### 1.1 `[IGNORED]` `specs-and-api-docs.md` overlaps with `api-engineering` and `database-engineering`
- **Affected:** `technical-documentation/references/specs-and-api-docs.md` (lines 26, 51–54), `api-engineering/references/rest-and-contracts.md`, `database-engineering/references/schema-and-migrations.md`
- **Issue:** Repeats `DB.md` rollback rule (`"redeploy old version" is not a rollback`) and API contract conventions (pagination, rate limits, idempotency, time/money formats) owned by `database-engineering` and `api-engineering`.
- **Hint:** Keep prose/formatting/diagram rules in `specs-and-api-docs.md` and link to `api-engineering` and `database-engineering` for contract and migration semantics.
- **Decision:** **No change.** These lines are documentation rules specifying *what to include* in `DB.md` and `API-CONTRACTS.md` sections. The rollback gotcha and convention names are practical guidance for spec writers — not implementation details. Acceptable overlap for a spec-documentation reference.

### 1.2 `[ADDRESSED]` `SKILL.md` duplicates command-proving and drift rules from `readme-changelog-sync.md`
- **Affected:** `technical-documentation/SKILL.md` (lines 41, 45), `readme-changelog-sync.md` (lines 28–36, 75)
- **Issue:** `SKILL.md` repeats proving-command classification and code-vs-doc disagreement escalation already detailed in `readme-changelog-sync.md`.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave procedural steps in the reference.
- **Fix:** Added `readme-changelog-sync.md` cross-links to command-proving (line 41) and code-vs-doc drift (line 45). Kept the high-level principles.

## 2. `project-ops` & Cross-Skill

### 2.1 `[ADDRESSED]` `onboarding-and-playbooks.md` conflicts with `AGENTS.md` on `docs/TECH-STACK.md` owner
- **Affected:** `project-ops/references/onboarding-and-playbooks.md` (line 10), `templates/project/AGENTS.md` (line 18)
- **Issue:** `onboarding-and-playbooks.md` assigns `docs/TECH-STACK.md` to `orchestrator drafts, user confirms`, whereas `templates/project/AGENTS.md` assigns `docs/TECH-STACK.md` to `architect`.
- **Hint:** Align `onboarding-and-playbooks.md` with `AGENTS.md` (or clarify `architect` owns `TECH-STACK.md` while `orchestrator` coordinates).
- **Fix:** Updated line 10: "orchestrator drafts" → "architect drafts, user confirms" to match `AGENTS.md`.

### 2.2 `[ADDRESSED]` `tasks-and-memory.md` uses `tasks/ORD-03.md` instead of `.agents/tasks/<kebab-slug>.md`
- **Affected:** `project-ops/references/tasks-and-memory.md` (lines 24–26), `templates/project/AGENTS.md` (line 80)
- **Issue:** Example index lines point to `tasks/ORD-03.md`, contradicting `AGENTS.md` which specifies `.agents/tasks/<kebab-slug>.md`.
- **Hint:** Update the example links in `tasks-and-memory.md` to `.agents/tasks/<kebab-slug>.md`.
- **Fix:** Updated all 3 example paths: `tasks/ORD-03.md` → `.agents/tasks/refund-endpoint.md`, `tasks/ORD-04.md` → `.agents/tasks/refund-timeout-path.md`, `tasks/ORD-05.md` → `.agents/tasks/partial-refunds.md`.

### 2.3 `[ADDRESSED]` `project-ops/SKILL.md` duplicates onboarding order and MEMORY/TASKS rules from references
- **Affected:** `project-ops/SKILL.md` (lines 37–46), `onboarding-and-playbooks.md`, `tasks-and-memory.md`
- **Issue:** `SKILL.md` repeats the full 11-doc onboarding order, `N/A — <reason>`, `(unverified)` command label, and 1–2 line MEMORY format already in its two references.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave the full list/formats in `onboarding-and-playbooks.md` and `tasks-and-memory.md`.
- **Fix:** Rewrote the Standards section: replaced the 11-doc ordered list and `(unverified)` command label with a cross-link to `onboarding-and-playbooks.md`; replaced the 1–2 line MEMORY format with a cross-link to `tasks-and-memory.md`. Kept the high-level delegation, brief, and memory-principles.
