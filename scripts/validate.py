#!/usr/bin/env python3
"""Check that catalogue, agents, platform map, templates, prompts and skills agree.

    python scripts/validate.py                 skills not yet generated are allowed
    python scripts/validate.py --require-all   release check: every skill present
"""
from __future__ import annotations

import argparse
import re
import sys

import yaml

from common import (AGENT_SOURCE, SKILL_SOURCE, TARGETS, TEMPLATES, agent_body,
                    load_agent_map, load_catalogue, load_jsonc, read, render_agent)

EXPECTED_AGENTS = {"orchestrator", "architect", "implementer", "tester", "reviewer",
                   "security-auditor", "debugger"}
SPECIALIST_HEADINGS = ["## When to use", "## Inputs", "## Skills", "## Research: context7 and gh_grep",
                       "## Workflow", "## Boundaries", "## Report", "## Safety"]
SKILL_HEADINGS = ["## When to use", "## Do not use for", "## Research: context7 and gh_grep",
                  "## References", "## Workflow", "## Standards", "## Verification", "## Output"]
REFERENCE_HEADINGS = ["## Contents", "## Guidance", "## Examples", "## Common mistakes",
                      "## Checklist", "## Verify with context7 and gh_grep", "## Sources"]
SECRETS = re.compile(r"AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{36}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
LINK = re.compile(r"\]\((?!https?://|mailto:|#)([^)\s]+)\)")
FENCE = re.compile(r"^(`{3,}|~{3,}).*?^\1[ \t]*$", re.MULTILINE | re.DOTALL)


class Report:
    def __init__(self) -> None:
        self.errors: list = []
        self.warnings: list = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def show(self) -> int:
        for message in self.warnings:
            print(f"warning: {message}")
        for message in self.errors:
            print(f"error: {message}", file=sys.stderr)
        print(f"{len(self.errors)} error(s), {len(self.warnings)} warning(s)")
        return 1 if self.errors else 0


def headings(text: str) -> list:
    """Level-two headings outside fenced code blocks."""
    prose = FENCE.sub("", text)
    return [line.rstrip() for line in prose.split("\n") if line.startswith("## ")]


def section(text: str, title: str) -> str:
    match = re.search(rf"^{re.escape(title)}[ \t]*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def check_catalogue(catalogue: dict, report: Report) -> None:
    seen = set()
    for skill in catalogue["skills"]:
        sid = skill["id"]
        if sid in seen:
            report.error(f"catalogue: duplicate skill {sid}")
        seen.add(sid)
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sid) or len(sid) > 64:
            report.error(f"catalogue: invalid skill id {sid}")
        description = skill["description"]
        if not description.startswith("Use ") or len(description) > 200 or any(c in description for c in '"<>'):
            report.error(f"catalogue: {sid} description must start 'Use ', be <= 200 chars, no quotes or angle brackets")
        unknown = set(skill["agents"]) - EXPECTED_AGENTS
        if unknown:
            report.error(f"catalogue: {sid} lists unknown agents {sorted(unknown)}")
        if not skill["references"] or not skill["excludes"]:
            report.error(f"catalogue: {sid} needs references and excludes")


def check_agents(catalogue: dict, config: dict, report: Report) -> None:
    skills = {s["id"]: s for s in catalogue["skills"]}
    sources = {p.stem for p in AGENT_SOURCE.glob("*.md")}
    mapped = set(config["agents"])
    if sources != EXPECTED_AGENTS or mapped != EXPECTED_AGENTS:
        report.error(f"agents: sources {sorted(sources)} and map {sorted(mapped)} must both be the 7 agents")
        return
    for name, agent in config["agents"].items():
        if read(AGENT_SOURCE / f"{name}.md").startswith("---"):
            report.error(f"agent-source/{name}.md must not have frontmatter")
        body = agent_body(name)
        if "{{" in body:
            report.error(f"{name}: unresolved placeholder")
        for word in ("context7", "gh_grep"):
            if word not in body:
                report.error(f"{name}: must require {word}")
        if name != "orchestrator":
            for heading in SPECIALIST_HEADINGS:
                if not any(h.startswith(heading) for h in headings(body)):
                    report.error(f"{name}: missing section {heading}")
        listed = set(re.findall(r"`([a-z0-9-]+)`", section(body, "## Skills"))) & set(skills)
        owned = {sid for sid, s in skills.items() if name in s["agents"]}
        if listed != owned:
            report.error(f"{name}: skills table and catalogue differ: only in agent "
                         f"{sorted(listed - owned)}, only in catalogue {sorted(owned - listed)}")
        if not set(agent["core_skills"]) <= owned:
            report.error(f"{name}: core skills not assigned to it in catalogue")
        description = agent["description"]
        if not description.startswith("Use this agent") or len(description) > 250:
            report.error(f"{name}: description must start 'Use this agent' and be <= 250 chars")
        for target in agent.get("targets", TARGETS):
            if target not in agent:
                report.error(f"{name}: no {target} settings")
                continue
            try:
                rendered = render_agent(config, name, target)
                yaml.safe_load(rendered.split("---\n")[1])
            except (KeyError, ValueError, yaml.YAMLError) as problem:
                report.error(f"{name}/{target}: cannot render: {problem!r}")
        rules = []
        for set_name in agent["opencode"]["sets"]:
            rules += config["permission_sets"].get(set_name, [])
        rules += agent["opencode"]["rules"]
        if not rules or rules[0] != ["*", "*", "deny"]:
            report.error(f"{name}: first permission rule must deny everything")
        for rule in rules:
            if len(rule) != 3 or rule[2] not in ("allow", "ask", "deny"):
                report.error(f"{name}: bad permission rule {rule}")


def check_templates(report: Report) -> None:
    agents_md = read(TEMPLATES / "AGENTS.md")
    if len(agents_md.encode("utf-8")) > 12000 or agents_md.count("\n") > 200:
        report.error("templates: AGENTS.md must stay within 12000 bytes and 200 lines")
    for word in ("context7", "gh_grep", "## Documentation sync", "security-auditor"):
        if word not in agents_md:
            report.error(f"templates: AGENTS.md is missing {word}")
    for relative in ("opencode.jsonc", ".mcp.json", ".agents/mcp_config.json", ".claude/settings.json"):
        try:
            load_jsonc(TEMPLATES / relative)
        except (OSError, ValueError) as problem:
            report.error(f"templates: {relative}: {problem}")


def check_markdown(path, text: str, report: Report) -> None:
    label = path.relative_to(SKILL_SOURCE.parent).as_posix()
    if SECRETS.search(text):
        report.error(f"{label}: looks like it contains a secret")
    if re.search(r"\b(TBD|lorem ipsum)\b|\[TODO", text, re.IGNORECASE):
        report.warn(f"{label}: possible placeholder text")
    for target in LINK.findall(FENCE.sub("", text)):
        resolved = (path.parent / target.split("#")[0]).resolve()
        if not resolved.exists():
            report.error(f"{label}: broken link {target}")


def check_skill(skill: dict, report: Report) -> None:
    sid = skill["id"]
    folder = SKILL_SOURCE / sid
    main = folder / "SKILL.md"
    if not main.is_file():
        report.error(f"{sid}: SKILL.md missing")
        return
    expected = {"SKILL.md"} | {f"references/{r}.md" for r in skill["references"]}
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    for item in sorted(expected - actual):
        report.error(f"{sid}: missing {item}")
    for item in sorted(actual - expected):
        report.error(f"{sid}: unexpected file {item}")

    text = read(main)
    parts = text.split("---\n", 2)
    meta = {}
    if text.startswith("---\n") and len(parts) == 3:
        try:
            meta = yaml.safe_load(parts[1]) or {}
        except yaml.YAMLError as problem:
            report.error(f"{sid}: invalid frontmatter: {problem}")
    else:
        report.error(f"{sid}: SKILL.md needs frontmatter")
    if meta.get("name") != sid:
        report.error(f"{sid}: frontmatter name must be {sid}")
    if meta.get("description") != skill["description"]:
        report.error(f"{sid}: description must match catalogue.yaml exactly")
    if set(meta) - {"name", "description"}:
        report.error(f"{sid}: only name and description are allowed in frontmatter")
    lines = text.count("\n")
    if lines > 500:
        report.error(f"{sid}: SKILL.md is {lines} lines (limit 500)")
    elif lines < 60:
        report.warn(f"{sid}: SKILL.md is only {lines} lines")
    for heading in SKILL_HEADINGS:
        if heading not in headings(text):
            report.error(f"{sid}: SKILL.md missing section {heading}")
    research = section(text, "## Research: context7 and gh_grep")
    for word in ("context7", "gh_grep", "MUST"):
        if word not in research:
            report.error(f"{sid}: research section must mention {word}")
    for name in skill["references"]:
        if f"](references/{name}.md)" not in text:
            report.error(f"{sid}: SKILL.md does not link references/{name}.md")
    check_markdown(main, text, report)

    for name in skill["references"]:
        path = folder / "references" / f"{name}.md"
        if not path.is_file():
            continue
        body = read(path)
        if not body.startswith("# "):
            report.error(f"{sid}/{name}: must start with a level-one title")
        for heading in REFERENCE_HEADINGS:
            if heading not in headings(body):
                report.error(f"{sid}/{name}: missing section {heading}")
        verify = section(body, "## Verify with context7 and gh_grep")
        for word in ("context7", "gh_grep"):
            if word not in verify:
                report.error(f"{sid}/{name}: verify section must mention {word}")
        count = body.count("\n")
        if count < 80:
            report.warn(f"{sid}/{name}: only {count} lines; check depth")
        elif count > 500:
            report.warn(f"{sid}/{name}: {count} lines; consider tightening")
        check_markdown(path, body, report)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--require-all", action="store_true")
    args = parser.parse_args(argv)
    report = Report()
    catalogue = load_catalogue()
    check_catalogue(catalogue, report)
    check_agents(catalogue, load_agent_map(), report)
    check_templates(report)

    import build_prompts
    for path in build_prompts.stale():
        report.error(f"prompts out of date: {path.name} (run scripts/build_prompts.py)")

    ids = {s["id"] for s in catalogue["skills"]}
    present = 0
    for skill in catalogue["skills"]:
        if (SKILL_SOURCE / skill["id"]).is_dir():
            present += 1
            check_skill(skill, report)
        elif args.require_all:
            report.error(f"{skill['id']}: not generated yet")
    for path in SKILL_SOURCE.iterdir():
        if path.is_dir() and path.name not in ids:
            report.error(f"skill-source/{path.name} is not in catalogue.yaml")

    refs = sum(len(s["references"]) for s in catalogue["skills"])
    print(f"catalogue: {len(ids)} skills, {refs} references; generated: {present}")
    return report.show()


if __name__ == "__main__":
    sys.exit(main())
