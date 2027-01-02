# RelayCrew: Architecture

## Overview

RelayCrew is a neutral multi-agent delivery spec compiled into OpenCode, Claude Code, and Antigravity configs. It defines 7 specialist agents, 26 engineering skills, and a three-tier source model that keeps documentation delta-only and link-traced.

## Three-Tier Source Model

| Tier | File | Rule |
|---|---|---|
| **0** | `AGENTS.md` | Global rules (triage, handoff, quality gates, safety). Max 130 lines. |
| **1** | `agent-source/*.md` | Role-specific workflow, boundaries, escalation. No duplicated global rules. |
| **2** | `SKILL.md` | Router + non-negotiable domain guardrails. Target 45–75 lines, hard cap 100. |
| **3** | `references/*.md` | Delta-only knowledge (opinionated defaults, decision tables, traps). Target 70–130 lines; 160 is a soft cap. |

**Rules:** Assume the model is a senior engineer. Never repeat a rule across tiers — link by section name. Split a reference when it mixes two independent triggers; 160 lines is a soft authoring target, not enforced. `validate.py` treats a `SKILL.md` over 100 lines as an error but does not enforce reference line counts (it only warns on references under 20 lines). Some extras-pack references exceed the soft target; split them during the next content pass.

## Agent Team

| Agent | Role | Scope |
|---|---|---|
| **lead** | Control-plane | Triage, solo-lane coding, dispatch, task state, quality gates, docs sync. Scoped shell only. |
| **architect** | Design | Requirements, system design, specs (PRD, ARCHITECTURE, DB, API-CONTRACTS, DESIGN, SECURITY, DEPLOYMENT), ADRs, task breakdown. Read-only to source code. |
| **implementer** | Code | Production code, delivery configs, README, CHANGELOG. Full code authoring. |
| **tester** | Verification | Unit, integration, E2E, Playwright tests. Independent from implementer. |
| **reviewer** | Quality | Read-only review of correctness, maintainability, performance, baseline security. |
| **security-auditor** | Deep audit | Read-only audit of auth, secrets, payments, migrations, infra, dependencies. |
| **debugger** | Root cause | Read-only reproduction, isolation, and root-cause proof. |

## Skill Taxonomy (26 Skills)

| # | Skill | Agents | Key References |
|---|---|---|---|
| 1 | `architecture-planning` | `architect` | requirements, ADRs, estimation, tech evaluation |
| 2 | `frontend-engineering` | `implementer`, `reviewer`, `debugger` | React/Next.js, Angular, Svelte, Vue, Jinja/HTML stacks, state, accessibility & perf |
| 3 | `backend-engineering` | `implementer`, `reviewer`, `debugger` | 11 stacks (Node/Express, Python, Next.js server, Go, Java, C++, Django, Rails, Rust, .NET, Laravel), auth, error handling, caching & performance |
| 4 | `api-engineering` | `architect`, `implementer`, `reviewer`, `security-auditor` | Contracts & versioning (REST/OpenAPI), GraphQL, rate limiting |
| 5 | `database-engineering` | `architect`, `implementer`, `reviewer`, `debugger` | PostgreSQL, MySQL, MongoDB, Redis, SQLite stacks; schema, migrations, queries & indexing |
| 6 | `testing-engineering` | `tester`, `implementer`, `reviewer` | Strategy & TDD, test authoring (unit/integration, doubles), E2E/Playwright |
| 7 | `code-review` | `reviewer` | Review checklist, severity, evidence |
| 8 | `debugging` | `debugger` | Reproduction, isolation, root-cause proof |
| 9 | `security-engineering` | `security-auditor`, `architect`, `reviewer` | OWASP, auth, data security, secrets, infra, CI/CD |
| 10 | `git-version-control` | `implementer`, `debugger` | Branching, commits, history, GitHub CLI |
| 11 | `devops-deployment` | `implementer`, `security-auditor`, `debugger` | Containers, CI/CD, releases, rollbacks, monitoring |
| 12 | `technical-documentation` | `implementer`, `architect` | README, CHANGELOG, specs, API docs |
| 13 | `project-ops` | `lead` | Onboarding, playbooks, tasks, memory |
| 14 | `docx-documents` | `implementer`, `architect` | Word document creation, editing, conversion |
| 15 | `pdf-documents` | `implementer`, `architect` | PDF extraction, merging, forms, creation |
| 16 | `pptx-presentations` | `implementer`, `architect` | PowerPoint deck creation, templating |
| 17 | `xlsx-spreadsheets` | `implementer`, `architect` | Spreadsheet creation, cleaning, charting |
| 18 | `doc-coauthoring` | `architect`, `implementer` | Collaborative drafting, refinement, reader testing |
| 19 | `frontend-design` | `implementer` | Visual direction, typography, color palettes |
| 20 | `webapp-testing` | `tester`, `implementer` | Server lifecycle, DOM reconnaissance |
| 21 | `theme-factory` | `implementer` | Curated color palettes and font pairings |
| 22 | `canvas-design` | `implementer` | Posters, flyers, covers, static compositions |
| 23 | `web-artifacts-builder` | `implementer` | Single-file interactive HTML artifacts |
| 24 | `mcp-builder` | `implementer` | MCP servers (Python/Node), evaluation |
| 25 | `skill-creator` | `implementer` | Skill authoring, evals, benchmarking |
| 26 | `algorithmic-art` | `implementer` | p5.js generative art, seeded randomness |

