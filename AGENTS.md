# RelayCrew: This Repo's Rules

You are contributing to the RelayCrew framework — a neutral multi-agent delivery spec compiled into OpenCode, Claude Code, and Antigravity configs.

## Repo layout

| Directory | Purpose |
|---|---|
| `agent-source/` | Neutral agent definitions (single source of truth for roles, workflows, boundaries) |
| `catalogue.yaml` | Skills taxonomy — IDs, agents, descriptions, references (single source of truth for skills) |
| `skill-source/` | Generated skill files (`SKILL.md` + `references/*.md`) compiled from `catalogue.yaml` |
| `agent_map.yaml` | Platform frontmatter, tool bindings, permission sets for each agent |
| `prompts/` | Skill authoring briefs and prompt definitions generated from `catalogue.yaml` |
| `scripts/` | `sync.py` (inject into target projects), `validate.py` (consistency checks), `build_prompts.py` (generate prompts) |
| `tests/` | Automated test suite — permissions, rendering, validation |
| `templates/project/` | Scaffold files injected into target projects (`AGENTS.md`, `docs/`, etc.) |
| `docs/REFACTOR-SPEC.md` | Locked spec for Tier 0–3 architecture, skill taxonomy, and onboarding order |

## Three-tier source model

| Tier | File | Rule |
|---|---|---|
| **0** | `AGENTS.md` | Global rules (triage, handoff, research, quality gates, docs sync, safety). Max 130 lines. |
| **1** | `agent-source/*.md` | Role-specific workflow, boundaries, escalation. No duplicated global rules. |
| **2** | `SKILL.md` | Router + non-negotiable domain guardrails. Target 45–75 lines, hard cap 100. |
| **3** | `references/*.md` | Delta-only knowledge (opinionated defaults, decision tables, version-specific traps). Target 70–130 lines, hard cap 160. |

**Rules:** Delta-only content (assume model is a senior engineer). Never repeat a rule across tiers — link by section name. Split a reference only when it exceeds 160 lines or mixes two independent triggers.

## Skill taxonomy (13 skills)

All skills live in `catalogue.yaml`. The taxonomy is:

| # | Skill | Agents |
|---|---|---|
| 1 | `architecture-planning` | `architect` |
| 2 | `frontend-engineering` | `implementer`, `reviewer`, `debugger` |
| 3 | `backend-engineering` | `implementer`, `reviewer`, `debugger` |
| 4 | `api-engineering` | `architect`, `implementer`, `reviewer`, `security-auditor` |
| 5 | `database-engineering` | `architect`, `implementer`, `reviewer`, `debugger` |
| 6 | `testing-engineering` | `tester`, `implementer`, `reviewer` |
| 7 | `code-review` | `reviewer` |
| 8 | `debugging` | `debugger` |
| 9 | `security-engineering` | `security-auditor`, `architect`, `reviewer` |
| 10 | `git-version-control` | `implementer`, `debugger` |
| 11 | `devops-deployment` | `implementer`, `security-auditor`, `debugger` |
| 12 | `technical-documentation` | `implementer`, `architect` |
| 13 | `project-ops` | `orchestrator` |

## Agent team (7 specialists + explore)

| Agent | Role |
|---|---|
| **orchestrator** | Control-plane: triage, serial delegation, task state, quality gates, docs sync. Zero shell. |
| **architect** | Requirements, system design, specs, ADRs, task breakdown. Read-only to source code. |
| **implementer** | Production code, delivery configs, README/CHANGELOG. Full code authoring. |
| **tester** | Independent verification — unit, integration, E2E, Playwright. |
| **reviewer** | Read-only quality, correctness, maintainability, perf, baseline security. |
| **security-auditor** | Read-only deep audit — auth, secrets, payments, migrations, infra, deps. |
| **debugger** | Read-only reproduction, isolation, root-cause proof. |

## Development workflow

When working on this repo:

1. **Edit the source, not the output.** `catalogue.yaml` and `agent-source/*.md` are the sources. `skill-source/` and `prompts/` are generated — regenerate them with the scripts.
2. **Validate before committing.** Run all three gates:
   ```
   python scripts/build_prompts.py
   python scripts/validate.py --require-all
   python -m unittest tests/test_framework.py
   ```
   All must pass before committing.
3. **One commit per change.** Small, focused commits with Title Case conventional commit messages (see below).
4. **Self-hosting.** The agents in this repo work on the framework itself. The orchestrator delegates to specialists who edit `agent-source/`, `catalogue.yaml`, `skill-source/`, `prompts/`, or `scripts/`.

## Adding a skill or reference

1. Add the skill entry to `catalogue.yaml` under `skills:`.
2. Create `skill-source/<id>/SKILL.md` (router + guardrails) and `skill-source/<id>/references/*.md` (delta-only knowledge).
3. Run the build + validate gates. Update `tests/test_framework.py` if any agent references changed.
4. Update `docs/REFACTOR-SPEC.md` §4 taxonomy table and README.md skills table.

## Changing an agent definition

1. Edit `agent-source/<agent>.md`.
2. Update `agent_map.yaml` if tool bindings or permissions changed.
3. Update `catalogue.yaml` core skills for the agent if needed.
4. Regenerate and validate. Update `tests/test_framework.py` if permissions changed.

## Commit messages

Conventional Commits with Title Case:

```
Type(scope): Title Case Description
```

- **Type** — `Feat`, `Refactor`, `Fix`, `Docs`, `Style`, `Chore`
- **Scope** — area changed, lowercase (e.g. `agents`, `skills`, `orchestrator`)
- **Description** — Title Case, under 80 characters when possible
- **Rules:** Title Case only in description, one-line commits, scope preferred.

## Safety for this repo

- Never edit `templates/project/AGENTS.md` directly — it's the injected template. Update `agent-source/` and regenerate.
- Commit messages must follow the convention. Automated in tests.
- Never push to `main` from here — use feature branches and PRs.
- `docs/REFACTOR-SPEC.md` is locked on the `refact` branch; changes require review.

## Cross-reference rules

- **Standard format:** In `SKILL.md` Standards section, use `` `skill-name/file.md` `` (e.g., `` `backend-engineering`/`error-handling-and-resilience.md` ``). The validator enforces this.
- **Same-skill refs:** If the referenced file is in the same skill's `references/` folder, prefix with the skill name anyway: `` `architecture-planning`/`system-design-and-adrs.md` ``.
- **Bare skill names:** `` `backend-engineering` `` alone is **not** a cross-reference — always include the file: `` `backend-engineering`/`error-handling-and-resilience.md` ``.
- **Broken links:** If a referenced file is missing, renamed, or moved, update the reference to the new path. The validator will warn on `python scripts/validate.py`.
