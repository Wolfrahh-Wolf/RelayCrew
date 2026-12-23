# TODO: Convert Descriptive Prose in Skills to Concise Guidelines

Future pass to tighten existing `skill-source/` references for Qwen4-class and stronger models:

- Convert verbose textbook explanations into crisp, imperative guidelines/checklists.
- **Keep lossless:** exact formats, CLI commands, flags, edge-case traps, PowerShell quoting, and concrete defaults (never strip non-obvious operational details).
- **Priority candidates:**
  - `code-review/references/review-guide.md` — remove finding-format/verdict text already defined in `agent-source/reviewer.md`.
  - `backend-engineering/references/caching-and-performance.md` — trim textbook cache-layer/pooling intro; keep key format, TTL jitter, invalidation order, and stampede traps.
  - `git-version-control/references/git-and-gh-workflow.md` — trim standard merge/rebase/revert prose; keep exact rules, commit format, `gh api` traps, and PowerShell quoting.
- Re-run `python scripts/build_prompts.py`, `python scripts/validate.py --require-all`, and `python -m unittest tests/test_framework.py` after edits.
