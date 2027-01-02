# TODO — External Skill Imports

Plan for absorbing selected skills from public agent-skill repos into the RelayCrew taxonomy.
Ground rules (unchanged): `catalogue.yaml` is the single source of truth; new/changed content lives
in `skill-source/<id>/` and passes `validate.py --require-all` + the unittest gate; SKILL.md stays
45–75 lines (cap 100); references stay delta-only (70–130, soft cap 160); RelayCrew stays
platform-neutral (Claude-Code-specific mechanics get distilled, never imported verbatim).

## License verification (checked 2026-01-02 via GitHub API)

| Upstream | License | Import verdict |
|---|---|---|
| obra/superpowers | MIT | ✅ distill (attribution required) |
| mattpocock/skills | MIT | ✅ distill |
| affaan-m/ECC | MIT | ⏸ no bulk import — 1,144 skills; overlaps core set + harness mechanics; cherry-pick lane open |
| anthropics/skills | **none detected** | ⛔ no new imports — see Provenance note |
| nextlevelbuilder/ui-ux-pro-max-skill | MIT | ✅ distill / new skill |
| Leonxlnx/taste-skill | MIT | ✅ distill |
| Graphify-Labs/graphify | Apache-2.0 | ✅ wrapper skill; keep upstream NOTICE attribution |
| cloudflare/security-audit-skill | MIT | ✅ distill |
| alirezarezvani/claude-skills | MIT | ⏸ discovery pool — 516 persona/vertical skills; clashes with the 7-agent model |
| ComposioHQ/awesome-claude-skills | **none detected** | ⛔ never copy — no license; 864 skills are Composio-platform automation wrappers |
| coreyhaines31/marketingskills | MIT | ⏸ deferred — scope decision (open Q1) |

RelayCrew is MIT, so MIT/Apache-2.0 inbound is compatible provided copyright notices survive.
Attribution mechanics: SKILL.md frontmatter is name+description only (validate.py enforces), so
provenance lives in `docs/SKILL-PROVENANCE.md` + CHANGELOG entries; verbatim-copied blocks (if any)
carry the upstream copyright line in their reference file header.

### Provenance note (anthropics/skills)

The 13 existing `extras` skills (docx, pdf, pptx, xlsx, doc-coauthoring, frontend-design,
theme-factory, canvas-design, algorithmic-art, webapp-testing, web-artifacts-builder, mcp-builder,
skill-creator) are Anthropic-derived and match upstream's skill set one-for-one. Upstream carries
**no license file** (root listing has none; README never mentions a license; THIRD_PARTY_NOTICES.md
covers embedded assets only) — i.e. all-rights-reserved by default. Standing instruction
(`docs/skill-audits/core-pack-knowledge-overlap.md`): the 13 extras are out of scope, do not touch.
Therefore: grandfather the existing set, import **nothing new** from this repo, and track upstream
license clarification. If it never clarifies, revisit replacement before the next major release.

## Per-repo picks

- **obra/superpowers** (must-have): distill `test-driven-development` → `testing-engineering`;
  `systematic-debugging` → `debugging`; `requesting-/receiving-code-review` → `code-review`;
  `brainstorming` → `architecture-planning` (or new skill — open Q2). Skip the rest: worktrees,
  parallel-agent dispatch, subagent-driven development, plan execution, verification-before-completion,
  writing-skills are already covered better by ADR-0003 + project-ops + skill-creator.
- **mattpocock/skills**: distill `domain-modeling` → architecture or database references (open Q3);
  `codebase-design` + `improve-codebase-architecture` → `architecture-planning`. Skip tdd/triage/
  to-spec/to-tickets/prototype/grill-me: RelayCrew's triage, task files, and prototype mode cover them.
- **nextlevelbuilder/ui-ux-pro-max-skill** (frontend must-have): distill `design-system` +
  `ui-styling` + `brand` into a new skill `design-systems` (Design & Creative) — tokens, palettes,
  typography, component patterns. Do not vendor its CLI/design-DB in this phase (open Q4).
- **Leonxlnx/taste-skill**: distill the visual-judgement checklist into `frontend-design` references.
  Skip image-generation subskills (mascot, character, …) — not delivery-framework material.
