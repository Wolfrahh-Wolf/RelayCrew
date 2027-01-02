# TODO

Deferred review items. Move finished work to CHANGELOG.md and delete its entry here.

## Discuss later

- **4.3 Core-pack knowledge-overlap audit**: 9 Tier-1 files flagged where the model already
  knows ≥~80% (testing ×3, api ×2, architecture ×3, tech-doc ×1), plus Tier-2 borderline
  list and stack-coverage question. Full findings, trim candidates, and decision options
  in `docs/skill-audits/core-pack-knowledge-overlap.md`. Nothing implemented yet.
- **4.2 Skill description trimming**: `catalogue.yaml` descriptions (mirrored exactly in each
  SKILL.md frontmatter — the validator enforces the match) total ~4,349 chars, longest 223.
  Trim toward router-scale one-liners? Descriptions drive skill auto-load, so wording changes
  have retrieval effects — discuss before editing. Related: the `backend-engineering`
  description still lists "Node/Express, Python, Next.js server, Java, or C++" without the
  Go / Django / Rails / Rust / .NET / Laravel stacks that now have `stack-*` references.