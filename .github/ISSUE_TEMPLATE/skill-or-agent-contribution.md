---
name: Skill or agent contribution
about: Propose a new skill, agent, reference guide, or modify existing definitions
title: "Feat(skills): "
labels: "enhancement"
assignees: ""
---

## Contribution Type

- [ ] New skill
- [ ] New reference guide within an existing skill
- [ ] New agent
- [ ] Modification to existing skill/agent

## Source of Truth Changes

List all files you will edit in `agent-source/` or `catalogue.yaml`:

| File | Change |
|---|---|
| `catalogue.yaml` | |
| `agent-source/` | |
| `agent_map.yaml` | (if permissions/tools changed) |

## Files Produced

List the files this contribution adds or changes:

| File | How |
|---|---|
| `skill-source/` | authored, imported via `scripts/import_skill.py` |
| (project templates) | injected by `sync.py` |

## Validation Checklist

Before submitting, confirm all of the following:

- [ ] `skill-source/` files match `catalogue.yaml` (names, file lists, links)
- [ ] `python scripts/validate.py --require-all` reports 0 errors
- [ ] `python -m unittest tests.test_framework` passes
- [ ] New permissions have corresponding test cases in `tests/test_framework.py`
- [ ] Cross-references use `skill-name/file.md` format (not bare skill names)
- [ ] SKILL.md is within 30–100 lines; references target 70–130 lines (160 soft cap — split by topic)
- [ ] No TODO/TBD placeholders, no secrets, all relative links resolve

## Contribution Details

### Skill/Agent Purpose

What does this skill or agent do that RelayCrew doesn't already cover?

### Skill Boundaries (excludes)

What is explicitly out of scope? Name the owning skill/agent.

### References

List the reference guides this skill owns. What must each one cover?

## Additional Context

Add any other context, references to similar skills, or design rationale here.
