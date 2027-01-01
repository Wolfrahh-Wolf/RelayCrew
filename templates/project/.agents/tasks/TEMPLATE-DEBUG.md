# Task debug template — append when applicable

Companion to `TEMPLATE.md`. Append these sections to a task file only when the
task actually needs them: constraints or assumptions, a failure to diagnose, a
review or security audit, docs to sync, approvals, or handoff notes. Never add
them empty to routine tasks — an empty section is noise at resume time.

## Constraints and assumptions
<versions, do-not-touch list, assumptions — what the plan depends on.>

## What failed
<what actually broke — command output, error message, test failure.>

## Failure reason
<why it broke — root cause or hypothesis if unknown.>

## Fix attempts
- <attempt 1>: <what was tried> -> <result>
- <attempt 2>: <what was tried> -> <result>

## Review findings
| Severity | Source | Finding | Status |
|---|---|---|---|

## Security audit
Required: yes | no

## Documentation sync
| File | Result |
|---|---|

## Decisions and approvals

## Handoff notes
<Anything the current agent wants the next one to know that doesn't fit elsewhere.>