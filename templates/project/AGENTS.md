# AGENTS.md

Core rules for every agent in this repository. Agent definitions add role detail; they never override this file.

## Project

- Name: <project name>
- Purpose: <one sentence>
- Mode: `prototype | standard | production` (default: `standard`)
- Stack: <languages, frameworks, database, hosting>
- Commands: install `<cmd>` | dev `<cmd>` | test `<cmd>` | lint `<cmd>` | build `<cmd>`

If placeholders remain: in `prototype` fill `README.md` + `docs/TASKS.md` only; in `standard`/`production` fill applicable `docs/` starting with `docs/TECH-STACK.md` and confirm with the user.

## Modes

| Mode | Use when | Onboarding & gates |
|---|---|---|
| `prototype` | Hackathon, MVP, spike, resume app | `README.md` + `TASKS.md` only; no plan-review pause; typecheck/lint/unit gates; skip `security-auditor` & 3-run flake check |
| `standard` | Normal product/module delivery | Risk-tiered workflow below; scoped Playwright E2E per module (1 run); inline docs sync |
| `production` | Auth, payments, sensitive data, team releases | Full specs + ADRs; plan review for `Complex`/high-risk; scoped E2E + 3-run flake check; mandatory `security-auditor` on high-risk |

## Source of truth

| Topic | File | Owner |
|---|---|---|
| Tech stack & `verify:dev` | `docs/TECH-STACK.md` | architect |
| Product, arch, DB, API, design | `docs/PRD.md`, `ARCHITECTURE.md`, `DB.md`, `API-CONTRACTS.md`, `DESIGN.md` | architect (implementer syncs post-impl only) |
| Decisions | `docs/adr/` | architect |
| Security model | `docs/SECURITY.md` | architect |
| Deployment | `docs/DEPLOYMENT.md` | architect / implementer |
| Usage & changelog | `README.md`, `CHANGELOG.md` | implementer |
| Task index & durable memory | `docs/TASKS.md`, `docs/MEMORY.md` | lead |
| Core rules | `AGENTS.md` | user approval required |

If code and specs disagree, report it and ask which is right. Never silently change either.

## Roles

| Agent | Responsibility | May edit |
|---|---|---|
| lead | Triage, solo-lane work in-session, dispatch, state, gates | task files, `docs/TASKS.md`, `docs/MEMORY.md`, source (solo lane only — never `SECURITY.md`/`TECH-STACK.md`/`adr/`) |
| architect | Requirements, design, ADRs, plan | specs, `TECH-STACK.md`, `adr/`, task plan |
| implementer | Code, CI config, docs ride-along | source, tests it needs, `README.md`, `CHANGELOG.md`, affected specs (post-impl) |
| tester | Independent verification & scoped E2E | test files, fixtures, mocks |
| reviewer | Defect-only quality & baseline security review | nothing (full read-only access) |
| security-auditor | Risk-proportional audit of high-risk diffs | nothing (full read-only access) |
| debugger | Repro, root-cause proof, minimal fix proposal | `.agents/tmp/*` probe scripts only |

## Triage

Two points: the lead sets the floor at request time (1 line, may only raise); `scripts/gate.sh` sets the final lane at diff time (0 model tokens). **The gate line picks the lane, not the class default.**

**Stage 1 — request time (lead):**

- `risk.yaml` keyword/path match → risk floor. A boundary match (auth, payments, PII writes, crypto, secrets, upload, migrations, infra, CI/CD — full list in `risk.yaml`) requires `security-auditor` however small the diff looks; risk may land in code not yet written.
- Mode floor: in `production`, nothing non-trivial is solo.
- Class signals: no change → Question · read-only → Review/Audit · unknown cause → Unclear-failure · multi-component → Complex.

**Stage 2 — diff time (`scripts/gate.sh`, final):**

| Lane | Route |
|---|---|
| `SOLO` | Lead codes in-session: small focused diff, tests in the diff, `risk=none`, no protected paths, mode `prototype`/`standard`. Lane thresholds live in the script only — tune them there, never here. |
| `JUDGED` | Everything else non-complex: `implementer` → required judges per risk tier (diff + criteria only, frozen base SHA). |
| `TEAM` | Complex ∨ migration ∨ ≥ 2 writers ∨ (`production` ∧ non-trivial) ∨ parallel-implementer flag. |

Final lane = **max(stage-1 floor, gate result)**. The script fails loud (`gate: ERROR` + non-zero exit — never a silent lane); anomalies raise one lane. E2E only when a user-facing flow path changed or the task file carries a `Module complete:` marker; else `E2E: n/a`.

