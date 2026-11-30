# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Dual Permission Profiles (`--mode autonomous` vs `--mode strict`)**: Added configurable permission mode in `sync.py`. `autonomous` mode allows routine in-repository shell commands and tests automatically while strictly gatekeeping non-reversible actions (push, publish, merge, rebase, clean, deploy, external directories) behind user approval prompts.
- **Enhanced Safe Execution Boundaries**: Expanded non-reversible action guardrails across `opencode.jsonc`, `settings.json`, and OpenCode permission sets for `pnpm publish`, `yarn publish`, `git reset`, and `git clean`.

## [0.1.0] - 2026-11-27

### Added

- **Multi-Agent Architecture**: 7 platform-neutral specialist agents (`orchestrator`, `architect`, `implementer`, `tester`, `reviewer`, `security-auditor`, `debugger`).
- **Complete Skill Suite**: 13 engineering skills covering 43 reference guides across Architecture, Software Engineering, Testing, Security, and Operations.
- **v2 Refactor Complete**: Consolidated 19 legacy skills → 13 focused skills, eliminated deprecated skill names, aligned all docs and tests to v2 taxonomy. Historical spec moved to `docs/adr/`.
- **Cross-Platform Compilation**: Native distribution support for **OpenCode V2**, **Claude Code**, and **Antigravity**.
- **Human-in-the-Loop Approval Gates**: Enforced verification on pushes, merges, deployments, migrations, secrets, and dependency updates.
- **Automation Tooling**: `sync.py` for project injection, `validate.py` for full structural verification, and `build_prompts.py` for reproducible prompt distribution.
- **Project Scaffolding**: Standardized templates for `AGENTS.md`, `CLAUDE.md`, `docs/` (`PRD.md`, `ARCHITECTURE.md`, `DB.md`, `DESIGN.md`, `MEMORY.md`, `TASKS.md`, `API-CONTRACTS.md`), and task files.
