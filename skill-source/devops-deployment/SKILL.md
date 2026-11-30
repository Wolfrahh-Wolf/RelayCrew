---
name: devops-deployment
description: "Use when containerising, configuring environments or CI/CD, or handling deployments, releases, rollbacks, and monitoring."
---

# DevOps & Deployment

Ships changes through reproducible images, least-privilege pipelines, gated releases, rehearsed rollbacks, and symptom-based monitoring.

## When to use

- Writing or reviewing Dockerfiles, Compose files, environment/secret configuration, or hosting setup.
- Building or changing CI/CD workflows, deploy jobs, or release automation.
- Cutting a release: version bump, tag, pre-release gate, staging promotion.
- Planning rollback, health probes, alerts, or post-deploy verification.

## Do not use for

- Health-endpoint or logger handler code, graceful-shutdown code: load `backend-engineering`.
- Migration authoring and schema design: load `database-engineering`.
- Threat modeling, secret scanning, or infra/CI hardening audits: load `security-engineering`.
- Branching, commit conventions, Conventional Commits rules: load `git-version-control`.
- CHANGELOG/README prose and format: load `technical-documentation`.

## References

Open only what the task needs (1–2 typical, max 4). No `stack-*` ref applies. If the project uses Kubernetes, Terraform/Pulumi, GitLab CI, or another platform without coverage, flag it in `Docs impact` and `docs/TECH-STACK.md`.

| Read | When |
|---|---|
| [references/containers-and-envs.md](references/containers-and-envs.md) | Dockerfile, Compose, config and secret injection, environment parity, choosing or configuring a hosting target |
| [references/cicd-pipelines.md](references/cicd-pipelines.md) | GitHub Actions workflows, permissions, OIDC, action pinning, caching, gates, deploy jobs |
| [references/release-rollback-monitoring.md](references/release-rollback-monitoring.md) | Versioning and tags, rollout strategy, rollback and schema compatibility, probes, alerts, post-deploy checks |

## Standards

- Build one image per commit and deploy the same immutable digest to every environment; never `latest`, never rebuild per environment.
- Dockerfiles are multi-stage, pin the base by tag and digest, run as a numeric non-root user, use exec-form `CMD`, and keep secrets out of `ARG`, `ENV`, and layers.
- Configuration comes from env vars or a platform secret store; `.env.example` lists every variable, `.env` is git-ignored, names match across environments, and the app validates config at startup.
- Compose files omit `version:`, define healthchecks with `service_healthy`, use named volumes, and never publish DB ports in the base file; never run `down -v` on a shared environment.
- Workflows set `permissions: {}` with per-job grants, pin third-party actions to full SHAs, keep untrusted `${{ }}` values out of `run:`, and use OIDC and environment-scoped secrets instead of static cloud keys.
- Image scan gates the push on fixed CRITICAL/HIGH findings; exceptions are time-boxed with a tracking issue.
- Production deploys go through a protected environment, deploy by digest, and end with a smoke test.
- Releases follow SemVer from the manifest version, use an annotated `vX.Y.Z` tag that matches it, and never move or delete a published tag; fix forward with a PATCH.
- Every release has a rehearsed rollback: previous digests retained, N and N-1 both compatible with the live schema, and thresholds recorded in `docs/DEPLOYMENT.md`.
- Liveness probes do no I/O; readiness probes are shallow and never fan out to other services.
- Alert on symptoms (5xx rate, latency SLO, readiness) with a runbook link; keep metric labels low-cardinality and logs free of secrets and PII.
- Container hosting runs at least 2 replicas with CPU/memory limits, HTTPS with HSTS, and a billing alert; VMs are managed through IaC, not SSH edits.

## Verification

- [ ] `docker build` succeeds, the image runs as non-root (`docker run --rm <image> id`), and the scan passes.
- [ ] `docker compose config --quiet` exits 0 and `docker compose up --wait` reaches healthy.
- [ ] `actionlint` passes and no third-party action is unpinned.
- [ ] The deploy references an immutable digest or tag, and the smoke test ran against the target.
- [ ] Rollback steps are written, the previous image is still pullable, and thresholds are recorded.
- [ ] `Docs impact` names `docs/DEPLOYMENT.md`, `README.md` commands, `CHANGELOG.md`, and any missing platform coverage.
