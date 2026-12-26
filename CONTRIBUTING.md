# Contributing

## Code of Conduct

By participating in this project, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md). Please report unacceptable behavior to the maintainers via [GitHub Issues](https://github.com/Wolfrahh-Wolf/RelayCrew/issues).

## Setup

```bash
pip install -r requirements.txt
python scripts/validate.py
python -m unittest discover -s tests
```

### Optional: Pre-commit hooks

Install pre-commit to auto-format and validate before every commit:

```bash
pip install pre-commit
pre-commit install
```

This installs hooks that run on every `git commit`:
- Remove trailing whitespace, ensure newline at EOF
- Validate YAML and JSON files
- Detect private keys and merge conflict markers
- Block large file additions (>1 MB)
- Prevent direct commits to `main`
- Format Python files with ruff
- Lint Python files with ruff (auto-fixes where possible)
- Run full RelayCrew validation (`validate.py --require-all`)

If you need to bypass the hooks (e.g., fixing a merge conflict), use `git commit --no-verify`.

## Where to change things

| Change | Edit | Then |
|---|---|---|
| Agent behaviour | `agent-source/<agent>.md` or `agent-source/shared/` | validate |
| Permissions, tools, descriptions | `agent_map.yaml` | validate, tests |
| Skill names, scope, references, assignment | `catalogue.yaml` | update `skill-source/` files and affected Skills tables, validate |
| Project rules and templates | `templates/project/` | validate, sync into a scratch project |
| Skill content | `skill-source/` (model-drafted, imported via `scripts/import_skill.py`) | validate |

Never edit files inside a synced target project — change the source here and re-run `scripts/sync.py`.

## Rules

- Agent definitions stay platform-neutral. Platform details belong in `agent_map.yaml`.
- One owner per topic. Do not teach the same thing in two skills.
- A new permission needs a test case in `tests/test_framework.py`.
- Skills need a human review for accuracy and licensing; passing the validator is not enough.
- Verify platform behaviour against current official documentation and link it in the pull request.
- Before a release: `python scripts/validate.py --require-all`.
- Commits follow Conventional Commits. Update `CHANGELOG.md`.
- **Cross-references:** In `SKILL.md` Standards, always use `` `skill-name/file.md` `` format (e.g., `` `backend-engineering`/`error-handling-and-resilience.md` ``). Never use bare filenames like `` `containers-and-envs.md` `` without the skill prefix.
- **File moves:** Use `git mv` for renames and moves. Never `rm` then `write` — git tracks renames and the validator catches broken links on the next run.
- **Missing references:** If a cross-reference file is missing or renamed, proceed with judgment and note the broken link in `Docs impact`. Never hallucinate content from a dead link.

## Reporting Issues

Use the appropriate issue template when opening a new issue:

| Template | Use when |
|---|---|
| [Bug report](https://github.com/Wolfrahh-Wolf/RelayCrew/issues/new?template=bug-report.md) | Validation fails, sync breaks, permissions don't work as expected |
| [Feature request](https://github.com/Wolfrahh-Wolf/RelayCrew/issues/new?template=feature-request.md) | New capability, skill, agent, or tooling suggestion |
| [Skill or agent contribution](https://github.com/Wolfrahh-Wolf/RelayCrew/issues/new?template=skill-or-agent-contribution.md) | Proposing a new skill, agent, or reference guide |

## Pull Requests

1. Open an issue first (unless trivial) so maintainers can provide feedback before work begins.
2. Use the [PR template](https://github.com/Wolfrahh-Wolf/RelayCrew/blob/main/.github/PULL_REQUEST_TEMPLATE.md) — it includes a mandatory validation checklist.
3. All CI checks must pass (`validate.yml` on Ubuntu and Windows).
4. PRs that modify permissions, agent capabilities, or tool bindings must include updated test cases in `tests/test_framework.py`.
