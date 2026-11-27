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
