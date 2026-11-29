# Skill prompts

> **Refactoring to v2?** See [GENERATE-V2.md](GENERATE-V2.md) for the exact files to attach and copy-paste prompts to generate the remaining v2 agents, `catalogue.yaml`, skills, and references.

| Path | Purpose |
|---|---|
| `common.md` | Shared brief: edit this |
| `skills/<id>.md` | Generated assignment per skill |
| `dist/<id>.md` | Generated, paste-ready: brief plus assignment |

`skills/` and `dist/` are built from `common.md`, `../catalogue.yaml` and the project templates. Do not edit them.

```bash
python scripts/build_prompts.py
```

## Generate a skill

1. Start a **new** chat or agent session, one skill per session, with web search enabled. Connect context7 (`https://mcp.context7.com/mcp`) and gh_grep (`https://mcp.grep.app`) if the account supports MCP.
2. Paste the whole of `dist/<id>.md`.
3. Reply `continue` until nothing is listed after `MORE:`.
4. Save the result:
   - a zip, or
   - each reply as raw Markdown (use the copy button) in `reply-1.txt`, `reply-2.txt`, ...
5. Import and check:

```bash
python scripts/import_skill.py reply-1.txt reply-2.txt
python scripts/validate.py
```

6. Send any errors back to the same session, then re-import with `--force`.
7. Review before committing (below).

## Review a generated skill

The validator checks structure, not truth. Read the diff and spot-check:

- version-specific APIs and commands against official docs,
- every URL under Sources,
- copied text or code without a licence,
- commands that delete or publish without an approval warning.

A second model that did not write the skill makes a good reviewer.

## Order

Generate `testing-strategy` first and review it closely. If the brief needs a change, change it before producing the rest. Then: `languages-clean-code`, `code-review`, `debugging`, `system-architecture`, `security-engineering`, `technical-research`, `project-memory`, then the others.