- **cloudflare/security-audit-skill**: distill multi-phase audit discipline (recon → threat model →
  verify → machine-checkable findings) into `security-engineering` references.
- **Graphify-Labs/graphify**: new wrapper skill `repo-knowledge-graph` (Software Dev) routing to the
  graphify CLI for large-repo comprehension; evaluate the CLI dependency first (open Q5).
- **coreyhaines31/marketingskills**: deferred (open Q1). If accepted later, pick copywriting,
  seo-audit, cro under a new group — that is a taxonomy change, not a skill batch.
- **affaan-m/ECC** (MIT, 1,144 skills): no bulk import. Three-way clash — (a) its engineering
  skills duplicate our core set (api-design ≈ api-engineering, e2e-testing ≈ testing-engineering,
  security-review ≈ security-engineering, coding-standards ≈ shared rules); (b) harness mechanics
  (dmux-workflows, ecc-conventions, agent-introspection-debugging) duplicate AGENTS.md + sync +
  ADR-0003 and would create two competing rule systems; (c) the remainder is marketing/vertical
  sprawl. Keep as idea source (Phase 4 instincts review); genuine cherry-pick candidates if a gap
  appears: eval-harness, benchmark-methodology, mle-workflow, change-impact.
- **alirezarezvani/claude-skills** (MIT, 516 skills): discovery pool only. Mostly persona skills
  (cs-ceo-advisor, cs-financial-analyst, growth-marketer, …) that clash with RelayCrew's fixed
  7-agent role table, plus finance/compliance/wiki sprawl outside delivery scope — and they are
  packaged under `.gemini/skills/` for another platform anyway. Cherry-pick individual skills only
  when a real gap appears.
- **ComposioHQ/awesome-claude-skills** (no license, 864 skills): never copy — no license file, so
  all-rights-reserved. Content fit is also wrong: ~800 are `<app>-automation` wrappers for
  Composio's commercial SaaS-integration platform (dead weight without Composio credentials) —
  integration glue, not distillable methodology. Use as a pointer index only.

## Phases

- [ ] **Phase 0 — governance**: create `docs/SKILL-PROVENANCE.md` (upstream → RelayCrew skill →
      license → fetched SHA/date, including the grandfathered 13); CHANGELOG entry for the
      provenance mechanism; note the anthropics license gap in `docs/skill-audits/`.
- [ ] **Phase 1 — must-have distillation (superpowers + mattpocock)**: one commit per target skill;
      each records upstream commit SHA in the provenance doc; gates green.
- [ ] **Phase 2 — frontend (ui-ux-pro-max + taste)**: new `design-systems` skill (catalogue entry,
      SKILL.md, references, README table row, group pin test); taste checklist into
      `frontend-design`; gates green.
- [ ] **Phase 3 — security + graph**: security-engineering audit-phases reference; graphify
      dependency evaluation, then `repo-knowledge-graph` wrapper skill if accepted.
- [ ] **Phase 4 — deferred decisions**: marketing scope (Q1), brainstorming placement (Q2),
      domain-modeling home (Q3), design-DB vendoring (Q4), graphify CLI (Q5); ECC instincts
      review against shared rules at the next ADR round.

## Per-import checklist

1. Record upstream repo + commit SHA + license in `docs/SKILL-PROVENANCE.md`.
2. Distill into the target skill's references (delta-only, tier caps) or create the new skill
   (catalogue entry + SKILL.md + references + README row).
3. `python scripts/validate.py --require-all` → 0 errors / 0 warnings.
4. `python -m unittest tests/test_framework.py` → OK.
5. CHANGELOG entry; commit `Docs(skills): …` or `Feat(skills): …`; push per branch hygiene.

## Open decisions

1. **Marketing scope**: keep RelayCrew a delivery framework (skip marketingskills), or open a
   sixth group for growth/marketing skills?
2. **brainstorming**: reference delta inside `architecture-planning`, or a standalone skill?
3. **domain-modeling**: home in `architecture-planning` or `database-engineering`?
4. **design-DB**: distill text knowledge now, or vendor ui-ux-pro-max's search CLI/DB later via
   the `vendor/` pattern?
5. **graphify**: accept a CLI dependency for `repo-knowledge-graph`, or drop the skill?
