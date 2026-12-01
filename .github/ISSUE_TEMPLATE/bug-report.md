---
name: Bug report
about: Report a bug in RelayCrew (validation, sync, rendering, permissions)
title: "Bug(scope): "
labels: "bug"
assignees: ""
---

## Bug Description

A clear and concise description of what the bug is.

## Reproduction Steps

1. Run `python scripts/validate.py --require-all` (or specific command)
2. Observe the error output
3. Expected: `<what you expected>`
4. Actual: `<what you got>`

## Environment

- **OS:** (e.g. Windows 11, Ubuntu 24.04, macOS 15)
- **Python:** (e.g. 3.12.0)
- **RelayCrew commit:** (e.g. `git rev-parse HEAD`)

## Validation Output

Paste the full output of:

```bash
python scripts/validate.py --require-all
python -m unittest tests.test_framework -v
```

## Additional Context

Add any other context about the problem here (screenshots, logs, related issues).
