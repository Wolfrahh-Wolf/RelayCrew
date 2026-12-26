# RelayCrew: This Repo's Rules

You are contributing to the RelayCrew framework — a neutral multi-agent delivery spec compiled into OpenCode, Claude Code, and Antigravity configs.

## Repo layout

| Directory | Purpose |
|---|---|
| `agent-source/` | Neutral agent definitions (single source of truth for roles, workflows, boundaries) |
| `catalogue.yaml` | Skills taxonomy — IDs, agents, descriptions, references (single source of truth) |
| `skill-source/` | Generated skill files (`SKILL.md` + `references/*.md`) from `catalogue.yaml` — committed |
| `agent_map.yaml` | Platform frontmatter, tool bindings, permission sets per agent |
| `prompts/common.md` | Shared skill-authoring brief (source; regenerated prompts embed it) |
| `prompts/skills/` | Generated per-skill assignment — **gitignored**, run `build_prompts.py` to recreate |
| `prompts/dist/` | Generated paste-ready briefs — **gitignored**, run `build_prompts.py` to recreate |
| `scripts/` | `sync.py` (inject), `validate.py` (consistency), `build_prompts.py` (generate) |
| `tests/` | Automated test suite — permissions, rendering, validation |
| `templates/project/` | Scaffold files injected into target projects (`AGENTS.md`, `docs/`, etc.) |

## Three-tier source model

| Tier | File | Rule |
|---|---|---|
| **0** | `AGENTS.md` | Global rules (triage, handoff, quality gates, safety). Max 130 lines. |
| **1** | `agent-source/*.md` | Role-specific workflow, boundaries, escalation. No duplicated global rules. |
| **2** | `SKILL.md` | Router + non-negotiable domain guardrails. Target 45–75 lines, hard cap 100. |
| **3** | `references/*.md` | Delta-only knowledge (defaults, decision tables, traps). Target 70–130 lines, hard cap 160. |

**Delta-only:** Assume the model is a senior engineer. Never repeat a rule across tiers — link by section name.

## Skill taxonomy (26 skills — 13 core, 13 extras)

All skills live in `catalogue.yaml`. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full taxonomy table and agent assignments.

## Agent team

| Agent | Role |
|---|---|
| **orchestrator** | Control-plane: triage, serial delegation, task state, quality gates, docs sync. Zero shell. |
| **architect** | Requirements, system design, specs, ADRs, task breakdown. Read-only to source code. |
| **implementer** | Production code, delivery configs, README/CHANGELOG. Full code authoring. |
| **tester** | Independent verification — unit, integration, E2E, Playwright. |
| **reviewer** | Read-only quality, correctness, maintainability, perf, baseline security. |
| **security-auditor** | Read-only deep audit — auth, secrets, payments, migrations, infra, deps. |
| **debugger** | Read-only reproduction, isolation, root-cause proof. |

## How to work in this repo

1. **Edit the source, not the output.** `catalogue.yaml` and `agent-source/*.md` are the sources. `skill-source/` is committed; `prompts/skills/` and `prompts/dist/` are gitignored — regenerate with `python scripts/build_prompts.py`.
2. **Validate before committing.** Run all three gates (or install pre-commit hooks to automate):
   ```
   python scripts/build_prompts.py
   python scripts/validate.py --require-all
   python -m unittest tests/test_framework.py
   ```
3. **One commit per change.** Small, focused commits with Title Case conventional commit messages.
4. **Self-hosting.** The agents in this repo work on the framework itself. Orchestrator delegates to specialists who edit `agent-source/`, `catalogue.yaml`, `skill-source/`, or `scripts/`. When changing `prompts/common.md`, regenerate prompts before committing.

### Adding a skill

1. Add entry to `catalogue.yaml` under `skills:`.
2. Create `skill-source/<id>/SKILL.md` (router + guardrails) and `skill-source/<id>/references/*.md` (delta-only knowledge).
3. Run build + validate gates. Update `tests/test_framework.py` if agent references changed.
4. Update `README.md` skills table.

### Changing an agent

1. Edit `agent-source/<agent>.md`.
2. Update `agent_map.yaml` if tool bindings or permissions changed.
3. Update `catalogue.yaml` core skills if needed.
4. Regenerate and validate. Update `tests/test_framework.py` if permissions changed.

## Commit messages

```
Type(scope): Title Case Description
```

- **Type** — `Feat`, `Refactor`, `Fix`, `Docs`, `Style`, `Chore`
- **Scope** — area changed, lowercase (e.g. `agents`, `skills`, `orchestrator`)
- **Description** — Title Case, under 80 characters
- **Rules:** Title Case only in description, one-line commits, scope preferred.

## Safety

- Never edit `templates/project/AGENTS.md` directly — it's the injected template. Update `agent-source/` and regenerate.
- Commit messages must follow the convention. Automated in tests.
- Never push to `main` from here — use feature branches and PRs.
- Cross-reference rules are enforced by `validate.py` — all changes must pass `python scripts/validate.py --require-all` before committing.

## Cross-reference rules

- **Standard format:** In `SKILL.md` Standards, use `` `skill-name/file.md` `` (e.g., `` `backend-engineering`/`error-handling-and-resilience.md` ``). The validator enforces this.
- **Same-skill refs:** If the referenced file is in the same skill's `references/`, prefix with the skill name anyway: `` `architecture-planning`/`system-design-and-adrs.md` ``.
- **Bare skill names:** `` `backend-engineering` `` alone is **not** a cross-reference — always include the file.
- **Broken links:** If a referenced file is missing, renamed, or moved, update the reference. The validator warns on `python scripts/validate.py --require-all`.

## File moves

Use `git mv` for renames and moves. Never `rm` then `write` — git tracks renames and the validator catches broken links on the next run.

## Missing references

If a cross-reference file is missing or renamed, proceed with judgment and note the broken link in `Docs impact`. Never hallucinate content from a dead link.
