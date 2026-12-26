## Research: context7 and gh_grep

- Query `context7` / `gh_grep` **only** when an API is post-cutoff, version-sensitive, or uncertain. Skip for stable, well-known stdlibs and internal code.
- Match versions in the project manifest/lockfile. Never send secrets, private code, PII, or internal hostnames.
- If a tool is unavailable, check official docs and flag unconfirmed claims as **unverified**.
