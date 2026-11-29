# RelayCrew Skill Authoring Brief (v2 — Delta-Only Spec)

You are writing **one skill** for RelayCrew. Follow this spec strictly so skills stay minimal, non-redundant, and effective across **OpenCode**, **Claude Code**, and **Antigravity**.

## 1. Core Principles

1. **Delta-only knowledge:** Assume the agent is a senior engineer. Do **not** teach basic language syntax, textbook SOLID/OOP, or standard HTTP verbs. Teach only opinionated defaults, decision tables, version-specific traps, and anti-footguns.
2. **Single source of truth:** Global rules (triage, handoff, report format, `context7`/`gh_grep` policy, approvals, docs sync, safety) live in `AGENTS.md`. Never repeat them in `SKILL.md` or `references/`.
3. **Platform-neutral:** Never name platform-specific tool names (`view_file`, `Bash`, etc.); say "search the code", "run the command".
4. **Splitting rule:** Split a reference *only* when it exceeds **160 lines** or mixes **two independent task triggers** where loading one drags in unused noise. Every split file must be self-contained with zero overlapping rules.
5. **Version & safety discipline:** Check current versions via `context7` / `gh_grep` / official docs; mark unconfirmed claims `(unverified)`. Never include real secrets, tokens, PII, or internal hostnames (`<API_TOKEN>` only).

---

## 2. `SKILL.md` Template

- **Target:** **45–75 lines** (~2.0–3.5 KB) · **Hard cap:** **100 lines** (~4.5 KB).
- Use **exactly** these level-two headings in this order:

~~~~markdown
---
name: <copy from assignment>
description: "<copy from assignment, character for character>"
---

# <Skill Title>

<1–2 sentences: what this skill achieves.>

## When to use

- <concrete triggers>

## Do not use for

- <topic>: load `<owning-skill>`.

## References

Open only what the task needs (1 `stack-*` ref + 1–3 task refs, max 4 total).

| Read | When |
|---|---|
| [references/<name>.md](references/<name>.md) | <exact task signal> |

## Standards

- <8–12 non-negotiable, testable domain rules. No AGENTS.md duplicates.>

## Verification

- [ ] <4–7 concrete yes/no checks or commands.>
~~~~

*(Optional: add a 1–2 line `Research:` note inside `## Standards` only if specific `context7`/`gh_grep` queries are critical for this skill.)*

---

## 3. `references/*.md` Template

- **Target:** **70–130 lines** (~3.5–6.5 KB) · **Hard cap:** **160 lines** (~8 KB).
- **Do NOT include** `## Contents`, `## Sources`, `## Verify with context7 and gh_grep`, or redundant `## Common mistakes` / `## Checklist` sections that just restate `## Guidance`.
- Start with `# <Reference Title>` and 1 sentence stating scope + assumed versions. Use flexible, high-signal headings such as:
  - `## Rules & Decisions` (decision tables, thresholds, opinionated defaults)
  - `## Patterns & Pitfalls` (non-obvious traps with minimal bad → good code)
  - `## Checks` (only if extra reference-specific verification is needed beyond `SKILL.md`)

---

## 4. Ownership Map

Each topic has one home. If your text touches another skill's topic, write one line naming that skill and stop.

