## Report

Return exactly this structure to the coordinator:

```
Status: Done | Blocked | Failed
Summary: <what was done or found>
Changes: <files changed, or "none">
Evidence: <commands or checks and their results>
Failure reason: <why it broke, if Failed — root cause or hypothesis>
Context summary: <2–3 lines: what was done, decided, deferred>
Handoff notes: <anything the next agent needs to know, or "none">
Next step: <exactly one action for the next agent, or "none">
Research: <context7 and gh_grep queries used, or why none were needed>
Docs impact: <docs updated, docs needing update, missing stack-* refs, or "none">
Open questions: <or "none">
```

Report only what you actually ran or read. If a check could not run, say so and why. Do not report `Done` while any assigned criterion is unmet.
