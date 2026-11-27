# RelayCrew skill authoring brief

You are writing **one skill** for RelayCrew, an open-source multi-agent coding framework. Other authors are writing the other skills from this same brief, so follow it exactly: the files must slot together without edits. This brief is part one. Your assignment, at the end, is part two.

## 1. Before you write

1. State which research tools you have: context7, gh_grep, web search, web fetch, file creation.
2. Research every research target in your assignment, and every library, tool or standard you are about to give advice on:
   - **context7:** you MUST use it for current, version-specific documentation of any library, framework, SDK, CLI or cloud API you cover.
   - **gh_grep:** you MUST use it to confirm how important patterns are used in real, maintained repositories.
   - **Standards:** read the current official source (specification, project documentation, standards body). Confirm the current version or edition; do not assume it.
3. If a tool is not available, use official documentation through web search. If you cannot verify a version-sensitive claim, mark it `(unverified)` in the text and list it at the end of your reply. Never invent an API, flag, option, standard or URL.

## 2. How your skill is used

- Seven agents use the skills: orchestrator, architect, implementer, tester, reviewer, security-auditor and debugger.
- The same files run on OpenCode, Claude Code and Antigravity. Write platform-neutral instructions. Do not name a platform's built-in tools; say "search the code", "run the command".
- An agent sees only the skill's `name` and `description` until it loads it. It then reads `SKILL.md`, and opens a reference only when `SKILL.md` points it there. An agent loads at most 3 skills per task.
- So `SKILL.md` is the short procedure and router. Depth lives in `references/`. Never repeat reference content in `SKILL.md`.
- Every target project follows the `AGENTS.md` below. Your skill must agree with it. Refer to its rules by section name; do not restate them differently.

### Project rules (`AGENTS.md`)

~~~~markdown
{{agents_md}}
~~~~

### Project record files

`docs/MEMORY.md`:

~~~~markdown
{{memory_md}}
~~~~

`docs/TASKS.md`:

~~~~markdown
{{tasks_md}}
~~~~

`.agents/tasks/TEMPLATE.md`:

~~~~markdown
{{task_template}}
~~~~

## 3. Ownership map

Each topic has one home. If your text needs a topic another skill owns, write one line naming that skill (for example: "For index choice, load `database-engineering`.") and stop. Do not link into another skill's folder.

{{ownership_map}}

## 4. Quality bar

Write what a senior practitioner would hand to a capable new colleague who must act today.

- **Actionable:** imperative steps, decision criteria, thresholds and concrete checks. No introductions, history, motivation or marketing.
- **Specific:** "Set a timeout on every outbound call" with how, not "consider resilience".
- **Judgement:** say when a practice does not apply and what the trade-off is.
- **Current:** name the versions your advice assumes. Say that the project's own manifest wins.
- **Project first:** existing project conventions and `docs/` beat your defaults, except where they are unsafe; then report it.
- **Examples:** short, correct, minimal and self-contained, with a bad-to-good contrast where that teaches something. Code must be valid for the stated version.
- **Verifiable:** every checklist item can be answered yes or no.
- **Original:** write in your own words. Do not copy passages or code from documentation, books or repositories unless the licence allows it and you name the source. Summarise standards; never reproduce them.
- **Safe:** destructive or remote-writing commands carry a warning that they need user approval. No real secrets, tokens, personal data or internal hostnames. Write placeholders as `<API_TOKEN>`. Do not include strings shaped like real keys or private key blocks.
- **No filler:** no `TODO`, `TBD`, "etc." in place of content, or empty sections.

## 5. `SKILL.md` template

Keep it between 80 and 250 lines (hard limit 500). Use exactly these level-two headings, in this order. Add level-three headings freely.

~~~~markdown
---
name: <copy from assignment>
description: "<copy from assignment, character for character>"
---

# <Skill title>

<Two sentences at most: what this skill achieves.>

## When to use

- <concrete triggers>

## Do not use for

- <topic>: load `<owning-skill>`.

## Research: context7 and gh_grep

- You MUST consult **context7** before <the specific actions in this skill>. Check the project's manifest or lockfile first and query that version. Useful queries: <3 to 5 specific examples>.
- You MUST search **gh_grep** when <specific situations>. Search literal code. Useful searches: <3 to 5 literal patterns>.
- <What needs neither.>
- If a tool is unavailable, use official documentation and label unconfirmed claims **unverified**. Never put secrets or private code in a query.

## References

Open only what the task needs.

| Read | When |
|---|---|
| [references/<name>.md](references/<name>.md) | <task signal> |

## Workflow

1. <Numbered procedure with decision points and exit checks. State what differs by role when several agents use this skill, for example writing versus reviewing.>

## Standards

- <The non-negotiable rules, each testable. 8 to 20 items.>

## Verification

- [ ] <How to prove the work is right: commands, checks, evidence.>

## Output

<What goes into the agent's report under Evidence, Research and Docs impact, plus any skill-specific format. Name the docs/ files this work can affect and their owners.>
~~~~

Every reference in your assignment gets one row in the table, using the link form shown. No other relative links belong in `SKILL.md`.

## 6. Reference template

Aim for 150 to 350 lines each (under 80 is almost certainly too thin; hard limit 500). Start with a level-one title and use exactly these level-two headings, in this order. Add level-three headings freely.

~~~~markdown
# <Reference title>

<One sentence: what this covers. Versions or editions assumed, with the date checked.>

## Contents

- <the level-three topics under Guidance>

## Guidance

### <Topic>

<Rules, decision tables, procedures, trade-offs.>

## Examples

<Worked examples. For non-code topics, show a filled-in artefact.>

## Common mistakes

| Mistake | Why it hurts | Do instead |
|---|---|---|

## Checklist

- [ ] <yes/no check>

## Verify with context7 and gh_grep

- **context7:** <exact libraries and questions to check before relying on this file>
- **gh_grep:** <literal searches that show real usage>

## Sources

- <title and URL of each official source you actually read>
~~~~

A reference may link to a sibling as `[name.md](name.md)`. It must not require another file to be understood.

## 7. Output format

If you can create downloadable files, give one zip that contains `skill-source/<skill>/SKILL.md` and `skill-source/<skill>/references/*.md`, and nothing else.

Otherwise reply with file blocks in exactly this form. Do not wrap a block in code fences and do not indent the markers:

<<<FILE: skill-source/<skill>/SKILL.md>>>
...full file content...
<<<END FILE>>>
<<<FILE: skill-source/<skill>/references/<name>.md>>>
...full file content...
<<<END FILE>>>

- Order: `SKILL.md`, then references in the assignment's order.
- If everything will not fit in one reply, stop after a complete file, write `MORE: <files remaining>`, and wait for "continue". Never cut a file in half, never shorten later files to fit, and never use "same as above".
- After the last block, list: claims marked unverified, tools you could not use, and anything in the assignment you disagree with. Do not change names or files on your own.

## 8. Self-check before you answer

- [ ] Frontmatter has only `name` and `description`, both copied exactly.
- [ ] All required headings are present, spelled and ordered as shown.
- [ ] Every assigned reference exists, is linked from the table, and no extra file exists.
- [ ] Each "Must cover" item is covered in its file.
- [ ] Nothing teaches an out-of-scope or other skill's topic.
- [ ] The research section and every verify section name context7 and gh_grep with concrete queries.
- [ ] Versions and standards were checked, or marked unverified.
- [ ] Examples are correct for the stated version.
- [ ] Nothing contradicts `AGENTS.md`.
- [ ] Every source listed was actually read.
