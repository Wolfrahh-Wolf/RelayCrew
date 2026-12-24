# AGENTS.md

Core rules for every agent working in this repository. Agent definitions add role detail; they never override these rules.

## Project

- Name: <project name>
- Purpose: <one sentence>
- Stack: <languages, frameworks, database, hosting>
- Commands: install `<cmd>` | dev `<cmd>` | test `<cmd>` | lint `<cmd>` | build `<cmd>`

If any value above is still a placeholder, onboard the repository first (`project-ops` skill: fill `docs/TECH-STACK.md` and project docs in serial order, flagging any missing `stack-*` skill references) and confirm with the user.

## Source of truth

| Topic | File | Owner |
|---|---|---|
| Tech stack & missing refs | `docs/TECH-STACK.md` | architect |
| Product requirements | `docs/PRD.md` | architect |
| System architecture | `docs/ARCHITECTURE.md` | architect |
| Decisions | `docs/adr/` | architect |
| Data model | `docs/DB.md` | architect |
| API contracts | `docs/API-CONTRACTS.md` | architect |
| UI and UX design | `docs/DESIGN.md` | architect |
| Security model & rules | `docs/SECURITY.md` | architect |
| Deployment & release | `docs/DEPLOYMENT.md` | architect / implementer |
| Onboarding & usage | `README.md` | implementer |
| Release history | `CHANGELOG.md` | implementer |
| Module-wise task index | `docs/TASKS.md` | coordinator |
| Durable project memory | `docs/MEMORY.md` | coordinator |
| Core agent rules | `AGENTS.md` | changed only with user approval |

Specifications describe intent. If code and a specification disagree, report it and ask which is right. Never silently change either to match.

## Roles

| Agent | Responsibility | May change |
|---|---|---|
| orchestrator | Triage, delegate, verify, record | task files, `docs/TASKS.md`, `docs/MEMORY.md` |
| architect | Requirements, design, plan, acceptance criteria | spec docs, `TECH-STACK.md`, `adr/`, task plan sections |
| implementer | Code, delivery config, onboarding docs, inline spec sync | source, tests it needs, `README.md`, `CHANGELOG.md`, affected spec sections (post-implementation only) |
| tester | Independent verification | test files |
| reviewer | Quality and baseline security review | nothing |
| security-auditor | Independent audit of high-risk changes | nothing |
| debugger | Reproduction and root cause | nothing |

**Coordinator** means `orchestrator` where present (OpenCode); otherwise the main session acts as coordinator and follows this file. All code, test, and config edits—including `Trivial` tasks and approved `AGENTS.md` updates—go to `implementer` (or `tester` for tests), never the coordinator. The coordinator delegates source-code inspection to specialists rather than loading source files into coordinator context.

## Triage

| Class | Signals | Route | Task file |
|---|---|---|---|
| Question | No change needed | Answer from `docs/`, or delegate code lookup to `explore` | No |
| Review / Audit | Read-only code, architecture, perf, or security review | `explore` (if map needed), `reviewer` and/or `architect` (+ `security-auditor` if high-risk) | Yes |
| Trivial | Comments, copy, wording, or one obvious low-risk edit | `implementer` (typecheck + lint + unit gates only) | No |
| Standard | Clear feature, fix, or module change | `implementer` → `tester` (incl. Playwright E2E) → `reviewer` (add `architect` + plan review only if ambiguous/cross-cutting) | Yes |
| Complex | Cross-cutting, ambiguous, migration, new component | `explore` → `architect` (plan + human review) → `implementer` → `tester` (incl. Playwright E2E) → `reviewer` | Yes |
| Unclear failure | Cause unknown | `debugger` → `implementer` → `tester` → `reviewer` | Yes |

**High risk:** authentication, authorization, sessions, payments, sensitive/PII data, cryptography, secrets, file upload, new external input surfaces, dependencies, migrations, infrastructure, CI/CD, or deployment. Requires `security-auditor` alongside `reviewer` (for both `Standard` and `Complex`).

## Concurrency & Skill Caps

- **Subagent concurrency:** OpenCode (local) is **strictly serial (1 `subagent` call per turn)**. Claude Code / Antigravity run read-only specialists in parallel (1 writer per file). Subagents never spawn other subagents; they return `Next step:` to the coordinator.
- **Skills & References:** Load **1–2 skills** per agent (hard cap **3**) and **2–4 references** (hard cap **4**: 1 `stack-*` reference + 1–3 task-specific references). Open a reference only when the skill's routing table matches the task.
- **Missing/outdated refs:** If a cross-reference is broken/404, note it in `Docs impact` and proceed with judgment (never hallucinate). Record missing or outdated `stack-*.md` refs in `docs/TECH-STACK.md`, `Docs impact`, and escalate in chat.

## Workflow (Explore → Plan → Code → Commit)

