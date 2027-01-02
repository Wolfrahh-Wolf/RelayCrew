# Onboarding & Delivery Playbooks

Delta rules for filling the project docs in locked order and sequencing specialist agents per work type; assumes the lead coordinates while specialists execute.

## Rules & Decisions

### Onboarding fill order
| # | Document | Owner | Done when |
|---|---|---|---|
| 1 | `docs/TECH-STACK.md` | architect drafts, user confirms | Languages, frameworks, DB, versions copied from lockfiles; missing `stack-*` refs flagged |
| 2 | `README.md` | implementer | Install, dev, test, lint, build commands each run once; result recorded |
| 3 | `docs/PRD.md` | architect + user | Goals, non-goals, flows, numbered acceptance criteria; user confirmed |
| 4 | `docs/ARCHITECTURE.md` + `docs/adr/` | architect | Components, boundaries, data flow; one ADR per non-obvious decision |
| 5 | `docs/DB.md` | architect | Entities, indexes, table owners, migration and rollback notes |
| 6 | `docs/API-CONTRACTS.md` | architect | Endpoints/events, payloads, error format, auth, rate limits |
| 7 | `docs/DESIGN.md` | architect | Layout, palette, typography, tokens, interaction states |
| 8 | `docs/SECURITY.md` | architect | Auth model, trust boundaries, data classes, rules |
| 9 | `docs/DEPLOYMENT.md` | architect | Environments, CI/CD, release steps, rollback, healthchecks |
| 10 | `docs/MEMORY.md` | lead | Seeded from decisions made in steps 1–9 |
| 11 | `docs/TASKS.md` | lead | Module-wise index seeded from the initial backlog |

- Order is load-bearing: later docs cite earlier ones (ARCHITECTURE cites TECH-STACK versions; API-CONTRACTS cites PRD criteria). Ask the user only the questions that block the current doc.
- A doc that exists but is still template text counts as missing. A domain with no surface (no DB, no UI) gets `N/A — <reason>`, never a blank section.
- Mode gates the scope: `prototype` fills only `README.md` + `docs/TASKS.md` and skips this order; `standard`/`production` fill all of it (`AGENTS.md` § Modes).

| Situation | Approach |
|---|---|
| Empty repo (greenfield) | Stack comes from the user's answer, not a default; PRD before any architecture decision |
| Existing repo (brownfield) | Infer from code and manifests, label inferred statements `(unverified)` until the user confirms; patch existing docs, never rewrite wholesale |
| Doc and code disagree | Record both locations and ask which is right; never silently pick |
| Monorepo | One TECH-STACK table per package; flag a missing `stack-*` per package |
| No matching `stack-*` reference | Name it in TECH-STACK and `Follow-ups` so the skill set grows deliberately |

### Playbook per work type
Steps run in dependency order: a dependent step starts only after the prior report is accepted. Read-only judges are the exception — dispatch them in one turn, in parallel (`AGENTS.md` § Concurrency & Skills).

| Work type | Sequence | Gate before the next step |
|---|---|---|
| Simple feature | implementer → tester → reviewer | Each acceptance criterion has test evidence |
| Complex feature or new component | architect (spec + breakdown) → user approval → implementer → tester → reviewer | Approved plan recorded in the task file |
| High-risk feature | As complex; `security-auditor` joins the same parallel judge turn | Audit findings resolved or accepted by the user |
| Bug fix | Known cause → implementer directly; unclear cause → debugger first (`AGENTS.md` § Triage); then the judge turn | Regression test fails before the fix, passes after; root cause proven on the debugger path |
| Refactor | tester (characterization tests) → implementer → tester → reviewer | Same tests green before and after; no test edited |
| Dependency upgrade | user approval → implementer → tester → reviewer | Lockfile diff reviewed; changelog note drafted |
| Spike / tech evaluation | architect only | Written decision plus ADR; no production code |
| Docs-only | implementer (README/CHANGELOG) or architect (specs) | Docs match code; contradictions escalated |

- A failed gate returns to the same step with the findings attached. Default cap is 2 fix rounds, then escalate to the user with current state.
- Re-review after fixes covers each prior blocker plus changed hunks, not a fresh full pass.
- Skipping a playbook step needs the user's go-ahead recorded in the task file; a step is never skipped for speed.
- The lead edits code only in the solo lane and never runs general shell; it routes work and records.

### Delegation brief
The field template lives in `AGENTS.md` § Workflow & Handoffs (≤100 tokens: `task`, `ac` verbatim, `diff`, `gate`, `own`, `api`; no `Skills:` line — each agent's definition owns skill selection). Content rules: task ID, one-sentence goal, numbered acceptance criteria in the user's words, paths to read (file or doc section), constraints (versions, do-not-touch). Exclude: file bodies, chat history, other agents' reasoning, unrelated tasks.

### Resuming after context loss
Rebuild state from files in this order: the `in-progress` line in `docs/TASKS.md` → its task file (`Context summary` first) → relevant `docs/MEMORY.md` entries. Ask one delegate for read-only repo state. Never trust conversational recollection over the files.

### Onboarding exit criteria
- (standard/production) All 11 documents are either filled or carry a one-line `N/A — <reason>`; none contains template placeholder text. `prototype` exits when README + TASKS are filled and their commands ran.
- Every version in TECH-STACK matches a lockfile or manifest entry; anything read from memory or docs alone is `(unverified)`.
- The first backlog in TASKS has criteria for at least the first module, so the next delegation has something to start from.
- Conflicts found between docs and code during onboarding are listed in `Open questions`, not resolved by editing either side.

## Patterns & Pitfalls

```text
Bad brief:  "Fix the login bug, see above. Here's auth.js: <400 lines pasted>"
Good brief: task: build  own: src/auth/session.js
            ac: AC1 cookie persists 24h; AC2 expired session redirects to /login
            diff: .agents/run/auth-07/diff.patch  gate: gate: files=2 lines=40
                  tests=yes risk=none lane=JUDGED
            constraints: no new dependency; Express 4.x per TECH-STACK
            read: docs/SECURITY.md §Sessions
```

| Pitfall | Effect | Fix |
|---|---|---|
| PRD drafted from a README guess | Invented goals become acceptance criteria | Label `(unverified)`; user confirms before step 4 |
| README commands copied from a template | First-run onboarding fails | Run each once; record the result |
| Two agents editing the same file | Conflicting edits | One writer per file — parallelize only independent or read-only work |
| Gate marked passed on the author's claim | Self-approval | Require evidence from tester or reviewer |
| Missing `stack-*` ref not flagged | Skill set never grows | Flag in TECH-STACK and `Follow-ups` |
| Fix loop with no cap | Endless churn | Escalate after 2 rounds |

## Checks

- [ ] Brownfield onboarding labels inferred facts `(unverified)` until the user confirms them.
- [ ] Every playbook step has a named gate and an agent other than the author verifying it.
- [ ] Resume procedure reads `docs/TASKS.md` and the task file before any new delegation.
