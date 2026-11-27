# Assignment: `git-version-control`

- Group: Delivery & Project Operations
- Used by agents: implementer, debugger
- Purpose: Keep history clean and make every remote write deliberate and approved.

## Frontmatter (copy exactly)

```yaml
---
name: git-version-control
description: "Use for branching, commits, merges, rebases, pull requests and GitHub work through the gh CLI, including from PowerShell."
---
```

## Out of scope (name the owner, do not teach it)

- CI pipelines: devops-deployment
- Changelog writing: technical-documentation

## Research targets

- git
- GitHub CLI manual

## References: exactly 5 files

| File | Must cover |
|---|---|
| `references/branching.md` | Trunk-based and feature branching, naming, protection. |
| `references/conventional-commits.md` | Specification, types, scopes, breaking changes, examples. |
| `references/merge-rebase.md` | Choosing, conflict resolution, safe recovery, force-push rules. |
| `references/pull-requests.md` | Size, description template, review handling, merge strategy. |
| `references/github-cli.md` | gh commands for PRs, issues, runs and releases; read versus write commands; PowerShell quoting. |

## Deliver

Produce `skill-source/git-version-control/SKILL.md` and every reference above, 6 files in total, in the output format. Run the self-check before you answer.
