# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Dual Permission Profiles (`--mode autonomous` vs `--mode strict`)**: Added configurable permission mode in `sync.py`. `autonomous` mode allows routine in-repository shell commands and tests automatically while strictly gatekeeping non-reversible actions (push, publish, merge, rebase, clean, deploy, external directories) behind user approval prompts.
- **Enhanced Safe Execution Boundaries**: Expanded non-reversible action guardrails across `opencode.jsonc`, `settings.json`, and OpenCode permission sets for `pnpm publish`, `yarn publish`, `git reset`, and `git clean`.
- **Cross-Reference Integrity Validation**: `validate.py` checks all backticked cross-references in `SKILL.md` Standards sections. Supports two patterns: `skill-name/file.md` (single backtick block with slash) and `skill-name`/`file.md` (two separate backticks). Resolves references via three strategies: skill-local (`skill/references/file.md`), cross-skill (`SKILL_SOURCE/skill/file.md`), and warns if neither exists. Stale or missing references produce warnings.
- **Cross-Reference Rules Section in AGENTS.md**: New cross-reference rules covering standard format, same-skill refs, bare skill name prohibition, and broken link handling.
- **Contributor Cross-Reference Guidelines**: Documented in `CONTRIBUTING.md` — all cross-references in Standards must use `skill-name/file.md` format; file renames must use `git mv`; missing references require judgment with `Docs impact` note.
- **Missing Cross-Reference Fallback**: Added instruction in `templates/project/AGENTS.md` — if a cross-reference file is missing or renamed, proceed with judgment and note the broken link in `Docs impact`.

- **Stack-Specific Reference Guides**: 12 new `stack-*` references with catalogue entries and SKILL.md routing rows — Go, Django, Ruby on Rails, Rust, .NET, PHP/Laravel (backend-engineering); MySQL, Redis, SQLite (database-engineering); Angular, Svelte, Vue (frontend-engineering). Reference count 64 -> 76.
- **Dangerous-Command Drift Guard**: New test pins the push/publish/deploy ask-list across `agent_map.yaml` (`shell_autonomous`), `templates/project/opencode.jsonc`, and `templates/project/.claude/settings.json` — the three hand-maintained copies must stay equal.
- **MCP Server Drift Guard**: New test pins the MCP server sets, remote URLs, and Playwright launch command across `opencode.jsonc`, `.mcp.json`, and `.agents/mcp_config.json` (the opencode-only `github` server is exempt by design).
- **Office Schema Identity Guard**: New test hashes all files in the three `scripts/office/` trees (`docx-documents`, `pptx-presentations`, `xlsx-spreadsheets`) and fails on any per-file divergence, making the deferred `vendor/` dedup safe (see `docs/TODO.md`).
- **Permission Pattern Caveat**: README notes that shell ask-lists are prefix/glob friction gates, not sandboxes, and documents the Claude Code `Bash` caveat for subagents holding shell.
- **Deterministic Gate Script + Risk Config (ADR-0003 D9/D17)**: Injected `scripts/gate.sh` computes the stage-2 lane at diff time with zero model tokens — it writes `.agents/run/<id>/diff.patch` and emits the one-line `gate:` report (file count, line count, tests-in-diff, risk paths, lane suggestion, E2E trigger). Fails loud on missing input (`gate: ERROR`, non-zero exit — never a silent lane); anomalies raise one lane. Lane thresholds (`≤3 files / ≤150 lines`) are named constants in the script only, never in prose, and the tests-in-diff + risk-path signals are the anti-gaming co-signals. The user-editable `risk.yaml` template at the project root carries risk paths (boundary, sensitive, migration, protected), user-facing E2E surfaces, and stage-1 keyword hints — machine config, never parsed by the model. Functional tests run the real script in a throwaway git repo; `validate.py` pins the required `risk.yaml` sections; `sync.py` ships both files via the existing template manifest.

### Changed

