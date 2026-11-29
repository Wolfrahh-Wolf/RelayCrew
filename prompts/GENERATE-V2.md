# RelayCrew v2 Batch Generation Guide & Prompts

Use this guide with any LLM (Claude, Gemini, GPT, or local OpenCode) to generate the remaining v2 Agents, `catalogue.yaml`, Skills, and References cleanly, then verify locally before surgical review.

---

## Phase A: Generate Remaining 5 Specialist Agents

Run **1 agent per chat/turn** for: `architect`, `tester`, `reviewer`, `security-auditor`, `debugger`.

### Files to Attach
1. `docs/REFACTOR-SPEC.md`
2. `templates/project/AGENTS.md`
3. `agent-source/implementer.md` *(Gold-standard exemplar — match its density, tone, and structure)*
4. `agent-source/<target-agent>.md` *(Legacy file to distill)*

### Copy-Paste Prompt
```text
Refactor `agent-source/<target-agent>.md` to the RelayCrew v2 spec in `docs/REFACTOR-SPEC.md`, using `agent-source/implementer.md` as your exact structural and density exemplar.

Hard requirements:
1. Keep length between 50 and 75 lines (including `{{include:...}}` markers).
2. Preserve all required `SPECIALIST_HEADINGS` expected by `scripts/validate.py`:
   - `## When to use`
   - `## Inputs`
   - `## Skills` (use ONLY the locked v2 skill IDs assigned to `<target-agent>` in `docs/REFACTOR-SPEC.md` §4)
   - `{{include:research-rules}}`
   - `## Workflow` (5–7 crisp numbered steps)
   - `## Boundaries` (merge boundaries, escalation triggers, and loop limits)
   - `{{include:report-format}}`
   - `{{include:safety}}`
3. Do NOT repeat `AGENTS.md` global rules, do NOT include `## Examples`, `## Definition of Done`, or `## Anti-patterns` sections, and capitalize statuses (`Done | Blocked | Failed`).
4. Include the rule to flag missing `stack-*.md` references in `Docs impact` where applicable.
5. Output the full file content only.
```

---

## Phase B: Update `catalogue.yaml` & `agent_map.yaml`

Run once after Phase A.

### Files to Attach
1. `docs/REFACTOR-SPEC.md`
2. `catalogue.yaml`
3. `agent_map.yaml`
4. `skill-source/backend-engineering/SKILL.md`

### Copy-Paste Prompt
```text
Update `catalogue.yaml` and `agent_map.yaml` to match the locked 13-skill, 42-reference architecture in `docs/REFACTOR-SPEC.md` §4.

Requirements for `catalogue.yaml`:
1. Replace the 19 legacy skills with the exact 13 skills and 42 references in `docs/REFACTOR-SPEC.md` §4.
2. Each `description` MUST start with `Use `, be <= 200 chars, and contain no quotes (`"`) or angle brackets (`< >`).
3. Every skill must have non-empty `agents`, `purpose`, `excludes`, and `references`.
4. Ensure `backend-engineering` description matches `skill-source/backend-engineering/SKILL.md` character-for-character.

Requirements for `agent_map.yaml`:
1. Update `orchestrator` skill permissions: replace `project-memory` and `sdlc-workflows` with `project-ops`; update `core_skills: [project-ops]`.
2. Update specialist `core_skills` to valid v2 skills:
   - `architect`: `[architecture-planning]`
   - `implementer`: `[backend-engineering]` (or primary execution skill in `catalogue.yaml`)
   - `tester`: `[testing-engineering]`
   - `reviewer`: `[code-review]`
   - `security-auditor`: `[security-engineering]`
   - `debugger`: `[debugging]`

Output the complete updated `catalogue.yaml` and `agent_map.yaml` in separate code blocks.
```

---

## Phase C: Generate Remaining 12 Skills & ~40 References

Generate **1 skill + its references per session** to prevent context drift.

### Files to Attach
1. `prompts/common.md` *(v2 Delta-Only Spec)*
2. `docs/REFACTOR-SPEC.md`
3. `skill-source/backend-engineering/SKILL.md` *(Gold exemplar for `SKILL.md`)*
4. `skill-source/backend-engineering/references/stack-nextjs-backend.md` *(Gold exemplar for `stack-*` refs)*
5. `skill-source/backend-engineering/references/auth-and-authorization.md` *(Gold exemplar for core refs)*
6. Legacy reference material: `skill-source/<legacy-skill-folder(s)>/` *(for distilling existing domain rules without copying filler)*

### Copy-Paste Prompt
```text
Generate `skill-source/<skill-id>/SKILL.md` and its references listed in `docs/REFACTOR-SPEC.md` §4, following `prompts/common.md` strictly.

Use the attached `backend-engineering` files as your exact Goldilocks benchmark for tone, density, and structure:
- `SKILL.md`: 45–75 lines (hard cap 100). Required headings in exact order:
  `## When to use`, `## Do not use for`, `## References`, `## Standards`, `## Verification`.
  Frontmatter `name` and `description` must match `catalogue.yaml` character-for-character.
- Each `references/*.md`: **85–130 lines** (hard cap 160). Aim for the density of `stack-nextjs-backend.md` and `auth-and-authorization.md` — concrete decision tables, version-specific traps, 1–2 minimal bad->good code snippets, and a short `## Checks` section.
- Do NOT include `## Contents`, `## Sources`, `## Verify with context7 and gh_grep`, textbook tutorials, or `AGENTS.md` duplicates.
- Do NOT write thin <70-line stubs; pack every line with high-signal, non-obvious engineering rules.
- For `backend-engineering`, generate ONLY the missing references (`stack-node-express.md`, `stack-python-backend.md`, `stack-java.md`, `stack-cpp.md`, `error-handling-and-resilience.md`, `caching-and-performance.md`); keep `SKILL.md`, `stack-nextjs-backend.md`, and `auth-and-authorization.md` untouched.

Output each file cleanly with its relative path header.
```

### Recommended Generation Order
1. `backend-engineering` *(remaining 6 refs)* → `api-engineering` → `database-engineering` → `frontend-engineering`
2. `architecture-planning` → `testing-engineering` → `security-engineering`
3. `code-review` → `debugging` → `git-version-control` → `devops-deployment` → `technical-documentation` → `project-ops`

*(Delete obsolete legacy folders from `skill-source/` after migrating them: `requirements-engineering`, `product-technical-planning`, `system-architecture`, `technical-research`, `languages-clean-code`, `testing-strategy`, `test-driven-development`, `sdlc-workflows`, `project-memory`, and obsolete legacy reference files inside kept skills.)*

---

## Phase D: Local Verification Gate (Free, Before Surgical Review)

After placing all generated files, run these commands in `RelayCrew`:

```powershell
python scripts/build_prompts.py
python scripts/validate.py --require-all
python -m unittest tests/test_framework.py
```

Fix any line-cap, heading, or broken-link errors flagged by `validate.py --require-all`, then share the diff or flagged files for surgical review.
