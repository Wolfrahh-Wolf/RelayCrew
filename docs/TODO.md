# TODO

Deferred review items. Move finished work to CHANGELOG.md and delete its entry here.

## Discuss later

- **4.2 Skill description trimming**: `catalogue.yaml` descriptions (mirrored exactly in each
  SKILL.md frontmatter — the validator enforces the match) total ~4,349 chars, longest 223.
  Trim toward router-scale one-liners? Descriptions drive skill auto-load, so wording changes
  have retrieval effects — discuss before editing. Related: the `backend-engineering`
  description still lists "Node/Express, Python, Next.js server, Java, or C++" without the
  Go / Django / Rails / Rust / .NET / Laravel stacks that now have `stack-*` references.
  Prerequisite cleared: the core-pack refactor (audit batches 1–5) is complete, so this is
  unblocked for discussion.