- **Orchestrator Renamed To Lead With Solo-Lane Permissions (ADR-0003 D1/D2)**: The `orchestrator` agent is now `lead` and is the platform's default main-session agent (OpenCode `default_agent`, Claude Code main session, Antigravity `mainAgent`). The lead is no longer zero-shell: it gains `readonly_inspect`, `test_run`, and commit mechanics (`git add/commit/branch/checkout/switch`) so it can run its own Verify/Commit steps in the solo lane, plus source-edit rights for triaged solo diffs. Hard floors stay: `docs/SECURITY.md`, `docs/TECH-STACK.md`, and `docs/adr/` remain denied (the lead must not gate its own work), approval-gate paths remain `ask`, no general shell, and `env_guard` stays the final permission set. Prompt-level rules in `lead.md` forbid source edits outside a triaged solo task.
- **Implementer Body Shrinks To A Team-Lane Delta (ADR-0003 D4/D5/D15)**: `implementer.md` no longer restates a full pipeline — it runs the shared Explore → Plan → Code → Verify → Commit flow per slice and adds only implementer-specific rules: slice discipline, one-writer-per-file, disjoint paths in parallel mode, commit + self-verify rules (per-commit gate), and code guardrails. Known-cause bugs route straight to the implementer; the debugger takes over only on failed repro or one failed fix attempt.
- **Handoff Contract: Pointers, Not Payload (ADR-0003 D8)**: Delegation briefs are capped at ≤100 tokens with templated fields (`task`, `ac` verbatim, `diff` patch path, `gate` line, `own` paths, `api` signatures; no `Skills:` line) and reports at ≤150 tokens. Judges and verifiers return `pass | fail` + one line per `critical`/`high` finding. Quality rules are non-negotiable: judges never receive the author's summary (diff + criteria only), review the frozen base SHA, fix rounds resume the same session on a merged brief, and each cause is capped at 2 cycles before escalation.
- **All SKILL.md Standards Standardized**: Cross-references updated to `skill-name/file.md` format across 8 skill files (`architecture-planning`, `backend-engineering`, `debugging`, `devops-deployment`, `frontend-engineering`, `project-ops`, `technical-documentation`, `testing-engineering`).
- **validate.py section() Fixed**: Regex corrected to properly capture content between headings — added newline after heading pattern and strips trailing `## ` consumed by lookahead.
- **Branch Renamed**: `refact/fix` → `fix/cross-ref` to resolve git ref conflict (`refs/heads/refact` exists on remote).

- **Permission Rationale Documented**: `agent_map.yaml` now explains why tester edit rules enumerate per-ecosystem test-path patterns (OpenCode `*` spans `/` and matching is substring-based, so a broadened `*test/*` would also allow `latest/...`) and why `readonly_inspect` keeps its cross-platform shell allow-list.
- **Inspection Tool Preference**: The shared safety block (included by every agent) now directs agents to prefer built-in read/search/list tools over shell for inspection, reserving shell for commands with no tool equivalent. Wording is platform-neutral (Claude Code has no `list` tool).
- **CLAUDE.md Coordinator Clarification**: The Claude template states the main session assumes the orchestrator role (triage, gates, zero shell), since the claude build ships no orchestrator agent.
- **Office Schema Dedup**: `vendor/office/` is now the single committed copy of the office schemas (39 XSDs + validators + helpers, 50 files, ~1.1 MB); `sync.py` fans it out into each installed office skill's `scripts/office/` for every target where office skills install, and the fanned-out files stay in `relaycrew-manifest.json` so conflict/`--force` detection keeps working. Skill-specific scripts stay in their skill (`accept_changes.py`, `comment.py`, `merge_runs.py`, `add_slide.py`, `thumbnail.py`, `clean.py`, `slide_text.py`, `apply_theme.js`, `recalc.py`). The identity guard now pins the vendor tree's aggregate hash and verifies the fanned-out trees after a real sync.
- **Task Template Split**: `templates/project/.agents/tasks/TEMPLATE.md` slims from 49 to 27 lines — every task no longer pays for failure/review/security/docs-sync sections that often do not apply. Core keeps title, status/class/risk, goal, constraints, assumptions, plan, files in scope, acceptance criteria, `Context summary` (unchanged — orchestrator resume rules reference it), evidence, open questions, handoff notes, and next step. Failure log, review-findings table, security audit, documentation sync, and decisions/approvals move to a sibling `TEMPLATE-DEBUG.md` ("append when applicable") that sync ships automatically.

