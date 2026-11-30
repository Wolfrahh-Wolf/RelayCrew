# Assignment: `security-engineering`

- Group: Security Engineering
- Used by agents: security-auditor, architect, reviewer
- Purpose: Identify security risks and give actionable remediation.

## Frontmatter (copy exactly)

```yaml
---
name: security-engineering
description: "Use when threat modeling or auditing high-risk changes: OWASP, auth, API and data security, secrets, dependencies, infrastructure, or CI/CD."
---
```

## Out of scope (name the owner, do not teach it)

- Implementing sessions, tokens, and password hashing: load backend-engineering
- Building pipelines and containers: load devops-deployment

## References: exactly 5 files

| File | Must cover |
|---|---|
| `references/threat-model-and-owasp.md` | Threat modeling and OWASP risk categories. |
| `references/auth-api-data-security.md` | Auditing authentication, authorization, API, and data protection. |
| `references/secrets-and-deps.md` | Secrets handling and dependency risk. |
| `references/infra-and-cicd-security.md` | Infrastructure and CI/CD security. |
| `references/audit-reporting.md` | Audit report format and severity scale. |

## Deliver

Produce `skill-source/security-engineering/SKILL.md` and every reference above, 6 files in total, in the output format. Run the self-check before you answer.
