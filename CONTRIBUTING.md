# Contributing

## Setup

```bash
pip install -r requirements.txt
python scripts/validate.py
python -m unittest discover -s tests
```

## Where to change things

| Change | Edit | Then |
|---|---|---|
| Agent behaviour | `agent-source/<agent>.md` or `agent-source/shared/` | validate |
| Permissions, tools, descriptions | `agent_map.yaml` | validate, tests |
| Skill names, scope, references, assignment | `catalogue.yaml` | build prompts, update each affected agent's Skills table |
| Authoring brief | `prompts/common.md` | build prompts |
| Project rules and templates | `templates/project/` | build prompts |
| Skill content | `skill-source/` | validate |

Never edit generated files (`prompts/skills`, `prompts/dist`, or the agent files in a synced project).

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