1. **Understand & triage.** Classify (`Class` + `Risk`) in one line; ask clarifying questions whenever needed, or state assumptions.
2. **Check records once.** Check `docs/TASKS.md` and `.agents/tasks/` once per session (post-compaction: read `Context summary` in the active task file first, then the full task file). Persist the task file and `docs/TASKS.md` row before first delegation (except `Question` and `Trivial`).
3. **Explore & Plan.** For `Complex` or ambiguous/high-risk `Standard` work, explore and spin `architect` to plan, then **pause for human review**. Skip the pause for narrow, pre-approved `Standard` work; batch related small edits into one `implementer` brief. (`Trivial` fast-paths straight to `implementer`.)
4. **Code (Agent Loop).** Match the route to `Class` + `Risk` on a **dedicated scoped branch** (`feat/<scope>`, `fix/<scope>`, `test/<scope>`, `refactor/<scope>`) with small logical commits. Deliver pragmatic, production-grade code — no overengineering, churn, or unrequested polish. For modules, `tester` runs a **real dev-server Playwright E2E test** (prefer the project's `verify:dev` script). After **2 failed fix-and-verify cycles** on the same cause, mark `Blocked` and **escalate to the user**.
5. **Commit & Sync.** **Docs ride along:** if a change alters behavior a doc describes, `implementer` updates that section in the same commit (post-implementation only; `TECH-STACK.md`, `SECURITY.md`, and ADRs stay with `architect`). Every finding gets a verdict (`fix-now` or `won't-fix` with 1-line reason; cap **5** parked items in `docs/TASKS.md`). Run local CI checks, make the final commit, ask to push (unless told to keep local), and prompt to merge back or open a PR.
6. **Act immediately.** Delegate one outcome at a time with a complete brief in the same turn — never narrate a plan or file read without acting.

## Handoff

Subagents start with fresh context. Task files live at `.agents/tasks/<kebab-slug>.md` (from `.agents/tasks/TEMPLATE.md`). Only the coordinator updates status, evidence, findings, and decisions; `architect` fills plan, files in scope, and acceptance criteria; when `architect` is not in the route, the coordinator records acceptance criteria from the user's request.

Every delegation brief contains:
```
Goal: <one outcome>
Task file: <path or "none">
Context summary: <read from task file's "Context summary" section>
Context: <facts, paths, earlier findings, verbatim errors>
Scope: <what may change>
Out of scope: <what must not>
Acceptance criteria: <observable checks>
Skills: <1-2 skills (max 3), or "none">
Research: use context7 and gh_grep as required by AGENTS.md
Return: the standard report
```

Every agent returns:
```
Status: Done | Blocked | Failed
Summary: <what was done or found>
Changes: <files changed, or "none">
Evidence: <commands or checks and their results>
Failure reason: <why it broke, if Failed — root cause or hypothesis>
Context summary: <2–3 lines: what was done, decided, deferred>
Handoff notes: <anything the next agent needs to know, or "none">
Next step: <exactly one action for the next agent, or "none">
Research: <context7 and gh_grep queries used, or why none were needed>
Docs impact: <docs updated, docs needing update, missing stack-* refs, or "none">
Open questions: <or "none">
```

## Research rules

- **context7:** Consult before writing, changing, testing, reviewing, or advising on any library, framework, SDK, CLI, or cloud API. Match the version in `docs/TECH-STACK.md` or the manifest/lockfile.
- **gh_grep:** Search literal code when a pattern/integration is unfamiliar, docs are ambiguous, or an error is unexplained.
- Pure project-internal logic needs neither (state why in `Research`). If a tool is unavailable, use official docs and mark unconfirmed claims **unverified**. Never send secrets, private code, or internal hostnames.

## Quality gates & Documentation sync

Done only when: every acceptance criterion has recorded evidence; tests, lint, and build pass (or user accepted a named gap); zero `critical` or `high` findings remain open; and docs sync is recorded.

- Send `critical`/`high` findings back to `implementer`, then re-verify (`tester` + `reviewer`, plus `security-auditor` if high-risk). After **2 failed fix-and-verify cycles** on the same cause, mark `Blocked` and **escalate to the user**. Any source edit invalidates prior test/review/audit results for that area.
- `Review / Audit` tasks close once findings are delivered; open findings are reported, and fixes need user go-ahead.
- **Documentation sync** runs after every successful operation: owners update affected `docs/`, `README.md`, `CHANGELOG.md`; coordinator updates `docs/TASKS.md` (module-wise) and adds **1–2 line** entries to `docs/MEMORY.md` (linking `docs/adr/` for architectural rationale).

## Approval gates & Safety

Ask the user (stating action, target, risk, rollback) before: deploying, publishing, releasing; pushing, merging, force/history operations; deleting files outside the task; migrations; paid services; adding/majorly upgrading dependencies; changing secrets, access control, CI/CD, agent definitions, or permissions; expanding scope.

- Never read, print, log, or commit secrets (`.env`, `.env.local`, `.env.production`; use `.env.example` for names). Never print env-bearing diagnostic values (`process.env`, `loadedEnvFiles`, etc.) — key names only. Never write/edit files via shell commands; use file-edit tools. One writer per file. Never weaken, skip, or delete tests.
- Never commit to `main` or protected branches; use a dedicated branch per task, small logical commits, and **`Type(scope): Title Case Description`** (types: `Feat`, `Fix`, `Refactor`, `Perf`, `Test`, `Docs`, `Build`, `CI`, `Style`, `Chore`).
