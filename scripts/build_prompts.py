#!/usr/bin/env python3
"""Generate the per-skill and paste-ready prompts from catalogue.yaml.

    python scripts/build_prompts.py          write prompts/skills and prompts/dist
    python scripts/build_prompts.py --check  fail if they are out of date
"""
from __future__ import annotations

import argparse
import sys

from common import PROMPTS, TEMPLATES, load_catalogue, read

EMBEDDED = {"agents_md": "AGENTS.md", "memory_md": "docs/MEMORY.md", "tasks_md": "docs/TASKS.md",
            "task_template": ".agents/tasks/TEMPLATE.md"}


def ownership_map(skills: list) -> str:
    rows = ["| Skill | References it owns |", "|---|---|"]
    for skill in skills:
        rows.append(f"| `{skill['id']}` | {', '.join(skill['references'])} |")
    return "\n".join(rows)


def skill_prompt(skill: dict) -> str:
    lines = [f"# Assignment: `{skill['id']}`", "",
             f"- Group: {skill['group']}",
             f"- Used by agents: {', '.join(skill['agents'])}",
             f"- Purpose: {skill['purpose']}", "",
             "## Frontmatter (copy exactly)", "", "```yaml", "---",
             f"name: {skill['id']}",
             f"description: \"{skill['description']}\"", "---", "```", "",
             "## Out of scope (name the owner, do not teach it)", ""]
    lines += [f"- {item}" for item in skill["excludes"]]
    if skill.get("safety"):
        lines += ["", "## Safety limit", "", skill["safety"]]
    lines += ["", "## Research targets", ""]
    if skill["research"]:
        lines += [f"- {item}" for item in skill["research"]]
    else:
        lines += ["- No external library is central. Still include the research rules."]
    lines += ["", f"## References: exactly {len(skill['references'])} files", "",
              "| File | Must cover |", "|---|---|"]
    lines += [f"| `references/{name}.md` | {scope} |" for name, scope in skill["references"].items()]
    lines += ["", "## Deliver", "",
              f"Produce `skill-source/{skill['id']}/SKILL.md` and every reference above, "
              f"{len(skill['references']) + 1} files in total, in the output format. "
              "Run the self-check before you answer.", ""]
    return "\n".join(lines)


def build() -> dict:
    skills = load_catalogue()["skills"]
    common = read(PROMPTS / "common.md").replace("{{ownership_map}}", ownership_map(skills))
    for key, template in EMBEDDED.items():
        common = common.replace("{{%s}}" % key, read(TEMPLATES / template).rstrip())
    outputs = {}
    for skill in skills:
        specific = skill_prompt(skill)
        outputs[PROMPTS / "skills" / f"{skill['id']}.md"] = specific
        outputs[PROMPTS / "dist" / f"{skill['id']}.md"] = f"{common.rstrip()}\n\n---\n\n{specific}"
    return outputs


def stale() -> list:
    outputs = build()
    problems = [p for p, text in outputs.items() if not p.is_file() or read(p) != text]
    for folder in ("skills", "dist"):
        problems += [p for p in (PROMPTS / folder).glob("*.md") if p not in outputs]
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        problems = stale()
        for path in problems:
            print(f"out of date: {path}", file=sys.stderr)
        return 1 if problems else 0
    outputs = build()
    for path in stale():
        if path not in outputs:
            path.unlink()
    for path, text in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(outputs)} prompt files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