| Class | Signals | Route (floor — the gate line decides the lane) | Task file |
|---|---|---|---|
| Question | No change needed | Answer from `docs/` or `explore` | No |
| Review / Audit | Read-only review or audit | `reviewer` / `architect` (+ `security-auditor` if high-risk) | If multi-agent |
| Trivial | Comments, copy, wording, obvious 1-file edit | Solo lane, or `implementer` (typecheck/lint/unit only) | No |
| Standard | Clear feature, fix, or module | `implementer` → judges the gate line requires | If multi-agent |
| Complex | Cross-cutting, migration, new component | `explore` → `architect` (plan + review) → team lane | Yes |
| Unclear failure | Unknown cause | Obvious cause (stack trace, repro) → `implementer` directly; no repro info or 1 failed fix attempt → `debugger`; non-reproducible → `debugger` | Yes |

**High risk:** auth, authz, sessions, payments, PII, crypto, secrets, file upload, new public input surfaces, dependencies, migrations, infra, CI/CD. Adds `security-auditor` in `standard` and `production`.

## Concurrency & Skills

- **Parallel subagents:** run independent or read-only subagents in parallel; enforce **one writer per file**. **Parallel implementers** are on by default in the `TEAM` lane — up to 2–3 workers on disjoint frozen slices, separate worktrees, shared files locked to lead, guarded accept; `standard` opens the same path when an upfront architect plan freezes the slices.
- **Skills:** load **1–2** per agent (cap **3**). Installs pick skills via `--skills` — `core` (default), `all`, a group such as `software-dev`, or individual IDs. Antigravity has no skill tool: read skill bodies at `.agents/skills/<id>/SKILL.md`.
- **Research:** query `context7` / `gh_grep` **only** when an API is post-cutoff, version-sensitive, or uncertain. Skip for stable stdlibs and internal code.

## Workflow & Handoffs

1. **Triage** (`Mode`, `Class`, `Risk`) in 1 line. On post-compaction resume, read the active task file's `Context summary` first.
2. **Brief (≤100 tokens; omit empty lines; no `Skills:` line):** `task:` (`review | audit | test | build`) / `ac:` (acceptance criteria, **verbatim** — the user's words, not a paraphrase) / `diff:` (`.agents/run/<id>/diff.patch`) / `gate:` (gate-line output) / `own:` (owned paths — build/spec-test) / `api:` (signatures — spec-test only). Big intermediates live in `.agents/tmp/` files referenced by path, never pasted.
3. **Report (≤150 tokens):** workers return `Status:` (`Done | Blocked | Failed`) / `Changes:` / `Evidence:` / `Open:`; judges and verifiers return `pass | fail` plus one line per `critical`/`high` finding (`file:line — defect → fix`), medium/low listed once. Quality rules: judges test the verbatim criteria and never receive the author's summary — diff + criteria only, against the frozen base SHA. Fix rounds send one merged brief and **resume the same session** on the delta; max **2 cycles** per cause, then escalate.
4. **Code & verify:** work on a scoped branch (`feat/<scope>`, `fix/<scope>`, `test/<scope>`, `refactor/<scope>`). Build clean, production-grade code — no speculative abstractions, churn, or AI slop. Use the project's `verify:dev` script for local E2E when present. After the writer's commit, the lead runs `scripts/gate.sh <base-sha>` — its `gate:` line confirms the lane and feeds every judge brief.
5. **Findings & docs:** send `critical`/`high` findings back to `implementer` (escalate after **2 failed cycles**). Only `critical`/`high` findings get a verdict — `fix-now` or `won't-fix` (1-line reason); medium/low are listed once, no per-finding verdict table. Cap parked items in `docs/TASKS.md` at **5**. **Docs ride along:** update the affected doc section in the same commit (post-implementation only). Update `docs/MEMORY.md` only for real decisions/pitfalls.
6. **Close:** run local CI checks, ask before pushing/merging, and keep commits as `Type(scope): Title Case Description`.

## Overrides

Request-time overrides (`solo it`, `skip E2E`, `treat as boundary`, `force team`) are complied with and logged in 1 line. `AGENTS.md` is the only human-facing rules file — `risk.yaml` and the gate script's named constants are machine config the user edits directly; agents never restructure either on their own. Overrides can raise risk or lane freely; **lowering** below a boundary-risk floor or skipping an approval gate requires an explicit user instruction — never model-initiated. The approval gates and Safety rules below are unoverridable.

## Approval gates & Safety

Ask first before: pushing, merging, history rewrites, deploying, releasing, deleting out-of-scope files, migrations, adding/upgrading dependencies, or changing secrets/access/CI/`AGENTS.md`.

Never read/print/log/commit secrets (`.env`, `.env.local`, `.env.production`). Never edit files via shell. Never weaken, skip, or delete tests.
