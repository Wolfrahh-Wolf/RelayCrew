# TODO

Deferred review items. Move finished work to CHANGELOG.md and delete its entry here.

## Discuss later

- **4.2 Skill description trimming**: `catalogue.yaml` descriptions (mirrored exactly in each
  SKILL.md frontmatter — the validator enforces the match) total ~4,349 chars, longest 223.
  Trim toward router-scale one-liners? Descriptions drive skill auto-load, so wording changes
  have retrieval effects — discuss before editing. Related: the `backend-engineering`
  description still lists "Node/Express, Python, Next.js server, Java, or C++" without the
  Go / Django / Rails / Rust / .NET / Laravel stacks that now have `stack-*` references.

## Planned (not started)

- **XSD schema dedup**: `skill-source/{docx-documents,pptx-presentations,xlsx-spreadsheets}/scripts/office/`
  are three byte-identical copies (~1.1 MB each; 39 XSDs ~954 KB per copy; aggregate MD5 verified).
  Plan: move the shared tree to `vendor/office/` (one committed copy), fan it out in `sync.py`
  into each installed office skill's `scripts/office/`, and keep skill-specific scripts in place
  (`accept_changes.py`, `comment.py`, `merge_runs.py`, `add_slide.py`, `thumbnail.py`, `clean.py`,
  `slide_text.py`, `apply_theme.js`, `recalc.py`). Rejected alternatives: git-LFS (contributor
  tooling dependency; pointer files silently break installs) and download-on-install (breaks
  offline/air-gapped use — Anthropic's office skills vendor the schemas deliberately). Fonts
  (`canvas-design/canvas-fonts/`, 81 files ~5.3 MB) are already a single copy and pack-gated —
  revisit only if clone size becomes a problem. Interim safety: `test_office_schema_trees_stay_identical`
  hashes every file in the three trees, so silent divergence fails CI before it ships.
- **TEMPLATE.md overhead**: `templates/project/.agents/tasks/TEMPLATE.md` is 49 lines and every
  task pays for failure/review/security/docs-sync sections that often do not apply. Proposal:
  slim the core template to ~20 lines (title, status/class/risk, goal, constraints, assumptions,
  plan, files in scope, acceptance criteria, context summary, evidence, open questions, handoff
  notes, next step) and move the failure log (what failed / failure reason / fix attempts),
  review-findings table, security audit, and docs sync into a second `TEMPLATE-DEBUG.md` or an
  "append when applicable" guide in the `project-ops` skill. No agent or skill references those
  section names today (only `Context summary` is, by orchestrator resume rules), so a split is
  safe. Proposal only — task-file convention change needs a decision first.