### Fixed

- **Env-File Shell Leak Closed (ADR-0003 H1)**: new `env_guard` permission set denies shell commands referencing any `.env*` file — the base set's read-tool `ask` was bypassable through `readonly_inspect`'s `cat`/`Get-Content`/`grep`/`rg` allows. `env_guard` is pinned as the final set of every agent (last-match-wins), with tests for all agents in both permission modes. Fail-closed by design (`.env.example` stays readable via the read tool); prompt safety rules remain the backstop for exotic forms no command pattern can catch.
- **Judges Stay Read-Only (ADR-0003 H2)**: `reviewer` and `security-auditor` lose their shell grants on every platform — `shell_ask_readonly` dropped (OpenCode; non-inspection shell now denies instead of asking), `Bash` dropped (Claude Code), `run_command` dropped (Antigravity). Judges receive diff + criteria and inspect through read-only tools only. Pinned by a new test.

- **Dead `build_prompts` Steps Removed**: CI and pre-commit no longer run the deleted `scripts/build_prompts.py`; contributor docs (CONTRIBUTING, issue/PR templates, `catalogue.yaml` header, `skill-source/README.md`) no longer reference the removed `prompts/` system. Skill content is authored against `catalogue.yaml` and imported via `scripts/import_skill.py`.
- **Reference Line Caps Are Soft Guidance**: `validate.py` no longer errors above 1000 lines or warns above 400 for references (the under-20-line depth warning stays); `SKILL.md` keeps its enforced 100-line cap. `AGENTS.md` and `docs/ARCHITECTURE.md` describe 160 lines as a soft authoring target.
- **Orchestrator Report Format Aligned**: `agent-source/orchestrator.md` includes the shared `report-format` block (`Done | Blocked | Failed` + `Evidence:`) instead of a divergent inline copy (`Partial` + `Verified:`).
- **Template Test Counts Fixed**: issue/PR templates claimed 17 tests; the suite has 18. Hardcoded counts removed to prevent drift.
- **Redundant Tester Edit Rules Removed**: `tests/probes/*` and `*/tests/probes/*` were already covered by `tests/*` / `*/tests/*` (`*` spans `/`); dropped with no behavior change.
- **Debugger Probe Writes On Claude/Antigravity**: debugger now carries `Write`/`Edit` (Claude) and `write_to_file`/`replace_file_content` (Antigravity) — probe scripts in `.agents/tmp/` need file-write tools because the shared safety block forbids shell file creation. OpenCode edit rules still enforce the `.agents/tmp` scope.

## [0.1.0] - 2026-11-27

### Added

- **Multi-Agent Architecture**: 7 platform-neutral specialist agents (`orchestrator`, `architect`, `implementer`, `tester`, `reviewer`, `security-auditor`, `debugger`).
- **Complete Skill Suite**: 13 engineering skills covering 43 reference guides across Architecture, Software Engineering, Testing, Security, and Operations.
- **v2 Refactor Complete**: Consolidated 19 legacy skills → 13 focused skills, eliminated deprecated skill names, aligned all docs and tests to v2 taxonomy. Historical spec moved to `docs/adr/`.
- **Cross-Platform Compilation**: Native distribution support for **OpenCode V2**, **Claude Code**, and **Antigravity**.
- **Human-in-the-Loop Approval Gates**: Enforced verification on pushes, merges, deployments, migrations, secrets, and dependency updates.
- **Automation Tooling**: `sync.py` for project injection, `validate.py` for full structural verification, and `build_prompts.py` for reproducible prompt distribution.
- **Project Scaffolding**: Standardized templates for `AGENTS.md`, `CLAUDE.md`, `docs/` (`PRD.md`, `ARCHITECTURE.md`, `DB.md`, `DESIGN.md`, `MEMORY.md`, `TASKS.md`, `API-CONTRACTS.md`), and task files.
