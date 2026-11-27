# Assignment: `devops-deployment`

- Group: Delivery & Project Operations
- Used by agents: implementer, security-auditor, debugger
- Purpose: Ship repeatably, observably and reversibly, with explicit user approval.

## Frontmatter (copy exactly)

```yaml
---
name: devops-deployment
description: "Use when containerising, configuring CI/CD, managing environments, deploying, releasing, rolling back or monitoring."
---
```

## Out of scope (name the owner, do not teach it)

- Security audit of infrastructure: security-engineering
- Commit conventions: git-version-control

## Research targets

- docker
- docker compose
- github actions
- docs of the hosting provider in use

## References: exactly 8 files

| File | Must cover |
|---|---|
| `references/docker.md` | Dockerfiles, multi-stage builds, caching, non-root, image size and scanning. |
| `references/docker-compose.md` | Services, health checks, volumes, networks, profiles, local versus production. |
| `references/ci-cd.md` | Pipelines, GitHub Actions, caching, permissions, secrets, gates. |
| `references/hosting.md` | Choosing and configuring static, container, platform and VM hosting. |
| `references/environment-management.md` | Configuration, environment variables, parity, secrets injection. |
| `references/release-management.md` | Semantic versioning, tags, release notes, pre-release checks, release workflow. |
| `references/rollback.md` | Strategies, database considerations, triggers, rehearsal, verification. |
| `references/monitoring.md` | Health checks, logs, metrics, traces, alerts, post-deploy verification. |

## Deliver

Produce `skill-source/devops-deployment/SKILL.md` and every reference above, 9 files in total, in the output format. Run the self-check before you answer.
