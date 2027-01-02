#!/usr/bin/env python3
"""Check that catalogue, agents, platform map, templates and skills agree.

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

EXPECTED_AGENTS = {"lead", "architect", "implementer", "tester", "reviewer",
                   "security-auditor", "debugger"}
SPECIALIST_HEADINGS = ["## When to use", "## Inputs", "## Skills", "## Research: context7 and gh_grep",
                       "## Workflow", "## Boundaries", "## Report", "## Safety"]
SKILL_HEADINGS = ["## When to use", "## Do not use for", "## References", "## Standards", "## Verification"]
SECRETS = re.compile(r"AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{36}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
LINK = re.compile(r"\]\((?!https?://|mailto:|#)([^)\s]+)\)")
FENCE = re.compile(r"^(`{3,}|~{3,}).*?^\1[ \t]*$", re.MULTILINE | re.DOTALL)
PLACEHOLDER = re.compile(r"\b(TBD|lorem ipsum)\b|\[TODO\b", re.IGNORECASE)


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
    match = re.search(rf"^{re.escape(title)}[ \t]*$\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    # Strip a trailing ## heading that the lookahead consumed
    if match:
        body = match.group(1)
        end = re.search(r"\n## ", body)
        if end:
            body = body[:end.start()]
        return body.rstrip("\n")
    return ""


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
        if not description.startswith("Use ") or len(description) > 350 or any(c in description for c in '"<>'):
            report.error(f"catalogue: {sid} description must start 'Use ', be <= 350 chars, no quotes or angle brackets")
        unknown = set(skill["agents"]) - EXPECTED_AGENTS
        if unknown:
            report.error(f"catalogue: {sid} lists unknown agents {sorted(unknown)}")
        if not skill["references"] or not skill["excludes"]:
            report.error(f"catalogue: {sid} needs references and excludes")
        if skill.get("pack", "core") not in ("core", "extras"):
            report.error(f"catalogue: {sid} pack must be 'core' or 'extras'")
        if not str(skill.get("group", "")).strip():
            report.error(f"catalogue: {sid} needs a non-empty group")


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
        if name != "lead":
            for heading in SPECIALIST_HEADINGS:
                if not any(h.startswith(heading) for h in headings(body)):
                    report.error(f"{name}: missing section {heading}")
        listed = set(re.findall(r"`([a-z0-9-]+)`", section(body, "## Skills"))) & set(skills)
        owned_core = {sid for sid, s in skills.items()
                      if name in s["agents"] and s.get("pack", "core") == "core"}
        if listed != owned_core:
            report.error(f"{name}: skills table and core catalogue differ: only in agent "
                         f"{sorted(listed - owned_core)}, only in catalogue {sorted(owned_core - listed)}")
        if not set(agent["core_skills"]) <= owned_core:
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
    for word in ("context7", "gh_grep", "TECH-STACK.md", "security-auditor"):
        if word not in agents_md:
            report.error(f"templates: AGENTS.md is missing {word}")
    for doc in ("TECH-STACK.md", "PRD.md", "ARCHITECTURE.md", "DB.md", "API-CONTRACTS.md",
                "DESIGN.md", "SECURITY.md", "DEPLOYMENT.md", "TASKS.md", "MEMORY.md"):
        if not (TEMPLATES / "docs" / doc).is_file():
            report.error(f"templates: missing docs/{doc}")
    for relative in ("opencode.jsonc", ".mcp.json", ".agents/mcp_config.json", ".claude/settings.json"):
        try:
            load_jsonc(TEMPLATES / relative)
        except (OSError, ValueError) as problem:
            report.error(f"templates: {relative}: {problem}")
    risk_path = TEMPLATES / "risk.yaml"
    if not risk_path.is_file():
        report.error("templates: missing risk.yaml (gate-script config, ADR-0003 D17)")
    else:
        sections = set(re.findall(r"^([A-Za-z0-9_]+):", read(risk_path), re.MULTILINE))
        for required in ("boundary", "sensitive", "protected", "migration", "e2e_flows"):
            if required not in sections:
                report.error(f"templates: risk.yaml missing section: {required}")


def check_markdown(path, text: str, report: Report) -> None:
    label = path.relative_to(SKILL_SOURCE.parent).as_posix()
    if SECRETS.search(text):
        report.error(f"{label}: looks like it contains a secret")
    if PLACEHOLDER.search(text):
        report.warn(f"{label}: possible placeholder text")
    for target in LINK.findall(FENCE.sub("", text)):
        resolved = (path.parent / target.split("#")[0]).resolve()
        if not resolved.exists():
            report.error(f"{label}: broken link {target}")
    # Check backticked cross-references in the Standards section only.
    # Standards is where we put "(`reference-file.md` for details)" style refs.
    # Two patterns exist in the files:
    #   1. Single backtick block with slash: `skill-name/file.md`
    #   2. Two separate backtick blocks: `skill-name`/`file.md`
    standards = section(text, "## Standards")

    def _try_resolve(skill_part, file_part):
        """Return True if the reference can be resolved."""
        # Direct: path/references/file.md (skill-local)
        local = (path.parent / "references" / file_part).resolve()
        if local.exists():
            return True
        # Cross-skill: SKILL_SOURCE/skill_part/file.md
        cross = (SKILL_SOURCE / skill_part / "references" / file_part).resolve()
        if cross.exists():
            return True
        return False

    # Pattern 1: single backtick block containing a slash (e.g. `skill-name/file.md`)
    compound1 = re.compile(r"`([^`/]+/[^`]+\.md)`")
    for m in compound1.finditer(standards):
        full_ref = m.group(1)
        parts = full_ref.split("/", 1)
        if len(parts) != 2:
            continue
        skill_part, file_part = parts
        if full_ref.startswith("docs/"):
            continue
        if skill_part in ("AGENTS", "README", "CHANGELOG"):
            continue
        if any(c in (skill_part + file_part) for c in ("*", "/")):
            continue
        if skill_part in ("and", "or", "use", "aria"):
            continue
        ref = f"{skill_part}/{file_part}"
        if not _try_resolve(skill_part, file_part):
            report.warn(f"{label}: cross-reference `{ref}` does not resolve to an existing file")

    # Pattern 2: two separate backtick blocks with slash between them
    compound2 = re.compile(r"`([^`]+)`/`([^`]+)`")
    for m in compound2.finditer(standards):
        skill_part, file_part = m.group(1), m.group(2)
        ref = f"{skill_part}/{file_part}"
        if not file_part.endswith(".md"):
            continue
        if any(c in (skill_part + file_part) for c in ("*", "/")):
            continue
        if skill_part in ("and", "or", "use", "aria"):
            continue
        if not _try_resolve(skill_part, file_part):
            report.warn(f"{label}: cross-reference `{ref}` does not resolve to an existing file")
    # Standalone .md files in Standards (e.g. `containers-and-envs.md`)
    standalone = re.compile(r"(?:^|(?<=\W))`([^`\s]+\.md)`(?:\W|$)")
    for m in standalone.finditer(standards):
        ref = m.group(1)
        # Skip compound refs (already handled by Pattern 1 above)
        if "/" in ref:
            continue
        if ref.startswith("docs/") or ref in ("AGENTS.md", "README.md", "CHANGELOG.md"):
            continue
        resolved = (path.parent / ref).resolve()
        if not resolved.exists():
            # Try: skill-local reference (references/ref.md)
            local = (path.parent / "references" / ref).resolve()
            if local.exists():
                continue
            if not (SKILL_SOURCE / ref).resolve().exists():
                report.warn(f"{label}: cross-reference `{ref}` does not resolve to an existing file")


def check_skill(skill: dict, report: Report) -> None:
    sid = skill["id"]
    folder = SKILL_SOURCE / sid
    main = folder / "SKILL.md"
    if not main.is_file():
        report.error(f"{sid}: SKILL.md missing")
        return
    expected = {"SKILL.md"} | {f"references/{r}.md" for r in skill["references"]}
    asset_dirs = ("scripts/", "templates/", "assets/", "themes/", "agents/", "eval-viewer/", "canvas-fonts/")
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    for item in sorted(expected - actual):
        report.error(f"{sid}: missing {item}")
    for item in sorted(actual - expected):
        if item.startswith(asset_dirs):
            continue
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
    if lines > 100:
        report.error(f"{sid}: SKILL.md is {lines} lines (limit 100)")
    elif lines > 75:
        report.warn(f"{sid}: SKILL.md is {lines} lines (target <= 75)")
    elif lines < 30:
        report.warn(f"{sid}: SKILL.md is only {lines} lines")
    for heading in SKILL_HEADINGS:
        if heading not in headings(text):
            report.error(f"{sid}: SKILL.md missing section {heading}")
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
        count = body.count("\n")
        if count < 20:
            report.warn(f"{sid}/{name}: only {count} lines; check depth")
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
