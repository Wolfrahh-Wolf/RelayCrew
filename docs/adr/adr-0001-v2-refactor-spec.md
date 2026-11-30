# RelayCrew v2 Refactor Specification (Historical Record)

Status: **Superseded** — merged into `main`. The v2 refactor is complete; current truth lives in `catalogue.yaml`, `agent-source/`, `AGENTS.md`, and `skill-source/`.
Purpose: Archived record of the v2 refactor that consolidated 19 legacy skills into 13 focused skills. See `catalogue.yaml` for current skill taxonomy.

---

## 1. Core Architectural Principles

1. **Progressive Disclosure (3 Tiers):**
   - **Tier 0 (`AGENTS.md`):** Global rules (Triage, Handoff/Report contract, Research policy, Quality/Approval gates, Docs sync, Safety). Max **130 lines**.
   - **Tier 1 (`agent-source/*.md`):** Role-specific workflow, boundaries, and escalation only. No duplicated global rules or contradicting few-shot examples.
     - `orchestrator.md`: **100–140 lines** (~4.5–6 KB) — strict serial control plane.
     - Specialists (`architect`, `implementer`, `tester`, `reviewer`, `security-auditor`, `debugger`): **50–75 lines** each.
   - **Tier 2 (`SKILL.md`):** Router + non-negotiable domain guardrails. Target **45–75 lines** (~2–3.5 KB), hard cap **100 lines** (~4.5 KB).
   - **Tier 3 (`references/*.md`):** Delta-only knowledge (opinionated defaults, decision tables, version-specific traps, 1–2 minimal bad→good snippets). Target **70–130 lines** (~3.5–6.5 KB), hard cap **160 lines** (~8 KB).
2. **Delta-Only Content:** Assume the model is a senior engineer. Never teach basic language syntax, standard HTTP verbs, or textbook SOLID/OOP definitions.
3. **Single Source of Truth:** Never repeat a rule across `AGENTS.md` → `agent.md` → `SKILL.md` → `reference.md`. Link or refer by section name.
4. **Splitting Rule:** Split a reference *only* when it exceeds **160 lines** or mixes **two independent triggers** where loading one drags in unused noise. Every split file must be self-contained with zero overlapping rules.
5. **Missing Stack Flagging:** When a project uses a language/framework without a matching `stack-*.md` reference, agents flag it in `Docs impact` / `Follow-ups` and `docs/TECH-STACK.md` so RelayCrew grows intentionally.

---

## 2. Execution & Load Caps

| Environment | Active Subagents | Skills / Agent | References / Agent |
|---|---|---|---|
| **OpenCode (Local 16GB VRAM / 128K)** | **1 (strictly serial)** | **1–2** (hard cap **3**) | **2–4** (hard cap **4**): 1 `stack-*` + 1–3 task refs |
| **Claude Code / Antigravity (Cloud)** | **1 writer** or **2–3 read-only** | **1–2** (hard cap **3**) | **2–4** (hard cap **4**): 1 `stack-*` + 1–3 task refs |

---

## 3. Agents (7 Specialists + Built-in `explore`)

- `orchestrator` *(OpenCode primary; main session acts as coordinator in Claude Code / Antigravity)* — Triage, task state, serial delegation, quality gates, docs sync. Context firewall + zero shell.
- `architect` — Requirements, system design, specs (`PRD`, `ARCHITECTURE`, `DB`, `API-CONTRACTS`, `DESIGN`, `SECURITY`, `DEPLOYMENT`), ADRs, task breakdown.
- `implementer` — Production code, delivery configs, `README.md`, `CHANGELOG.md`.
- `tester` — Independent verification, unit/integration/E2E/Playwright tests.
- `reviewer` — Read-only quality, correctness, maintainability, performance, baseline security review.
- `security-auditor` — Read-only deep audit for high-risk changes (auth, secrets, payments, migrations, infra, deps).
- `debugger` — Read-only reproduction, isolation, and root-cause proof.

---

## 4. Locked Skill Taxonomy (13 Skills · 42 References)

