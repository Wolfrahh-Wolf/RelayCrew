# Security

## Reporting

Report vulnerabilities privately through GitHub security advisories (Security tab, "Report a vulnerability"). Do not open a public issue.

## What the permissions do not protect against

Agent permissions reduce mistakes. They are not a sandbox.

- **Shell rules match command text.** Parsing is best effort. Allowed commands such as test and build scripts run project code, which can do anything your user account can. Remove entries from `test_run` in `agent_map.yaml` for untrusted repositories.
- **Read rules do not cover every path to a file.** A shell command or a code search can reach content that a `read` rule denies. In OpenCode, `grep` rules match the search pattern, not file paths. Keep real secrets outside the working tree.
- **Claude Code and Antigravity are looser.** Their agent definitions limit tool types, not paths. An agent with a shell can modify files even when its instructions say read-only. Use the platform's permission and sandbox settings.
- **MCP servers see your queries.** context7 and gh_grep are third-party services. Agents are told not to send secrets or private code; instructions are not enforcement.
- **`playwright` runs `@latest` through `npx`.** Pin a version in the MCP settings if your policy requires it.
- **Skills are instructions your agents will follow.** Review every generated or contributed skill before committing it.

Run agents on untrusted code only inside a container or virtual machine without credentials.
