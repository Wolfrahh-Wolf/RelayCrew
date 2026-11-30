---
name: project-ops
description: "Use when onboarding a project, running workflow playbooks, or managing task records and project memory."
---

# Project Ops

Keeps multi-agent delivery serial, resumable, and documented: onboarding order, playbook selection, task state, and project memory.

## When to use

- Onboarding a new or existing repo: filling `docs/` in the locked order and verifying commands.
- Choosing the agent sequence and gates for a feature, bug fix, refactor, dependency upgrade, or spike.
- Seeding, updating, or resuming `docs/TASKS.md`; writing, superseding, or pruning `docs/MEMORY.md`.
- Writing a delegation brief, or deciding which document owns a fact.

## Do not use for

- Authoring PRD, ARCHITECTURE, DB, or API spec content and ADR reasoning: load `architecture-planning`.
- README, CHANGELOG, and API-doc writing rules: load `technical-documentation`.
- Branching, commits, and pull requests: load `git-version-control`.
- Reproducing failures or proving a root cause: load `debugging`.
- Review dimensions, severity, and verdicts: load `code-review`.
- Pipelines, releases, and rollback: load `devops-deployment`.

## References

Open the reference that matches the task; open both only for onboarding that also seeds tasks (max 4 total).

| Read | When |
|---|---|
| [references/onboarding-and-playbooks.md](references/onboarding-and-playbooks.md) | Onboarding order, greenfield vs existing repo, playbook per work type, delegation briefs, resuming a session |
| [references/tasks-and-memory.md](references/tasks-and-memory.md) | `docs/TASKS.md` index and status rules, task sizing, acceptance criteria, `docs/MEMORY.md` entries and pruning |

## Standards

- Fill project docs strictly in order: TECH-STACK, README, PRD, ARCHITECTURE + `docs/adr/`, DB, API-CONTRACTS, DESIGN, SECURITY, DEPLOYMENT, MEMORY, TASKS. Never start a doc before its predecessors are done or marked N/A.
- Mark non-applicable docs `N/A — <reason>` in one line; never leave a template body or delete the file.
- Derive `docs/TECH-STACK.md` from manifests and lockfiles; flag any language or framework with no `stack-*` reference there and under `Docs impact`.
- Record only commands that were actually run in `README.md`; anything else is labelled `(unverified)`.
- Run one delegation at a time; delegate the next step only after the previous report is accepted with evidence.
- Briefs carry paths, scope, and acceptance criteria, never pasted file bodies or chat history; state lives in files, not conversation.
- Every task has a stable ID, module, owner agent, numbered testable acceptance criteria, and a status; at most one is `in-progress`.
- Close a task only with per-criterion evidence from an agent other than the author, then sync touched docs and the TASKS index.
- Keep `docs/MEMORY.md` entries to 1–2 lines pointing to `docs/adr/XXXX-*.md`; supersede stale entries instead of appending contradictions.
- Never write secrets, tokens, PII, transcripts, or facts derivable from the code into tasks or memory; use `<API_TOKEN>` placeholders.

## Verification

- [ ] Docs were filled in the locked order; skipped ones carry a one-line `N/A — <reason>`.
- [ ] Every README command was run once, or is marked `(unverified)`.
- [ ] Exactly one task is `in-progress`; every task has numbered acceptance criteria and evidence on close.
- [ ] Each MEMORY entry is 1–2 lines, dated, typed, and links an ADR where a decision is involved.
- [ ] `Docs impact` lists missing `stack-*` references and stale documents with their owners.
