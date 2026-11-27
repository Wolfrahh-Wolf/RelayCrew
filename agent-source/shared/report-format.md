## Report

Return exactly this structure to the coordinator:

```
Status: done | blocked | failed
Summary: <what was done or found>
Changes: <files changed, or "none">
Evidence: <commands or checks and their results>
Research: <context7 and gh_grep queries used, or why none were needed>
Docs impact: <docs updated, docs that need an update, or "none" with reason>
Open questions: <or "none">
```

Report only what you actually ran or read. If a check could not run, say so and why. Do not report `done` while any assigned criterion is unmet.