Source of truth: `catalogue.yaml`. Skills and references are generated into `skill-source/`.

Each skill also carries a `group` — `Software Dev`, `Quality & Security`, `Delivery & Ops`, `Docs & Office`, or `Design & Creative` — a selectable unit for `sync.py --skills` (slug form: `software-dev`, …).

## Execution & Load Caps

| Environment | Subagents | Skills/Agent | References/Agent |
|---|---|---|---|
| **OpenCode** (local, 16GB+ VRAM) | Parallel independent/read-only; one writer/file | 1–2 (hard cap 3) | 2–4 (hard cap 4) |
| **Claude Code** (cloud) | 1 writer/file or unlimited non-code-writing specialists | 1–2 (hard cap 3) | 2–4 (hard cap 4) |
| **Antigravity** (cloud) | 1 writer/file or 2–3 non-code-writing specialists | 1–2 (hard cap 3) | 2–4 (hard cap 4) |

## Project Docs Onboarding (Serial Fill Order)

In `prototype` mode, fill only `README.md` and `docs/TASKS.md`. Otherwise fill during onboarding in this exact order (mark non-applicable docs `N/A — <reason>` in 1 line):

1. `docs/TECH-STACK.md` — Locked languages, frameworks, DB, versions. Flag missing `stack-*` refs.
2. `README.md` *(root)* — Overview, setup, verified install/dev/test/lint/build commands.
3. `docs/PRD.md` — Goals, non-goals, user flows, acceptance criteria.
4. `docs/ARCHITECTURE.md` + `docs/adr/` — Components, boundaries, data flow, ADRs.
5. `docs/DB.md` — Schema/entities, indexes, migration & rollback notes.
6. `docs/API-CONTRACTS.md` — Endpoints/events, payloads, error format, auth & rate limits.
7. `docs/DESIGN.md` — UI layout, color palette, typography, tokens, interaction states.
8. `docs/SECURITY.md` — Auth model, trust boundaries, data classification, security rules.
9. `docs/DEPLOYMENT.md` — Environments, CI/CD, release steps, rollback, healthchecks.
10. `docs/MEMORY.md` — Concise 1–2 line entries pointing to `docs/adr/XXXX-*.md`.
11. `docs/TASKS.md` — Module-wise task index seeded from initial backlog.

## Cross-Reference Rules

- **Standard format:** In `SKILL.md` Standards, use `` `skill-name/file.md` ``. The validator enforces this.
- **Same-skill refs:** If the file is in the same skill's `references/`, prefix with the skill name anyway: `` `architecture-planning`/`system-design-and-adrs.md` ``.
- **Bare skill names are not references:** `` `backend-engineering` `` alone is invalid — always include the file.
- **Broken links:** If a referenced file is missing, renamed, or moved, update the reference. The validator warns on `python scripts/validate.py --require-all`.
