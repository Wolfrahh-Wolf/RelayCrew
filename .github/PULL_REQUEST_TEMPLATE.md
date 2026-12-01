## What does this PR do?

Brief description of the change. What problem does it solve or what feature does it add?

**Fixes:** #<issue-number> (if applicable)

## Validation

Confirm all checks pass before submitting:

- [ ] `python scripts/build_prompts.py` runs successfully
- [ ] `python scripts/validate.py --require-all` reports **0 errors, 0 warnings**
- [ ] `python -m unittest tests.test_framework` passes all 17 tests
- [ ] Output of `validate.py --require-all` included below (paste the full output)

```
<validate.py --require-all output>
```

## Files Changed

| File | Change Summary |
|---|---|
| | |

## Generated Files

List any generated files that this PR modifies (from `build_prompts.py` or `sync.py`):

- [ ] No generated files modified (only source files)
- [ ] Generated files — list them here:

## Test Changes

If you changed permissions, tool bindings, or agent capabilities, confirm you added corresponding test cases:

- [ ] Test cases added in `tests/test_framework.py`
- [ ] Tests verified by running the full suite

## Platform Impact

Which platforms are affected by this change?

- [ ] OpenCode V2
- [ ] Claude Code
- [ ] Antigravity
- [ ] All platforms

## Breaking Changes

Does this PR introduce breaking changes?

- [ ] No
- [ ] Yes — describe migration path for existing users

## Additional Notes

Any other context, screenshots, or things to watch for during review.
