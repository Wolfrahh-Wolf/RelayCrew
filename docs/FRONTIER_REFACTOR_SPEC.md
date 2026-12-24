# Frontier-Only Refactor Spec (Initial 13 Core Skills + Agent Prompts)

> **Scope:** Refactor the **initial 13 core skills** (`catalogue.yaml` / `skill-source/`), `agent-source/*.md`, and `templates/project/AGENTS.md` to a single **Frontier-tier** baseline (Claude Code, Gemini, Qwen4 Basalt).  
> **Out of scope:** The 13 newly added asset/workflow skills (`docx-documents`, `pdf-documents`, `pptx-presentations`, `xlsx-spreadsheets`, `doc-coauthoring`, `frontend-design`, `webapp-testing`, `theme-factory`, `canvas-design`, `web-artifacts-builder`, `mcp-builder`, `skill-creator`, `algorithmic-art`) stay untouched.

---

## 1. Guiding Principle

**"Assume the model is already smart."**  
Every line in a `SKILL.md`, `references/*.md`, or `agent-source/*.md` must earn its tokens by capturing at least one of:
1. **Repo/team-specific policy** (commit format, branching, approval gates, ownership).
2. **Non-obvious version/platform traps** (e.g., Next.js 15 `no-store` flip, Express 5 `req.body`, `gh api` POST flip, PowerShell quoting, worktree `node_modules` junction wipe).
3. **Exact defaults & thresholds** (e.g., Argon2id params, TTL jitter `±10–20%`, pool sizing formula, 2-cycle escalation).
4. **Repeatable verification checklists & output contracts.**

**Delete outright:** textbook definitions, generic coding advice, redundant Bad/Good code-example blocks, and rules already stated in `AGENTS.md` or `shared/*.md`.

---

## 2. Fate of the Initial 13 Core Skills

| Skill | Action | Notes |
|---|---|---|
| `git-version-control` | **Keep (tighten)** | Keep `gh`/PowerShell traps, force-push/recovery, worktree warning. Deduplicate commit format against `AGENTS.md`; fix `Ci`/`CI` casing; remove `bisecting` from description. |
| `code-review` | **Keep (tighten)** | Deduplicate ~30% against `agent-source/reviewer.md`; fix intake conflict (`request once` vs `immediate unable to review`); fix `agent-source/reviewer.md` path ref. |
| `security-engineering` | **Keep (tighten)** | Keep concrete OWASP/ASVS checks, threat-model checklist, audit severity/report contract. Drop generic security 101 prose. |
| `testing-engineering` | **Keep (tighten)** | Keep static+runtime rule, 3x flakiness check, Playwright traps. Cut TDD/unit-test textbook prose. |
| `architecture-planning` | **Keep (tighten)** | Keep ADR template trigger, escalation limits, onboarding doc order. Cut generic system-design prose. |
| `backend-engineering` | **Trim heavily** | Keep `stack-*` **version-breaking traps & concrete defaults** (cut ~150 lines of Bad/Good code examples). Trim `auth-and-authorization` to exact params/traps, `caching-and-performance` to formulas/invalidation, and `error-handling-and-resilience` to ~30 lines (deadline ordering, retry-one-layer, idempotency spec, liveness≠readiness). |
| `frontend-engineering` | **Trim heavily** | Keep `stack-react-nextjs` / `stack-jinja-html` traps & concrete a11y/perf thresholds; cut generic UI/state prose and duplicate examples. |
| `database-engineering` | **Trim heavily** | Keep `stack-postgres` / `stack-mongodb` version traps, lock/isolation gotchas, safe-migration rules; cut textbook SQL/index prose. |
| `api-engineering` | **Trim heavily** | Keep RFC 9457 `problem+json`, `Idempotency-Key` spec, pagination/rate-limit header contracts; cut REST 101 prose. |
| `devops-deployment` | **Trim heavily** | Keep container hardening, CI/CD pinning, rollback/health-check gates; cut Docker/CI intro prose. |
| `debugging` | **Keep (tighten)** | Keep static-before-runtime rule, 5-hypothesis limit, disposable-copy proof rule, 3-attempt escalation. |
| `technical-documentation` | **Trim / consider merging** | Keep `README`/`CHANGELOG`/spec ownership sync rules; drop generic writing advice. |
| `project-ops` | **Keep (tighten)** | Keep onboarding doc order, task-file compact-resume format, `TASKS.md`/`MEMORY.md` rules. |

---

## 3. Writing-Style Corrections (`AGENTS.md` & `agent-source/*.md`)

1. **Single source of truth (zero cross-tier duplication):**
   - Commit format lives **once** in `AGENTS.md` (skills link to it, don't restate it).
   - Review/audit rules live **once** in the agent file (`reviewer.md` / `security-auditor.md`); skills carry only delta checklists.
   - Align `implementer.md` (`1–3 task refs`) with skill cap wording.
2. **Imperative, concise, with brief *why* on non-obvious traps:**
   - Replace narrative explanations with crisp bullets/tables.
   - Keep a 1-clause *why* on counter-intuitive rules (e.g., *"invalidate after commit — racing readers re-cache stale data"*).
3. **Soften hard MCP assumptions:**
   - Replace mandatory `context7` / `gh_grep` wording with *"use `context7`/`gh_grep` if available; otherwise official docs"* so platforms without those MCP servers don't stall.
4. **Fix broken/source-tree references:**
   - Never link `agent-source/*.md` inside `skill-source/` (dangles after `sync.py` copies to `.claude/agents/` or `.opencode/agents/`).
5. **Trigger-rich `SKILL.md` descriptions:**
   - Raise `description` limit in `scripts/validate.py` (`200` → `350` chars) and include concrete keywords/verbs to prevent undertriggering.

---

## 4. Execution Phases & Verification

1. **Phase 1 — Quick bug fixes & validator prep:** Fix `Ci`/`CI`, `bisecting`, `code-review` intake conflict + path ref, ref-budget mismatch, and raise `validate.py` description cap to 350 chars.
2. **Phase 2 — Compact the 13 core skills (batch by batch):** Strip textbook prose, Bad/Good code examples, and cross-tier duplication; enrich `SKILL.md` descriptions.
3. **Phase 3 — Tighten `agent-source/*.md` & `AGENTS.md`:** Soften MCP wording, remove duplicated prose, verify one-source-of-truth links.
4. **Gate after every batch:**
   ```bash
   python scripts/build_prompts.py
   python scripts/validate.py --require-all
   python -m unittest tests/test_framework.py
   ```
5. **Optional post-check:** Run Qwen4 Basalt against the updated files to flag any remaining ambiguity.