*(Note: `languages-clean-code` is retired into `stack-*` refs; `technical-research` is retired into `AGENTS.md` + `tech-evaluation-and-spikes.md`; `testing-strategy` + `test-driven-development` → `testing-engineering`; `sdlc-workflows` + `project-memory` → `project-ops`.)*

| # | Skill ID | Agents | References (Growable `stack-*` marked `+`) |
|---|---|---|---|
| 1 | `architecture-planning` | `architect` | `requirements-and-acceptance.md`, `system-design-and-adrs.md`, `task-breakdown-and-estimation.md`, `tech-evaluation-and-spikes.md` |
| 2 | `frontend-engineering` | `implementer`, `reviewer`, `debugger` | `stack-react-nextjs.md` `+`, `stack-jinja-html.md` `+`, `state-and-ui-ux.md`, `accessibility-and-perf.md` |
| 3 | `backend-engineering` | `implementer`, `reviewer`, `debugger` | `stack-node-express.md` `+`, `stack-python-backend.md` `+`, `stack-nextjs-backend.md` `+`, `stack-java.md` `+`, `stack-cpp.md` `+`, `auth-and-authorization.md`, `error-handling-and-resilience.md`, `caching-and-performance.md` |
| 4 | `api-engineering` | `architect`, `implementer`, `reviewer`, `security-auditor` | `rest-and-contracts.md`, `openapi-and-versioning.md`, `graphql.md`, `rate-limiting.md` |
| 5 | `database-engineering` | `architect`, `implementer`, `reviewer`, `debugger` | `stack-postgres.md` `+`, `stack-mongodb.md` `+`, `schema-and-migrations.md`, `queries-indexing-perf.md` |
| 6 | `testing-engineering` | `tester`, `implementer`, `reviewer` | `strategy-and-tdd.md`, `unit-and-integration.md`, `e2e-and-playwright.md`, `test-design-and-doubles.md` |
| 7 | `code-review` | `reviewer` | `review-guide.md` |
| 8 | `debugging` | `debugger` | `debugging-playbook.md` |
| 9 | `security-engineering` | `security-auditor`, `architect`, `reviewer` | `threat-model-and-owasp.md`, `auth-api-data-security.md`, `secrets-and-deps.md`, `infra-and-cicd-security.md`, `audit-reporting.md` |
| 10 | `git-version-control` | `implementer`, `debugger` | `git-and-gh-workflow.md` |
| 11 | `devops-deployment` | `implementer`, `security-auditor`, `debugger` | `containers-and-envs.md`, `cicd-pipelines.md`, `release-rollback-monitoring.md` |
| 12 | `technical-documentation` | `implementer`, `architect` | `readme-changelog-sync.md`, `specs-and-api-docs.md` |
| 13 | `project-ops` | `orchestrator` | `onboarding-and-playbooks.md`, `tasks-and-memory.md` |

---

## 5. Onboarding Project Docs (Serial Fill Order)

Fill during onboarding in this exact order (mark non-applicable domain docs `N/A — <reason>` in 1 line):

1. `docs/TECH-STACK.md` — Locked languages, frameworks, DB, versions; flag missing `stack-*` refs.
2. `README.md` *(root)* — Overview, setup, verified install/dev/test/lint/build commands.
3. `docs/PRD.md` — Goals, non-goals, user flows, acceptance criteria (user + `architect`).
4. `docs/ARCHITECTURE.md` + `docs/adr/` — Components, boundaries, data flow, ADRs.
5. `docs/DB.md` — Schema/entities, indexes, migration & rollback notes.
6. `docs/API-CONTRACTS.md` — Endpoints/events, payloads, error format, auth & rate limits.
7. `docs/DESIGN.md` — UI layout, color palette, typography, tokens, interaction states.
8. `docs/SECURITY.md` — Auth model, trust boundaries, data classification, security rules.
9. `docs/DEPLOYMENT.md` — Environments, CI/CD, release steps, rollback, healthchecks.
10. `docs/MEMORY.md` — Concise **1–2 line** entries only, pointing to `docs/adr/XXXX-*.md` for rationale.
11. `docs/TASKS.md` — **Module-wise** task index seeded from initial backlog.