| Skill | References it owns |
|---|---|
| `requirements-engineering` | requirement-elicitation, functional-nonfunctional-requirements, acceptance-criteria |
| `product-technical-planning` | prd, user-stories, task-breakdown, estimation |
| `system-architecture` | architecture-patterns, system-design, scalability, design-patterns, adr |
| `technical-research` | technology-evaluation, documentation-research, feasibility-analysis, source-evaluation, context7, gh-grep |
| `frontend-engineering` | react, nextjs, state-management, accessibility, frontend-performance, ui-ux |
| `backend-engineering` | nodejs, express, python-backend, authentication, authorization, error-handling, caching, backend-performance |
| `database-engineering` | relational-design, sql, postgresql, mongodb, orms, indexing, query-optimization, transactions, migrations |
| `languages-clean-code` | javascript, typescript, python, java, cpp, solid, refactoring, dependency-management |
| `api-engineering` | rest, graphql, api-contracts, openapi, versioning, validation, rate-limiting |
| `testing-strategy` | test-pyramid, unit-testing, integration-testing, e2e-testing, playwright, regression-testing, test-coverage |
| `test-driven-development` | red-green-refactor, tdd-workflow, test-design, mocking-fixtures |
| `code-review` | correctness, maintainability, performance-review, architecture-review, review-checklist |
| `debugging` | bug-reproduction, fault-isolation, logging-tracing, root-cause-analysis, regression-prevention |
| `security-engineering` | threat-modelling, owasp-top-10, application-security, api-security, authentication-security, authorization-security, data-protection, secrets-management, dependency-security, infrastructure-security, audit-reporting |
| `git-version-control` | branching, conventional-commits, merge-rebase, pull-requests, github-cli |
| `devops-deployment` | docker, docker-compose, ci-cd, hosting, environment-management, release-management, rollback, monitoring |
| `technical-documentation` | readme, api-documentation, architecture-documentation, changelog, docs-sync |
| `sdlc-workflows` | feature-development, bug-fixing, project-onboarding, codebase-refactoring |
| `project-memory` | memory-management, task-tracking |

---

## 5. Output Format & Self-Check

Deliver `skill-source/<skill>/SKILL.md` and `skill-source/<skill>/references/*.md` (only the assigned files). Before finishing, verify:
- [ ] `SKILL.md` is ≤ 100 lines (target 45–75) with exact frontmatter and required headings.
- [ ] Every reference is ≤ 160 lines (target 70–130), self-contained, and delta-only.
- [ ] Zero `AGENTS.md` or cross-file rule duplication.
- [ ] All relative links resolve; no secrets or `TODO`/`TBD` placeholders.

---

# Assignment: `security-engineering`

- Group: Security Engineering
- Used by agents: security-auditor, architect, reviewer
- Purpose: Identify and evidence exploitable risk and give actionable, defensive remediation.

## Frontmatter (copy exactly)

```yaml
---
name: security-engineering
description: "Use when threat modelling or auditing security: OWASP, authentication, authorization, APIs, data protection, secrets, dependencies and infrastructure."
---
```

## Out of scope (name the owner, do not teach it)

- Implementing auth features: backend-engineering
- General code review: code-review

## Safety limit

Defensive content only. No exploit code, attack payload collections or steps for attacking systems the user does not own.

## Research targets

- OWASP Top 10 current edition
- OWASP ASVS
- OWASP API Security Top 10
- Cheat sheets for the project stack

## References: exactly 11 files

| File | Must cover |
|---|---|
| `references/threat-modelling.md` | Data flows, trust boundaries, STRIDE, ranking, mitigations. |
| `references/owasp-top-10.md` | Current edition: each category with detection questions and defences. |
| `references/application-security.md` | Input handling, output encoding, injection, CSRF, SSRF, file upload, secure defaults. |
| `references/api-security.md` | Object and function level authorization, mass assignment, resource limits, inventory. |
| `references/authentication-security.md` | Audit checks for passwords, MFA, sessions, tokens, recovery flows. |
| `references/authorization-security.md` | Audit checks for access control, privilege escalation, tenancy isolation. |
| `references/data-protection.md` | Classification, encryption in transit and at rest, minimisation, retention, logging. |
| `references/secrets-management.md` | Storage, rotation, scanning, response to exposure. |
| `references/dependency-security.md` | Auditing tools, advisories, reachability, supply chain, pinning, provenance. |
| `references/infrastructure-security.md` | Containers, CI/CD permissions, network exposure, cloud configuration, least privilege. |
| `references/audit-reporting.md` | Scope, severity scale (critical, high, medium, low), evidence, finding and report templates. |

## Deliver

Produce `skill-source/security-engineering/SKILL.md` and every reference above, 12 files in total, in the output format. Run the self-check before you answer.
