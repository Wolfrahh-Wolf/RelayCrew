# RelayCrew: Multi-Agent Software Delivery Framework for AI Coding Tools

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/)
[![Multi-Agent: 7 Specialists](https://img.shields.io/badge/Agents-7%20Specialists-purple.svg)](#team)
[![Skills: 26](https://img.shields.io/badge/Skills-26%20%7C%2074%20References-orange.svg)](#skills)
[![Platforms: OpenCode | Claude Code | Antigravity](https://img.shields.io/badge/Platforms-OpenCode%20%7C%20Claude%20Code%20%7C%20Antigravity-teal.svg)](#platform-support)

**RelayCrew** is a production-grade, platform-neutral multi-agent software engineering framework. Instead of asking one generalist LLM to architect, implement, review, test, and approve its own code, RelayCrew coordinates a **7-agent software delivery team** using baton-pass handoffs, mandatory approval gates, quality gates, and inline documentation sync.

The framework compiles from one neutral source of truth into native configurations for **OpenCode V2**, **Claude Code**, and **Antigravity**.

---

## Why RelayCrew?

Single-agent AI coding tools frequently hallucinate, introduce undetected security flaws, or regress existing features when working on medium-to-large codebases. RelayCrew applies software engineering discipline:

- **True Separation of Concerns:** 7 distinct agent roles. The agent writing code never reviews or audits its own code.
- **26 Engineering Skills & 74 References:** Pre-built, version-checked guidelines covering system architecture, TDD, security auditing, database indexing, API contracts, and delivery operations.
- **Evidence-Based Quality Gates:** Tasks only close when tests pass and verifiable command evidence is recorded.
- **Cross-Platform Interoperability:** Build your agent team once and run it across OpenCode, Claude Code, and Antigravity without vendor lock-in.
- **Human-in-the-Loop Safety:** Approval gates guard deployments, releases, history rewrites, database migrations, secrets, and dependency additions. Push/merge: prompts in `strict` mode; allowed in `autonomous` (agent workflow rules still ask first).

---

## Team

| Agent | Responsibility | Writes | Tool Permissions |
|---|---|---|---|
| **lead** | Triages requests, does small work itself, dispatches specialists, tracks status, enforces quality gates | Task files, `docs/TASKS.md`, `docs/MEMORY.md`, source (solo lane only) | Triage + scoped shell |
| **architect** | Requirements elicitation, system architecture, data models, API contracts, ADRs | Spec docs (`docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/DB.md`, `docs/API-CONTRACTS.md`), ADRs | Read-only to source code |
| **implementer** | Feature code, bug fixes with known cause, refactoring, delivery configs | Application source, README, CHANGELOG | Full code authoring |
| **tester** | Independent verification, automated unit/integration/E2E test suites, Playwright | Test files (`tests/*`, `e2e/*`, `*.spec.*`) | Tests & browser sandbox |
| **reviewer** | Quality, maintainability, architectural fit, and baseline security inspection | *Nothing (Read-only)* | Read-only code inspection |
| **security-auditor** | Deep audit of high-risk changes (auth, secrets, migrations, data flows, crypto) | *Nothing (Read-only)* | Read-only security audit |
| **debugger** | Root-cause analysis, bug reproduction, and isolation without editing source | *Nothing (Read-only)* | Diagnostic logs & reproduction |

> **Note for Claude Code and Antigravity:** The main interactive session acts as the `lead` following `AGENTS.md` — it does small scoped work itself and delegates the rest to specialist subagents. In OpenCode, `lead` is the default primary agent.

---

## Workflow & Baton Handoffs

```
User Request
     │
     ▼
[ Triage & Classification ]
     │
     ├───────────────┬────────────────────────────────┐
     ▼               ▼                                ▼
 (Trivial)       (Standard)                       (Complex)
     │               │                                │
     │               ▼                                ▼
     │         Explore (if needed)            Explore (Codebase)
     │               │                                │
     │               ▼                                ▼
     │         Architect (Plan) ◄──────────────► Architect (Plan)
     │               │                                │
     │               └─────► [ Human Plan Review ] ◄──┘
     │                                    │
     ▼                                    ▼
Implementer (Code + Docs, Commits) ◄──────┘
     │
     ▼ (Standard & Complex)
Tester (Independent Tests) ──► Reviewer (Quality) ──► Security-Auditor (If High-Risk)
     ▲                                                         │
     └────────────── Findings Loop (max 2 cycles → Escalate) ──┘
                                   │
                                   ▼
                        [ Push & Prompt: PR or Merge ]
```

- **Modes:** `prototype | standard | production` (default `standard`) gate onboarding depth, plan review, and audits.
- **Parallel Dispatch:** Independent or read-only subagents run in parallel; one writer per file.
- **4-Line Briefs & Reports:** Delegation briefs are `Goal:` / `Files & context:` / `Constraints:` / `Done when:`; specialist reports are `Status:` / `Changes:` / `Evidence:` / `Open:` (omit empty).
- **Scoped E2E:** Playwright runs only for the changed module's user-facing flow — 1 clean run in `prototype`/`standard`, 3 consecutive runs in `production`.
- **verify:dev:** Injected projects get a starter `scripts/verify-dev.sh`; local verification uses the project's `verify:dev` script.
- **Task Files:** `.agents/tasks/<slug>.md` only for `Complex` or multi-agent `Standard` work; `prototype` skips them unless asked.
- **Documentation Sync:** Docs ride along with the implementation commit (post-implementation only).
- **Research Rules:** Query `context7` / `gh_grep` only when an API is post-cutoff, version-sensitive, or uncertain; skip for stable stdlibs and internal code.

---

## Quick Start: Inject RelayCrew into Any Project

### Prerequisites
- Python 3.10+
- Git

### Installation
Clone RelayCrew and install its validation dependencies:
```bash
git clone https://github.com/Wolfrahh-Wolf/RelayCrew.git
cd RelayCrew
pip install -r requirements.txt
```

### Injecting RelayCrew into Any Target Project
Run `scripts/sync.py` targeting your project directory:

```bash
# 1. Preview changes (dry-run, writes nothing)
python scripts/sync.py path/to/your-project --check

# 2. Inject RelayCrew into the project
python scripts/sync.py path/to/your-project
```

### `sync.py` Options

| Flag | Description | Example |
|---|---|---|
| *(positional)* `project` | Path to the target project directory | `python scripts/sync.py ../my-web-app` |
| `--check` | Dry-run mode: inspect which files would be created without making changes | `python scripts/sync.py ../my-web-app --check` |
| `--targets` | Comma-separated target platforms (`opencode`, `claude`, `antigravity`). Defaults to `opencode`. | `python scripts/sync.py ../my-web-app --targets claude,antigravity` |
| `--skills` | Skill selection: `core` (default; 13 core skills), `extras` (13 extras), `all`, a group (`software-dev`, `quality-security`, `delivery-ops`, `docs-office`, `design-creative`), or comma-separated skill IDs | `python scripts/sync.py ../my-web-app --skills software-dev,quality-security` |
| `--mode` | Permission profile: `autonomous` (default; auto-allows routine in-repo shell/tests incl. push/merge, asks on history rewrites, publish, deploy/CI, external actions) or `strict` (asks on all shell commands outside static whitelist). | `python scripts/sync.py ../my-web-app --mode autonomous` |
| `--force` | Overwrite generated files that were modified by hand | `python scripts/sync.py ../my-web-app --force` |
| `--no-templates` | Install agents and skills only; skip scaffold templates in `docs/` | `python scripts/sync.py ../my-web-app --no-templates` |
| `--diff-templates` | Print unified diffs for existing rule files that differ from templates (drift check) | `python scripts/sync.py ../my-web-app --diff-templates` |

> **Safety Guarantee:** `sync.py` tracks installed files via `.agents/relaycrew-manifest.json`. It will **never** overwrite your existing source code or modified files without the explicit `--force` flag.

---

## Onboarding a Project

Once injected:
1. Open your project in your preferred tool (**OpenCode**, **Claude Code**, or **Antigravity**).
2. Prompt the lead:
   > *"Please onboard this repository and fill in the placeholders in `AGENTS.md`."*
3. The agents will inspect your stack, package files, and test commands to bootstrap `docs/` and lock in project-specific conventions.

---

## Skills

RelayCrew includes **26 skills** with **74 references** located in `skill-source/`:

| Group | Skills |
|---|---|
| **Software Dev** | `architecture-planning`, `frontend-engineering`, `backend-engineering`, `api-engineering`, `database-engineering`, `web-artifacts-builder`, `mcp-builder` |
| **Quality & Security** | `testing-engineering`, `code-review`, `debugging`, `security-engineering`, `webapp-testing` |
| **Delivery & Ops** | `git-version-control`, `devops-deployment`, `project-ops`, `skill-creator` |
| **Docs & Office** | `technical-documentation`, `doc-coauthoring`, `docx-documents`, `pdf-documents`, `pptx-presentations`, `xlsx-spreadsheets` |
| **Design & Creative** | `frontend-design`, `theme-factory`, `canvas-design`, `algorithmic-art` |

Each group is a selectable unit — `--skills software-dev,quality-security` installs just those two groups. Group display names also work verbatim as tokens.

All skills strictly conform to the RelayCrew skill specification and pass automated validation via `python scripts/validate.py --require-all`.

## Prompt Engineering Skill

To turn rough, informal user requests into structured RelayCrew prompts, RelayCrew ships a **standalone prompt-engineering skill** at `templates/project/docs/relaycrew-prompt-engineering/SKILL.md` (injected into target projects' `docs/` via `sync.py`). It accepts messy input — typos, mixed languages, bundled outcomes — and produces one clean, field-structured prompt per outcome that the lead can triage without guessing. It never invents facts (it asks when blocked), keeps conditional approvals attached to their task, and ends every emitted prompt with a Clarification rule.

---

## Platform Support

| Platform | Generated Assets | Permissions & Isolation |
|---|---|---|
| **OpenCode V2** | `.opencode/agents/`, `opencode.jsonc` | Granular action- and path-level sandboxes (subagent mode). |
| **Claude Code** | `.claude/agents/`, `.claude/skills/`, `.mcp.json` | Native Claude subagents and skill directories. |
| **Antigravity** | `.agents/agents/`, `.agents/skills/`, `.agents/mcp_config.json` | Agent definitions limit tool types, not paths — no path-level sandbox (see [Security](SECURITY.md)). |

> **Note — how the permission rules actually hold:**
> - Shell ask-lists (`git push *`, `Bash(git push *)`, ...) are prefix/glob matches: friction gates, not sandboxes. Rephrased commands bypass them (e.g. `git -C . push` vs `git push *`).
> - Claude Code subagents holding `Bash` can modify files through the shell — the safety block and approval prompts are the guard there. OpenCode additionally enforces path-level edit rules per agent.

---

## Repository Structure

```
agent-source/         Neutral agent definitions (single source of truth)
agent_map.yaml        Platform frontmatter, tool bindings, and permission sets
catalogue.yaml        Skills, scopes, and reference ownership catalogue
skill-source/         Production-grade generated skills and reference guides
templates/project/    Project templates installed by sync.py (AGENTS.md, docs/, scripts/, etc.)
scripts/              Core tooling: sync.py, validate.py, import_skill.py
tests/                Automated test suite (permissions, rendering, sync, imports)
```

---

## Contributing

Contributions are welcome! Please check [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request. All contributors must abide by our [Code of Conduct](CODE_OF_CONDUCT.md). Make sure all CI checks pass:
```bash
python scripts/validate.py --require-all
python -m unittest tests/test_framework.py
```

## Security

Please review [SECURITY.md](SECURITY.md) before deploying RelayCrew on untrusted code or environments with live credentials.

## License

[MIT](LICENSE)
