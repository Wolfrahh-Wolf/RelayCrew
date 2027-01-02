#!/usr/bin/env python3
"""Install RelayCrew agents, skills and templates into a project.

    python scripts/sync.py path/to/project
    python scripts/sync.py path/to/project --targets opencode,claude
    python scripts/sync.py path/to/project --skills all
    python scripts/sync.py path/to/project --skills core,webapp-testing
    python scripts/sync.py path/to/project --skills software-dev,quality-security
    python scripts/sync.py path/to/project --check

Generated files are tracked in .agents/relaycrew-manifest.json. A generated file
that was edited by hand is never overwritten or deleted without --force.
Project templates are created only when missing and are never overwritten.
Office skills (docx/pptx/xlsx) fan the shared vendor/office tree out into
scripts/office/ at install time; skill-source keeps one committed copy.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import sys
from pathlib import Path

from common import (ROOT, SKILL_SOURCE, TARGETS, TEMPLATES, load_agent_map,
                    load_catalogue, load_jsonc, render_agent)

MANIFEST = ".agents/relaycrew-manifest.json"
OFFICE_VENDOR = ROOT / "vendor" / "office"
OFFICE_SKILLS = frozenset(("docx-documents", "pptx-presentations", "xlsx-spreadsheets"))
RULE_FILES = {"AGENTS.md", "CLAUDE.md", "opencode.jsonc", ".mcp.json", ".claude/settings.json",
              ".agents/mcp_config.json"}
AGENT_DIRS = {"opencode": ".opencode/agents", "claude": ".claude/agents",
              "antigravity": ".agents/agents"}
TARGET_TEMPLATES = {"opencode": ["opencode.jsonc"],
                    "claude": ["CLAUDE.md", ".mcp.json", ".claude/settings.json"],
                    "antigravity": [".agents/mcp_config.json"]}


def digest(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def safe_path(project: Path, relative: str) -> Path:
    """Resolve a project-relative path, refusing anything that escapes it."""
    destination = project / relative
    resolved = destination.resolve()
    if resolved != project and project not in resolved.parents:
        raise SystemExit(f"error: {relative} resolves outside the project: {resolved}")
    return destination


def group_slug(name: str) -> str:
    """Selection token for a catalogue group: 'Quality & Security' -> 'quality-security'."""
    return "-".join(name.lower().replace("&", " ").split())


def select_skills(spec: str) -> list:
    catalogue = load_catalogue()["skills"]
    by_id = {s["id"]: s for s in catalogue}
    by_group: dict = {}
    for s in catalogue:
        by_group.setdefault(group_slug(s.get("group", "")), []).append(s)
    tokens = [t.strip() for t in spec.split(",") if t.strip()]
    if not tokens:
        raise ValueError("empty --skills selector")
    selected = []
    seen = set()
    for token in tokens:
        if token == "all":
            matches = catalogue
        elif token == "core":
            matches = [s for s in catalogue if s.get("pack", "core") == "core"]
        elif token == "extras":
            matches = [s for s in catalogue if s.get("pack") == "extras"]
        elif token in by_id:
            matches = [by_id[token]]
        elif group_slug(token) in by_group:
            matches = by_group[group_slug(token)]
        else:
            raise ValueError(f"unknown skill, pack, or group: {token}")
        for s in matches:
            if s["id"] not in seen:
                seen.add(s["id"])
                selected.append(s)
    return selected


def desired_files(targets: list, mode: str = "strict", skills_spec: str = "core") -> tuple:
    config = load_agent_map()
    files: dict = {}
    for name, agent in config["agents"].items():
        for target in targets:
            if target in agent.get("targets", TARGETS):
                path = f"{AGENT_DIRS[target]}/{name}.md"
                files[path] = (target, render_agent(config, name, target, mode=mode).encode("utf-8"))

    skill_dirs = []
    if {"opencode", "antigravity"} & set(targets):
        skill_dirs.append((".agents/skills", "shared"))
    if "claude" in targets:
        skill_dirs.append((".claude/skills", "claude"))

    missing = []
    vendor_files = None
    for skill in select_skills(skills_spec):
        source = SKILL_SOURCE / skill["id"]
        if not (source / "SKILL.md").is_file():
            missing.append(skill["id"])
            continue
        for item in sorted(source.rglob("*")):
            if not item.is_file():
                continue
            if item.is_symlink():
                raise SystemExit(f"error: symlink in skill-source: {item}")
            relative = item.relative_to(source).as_posix()
            for directory, owner in skill_dirs:
                files[f"{directory}/{skill['id']}/{relative}"] = (owner, item.read_bytes())
        if skill["id"] in OFFICE_SKILLS:
            if vendor_files is None:
                if not OFFICE_VENDOR.is_dir():
                    raise SystemExit(f"error: missing shared office vendor tree: {OFFICE_VENDOR}")
                vendor_files = {p.relative_to(OFFICE_VENDOR).as_posix(): p.read_bytes()
                                for p in sorted(OFFICE_VENDOR.rglob("*")) if p.is_file()}
            for relative, data in vendor_files.items():
                for directory, owner in skill_dirs:
                    files[f"{directory}/{skill['id']}/scripts/office/{relative}"] = (owner, data)
    return files, missing


def owners_for(targets: list) -> set:
    owners = set(targets)
    if {"opencode", "antigravity"} & set(targets):
        owners.add("shared")
    return owners


def load_manifest(project: Path) -> dict:
    path = safe_path(project, MANIFEST)
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))["files"]


def template_paths(targets: list) -> list:
    target_specific = {p for paths in TARGET_TEMPLATES.values() for p in paths}
    shared = [p.relative_to(TEMPLATES).as_posix() for p in TEMPLATES.rglob("*") if p.is_file()]
    wanted = [p for p in shared if p not in target_specific]
    for target in targets:
        wanted.extend(TARGET_TEMPLATES[target])
    return sorted(wanted)


def dangling_default_agent(project: Path, targets: list):
    """Return a warning string when a kept opencode.jsonc default_agent
    references an agent this run will not render — e.g. left dangling by an
    agent rename or removal (orchestrator -> lead). Rule files are never
    overwritten, so we surface the breakage instead of shipping it silently."""
    if "opencode" not in targets:
        return None
    config_path = safe_path(project, "opencode.jsonc")
    if not config_path.is_file():
        return None
    try:
        default_agent = load_jsonc(config_path).get("default_agent")
    except ValueError:
        return None
    if not default_agent:
        return None
    rendered = {name for name, agent in load_agent_map()["agents"].items()
                if "opencode" in agent.get("targets", TARGETS)}
    if default_agent not in rendered:
        return (f"opencode.jsonc default_agent '{default_agent}' is not an opencode agent this run "
                f"renders — it will dangle after install; set it to one of: {', '.join(sorted(rendered))}")
    return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path)
    parser.add_argument("--targets", default="opencode",
                        help="comma separated: opencode,claude,antigravity (default: opencode)")
    parser.add_argument("--skills", default="core",
                        help="core (default), all, extras, a group (e.g. software-dev), or comma-separated skill IDs/packs")
    parser.add_argument("--mode", choices=["strict", "autonomous"], default="autonomous",
                        help="permission mode: autonomous (auto-allow routine local shell/tests, ask on push/publish/external) or strict (ask on all shell outside whitelist)")
    parser.add_argument("--check", action="store_true", help="report differences, write nothing")
    parser.add_argument("--force", action="store_true", help="overwrite locally edited generated files")
    parser.add_argument("--no-templates", action="store_true", help="do not create missing project files")
    parser.add_argument("--diff-templates", action="store_true",
                        help="print unified diff for existing rule files that differ from templates")
    args = parser.parse_args(argv)

    targets = [t.strip() for t in args.targets.split(",") if t.strip()]
    unknown = set(targets) - set(TARGETS)
    if not targets or unknown:
        parser.error(f"invalid targets: {', '.join(sorted(unknown)) or '(none)'}")
    project = args.project.resolve()
    if project == ROOT or ROOT in project.parents:
        parser.error("choose a project outside the RelayCrew repository")
    if not project.is_dir():
        parser.error(f"project directory does not exist: {project}")

    try:
        files, missing = desired_files(targets, mode=args.mode, skills_spec=args.skills)
    except ValueError as problem:
        parser.error(str(problem))
    manifest = load_manifest(project)
    changes, conflicts = [], []
    updated = dict(manifest)

    for relative, (owner, data) in sorted(files.items()):
        destination = safe_path(project, relative)
        new_hash = digest(data)
        if destination.exists():
            current = digest(destination.read_bytes())
            if current == new_hash:
                updated[relative] = {"owner": owner, "hash": new_hash}
                continue
            if manifest.get(relative, {}).get("hash") != current and not args.force:
                conflicts.append(relative)
                continue
            changes.append(("update", relative))
        else:
            changes.append(("create", relative))
        if not args.check:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
        updated[relative] = {"owner": owner, "hash": new_hash}

    owners = owners_for(targets)
    for relative, entry in sorted(manifest.items()):
        if relative in files or entry["owner"] not in owners:
            continue
        destination = safe_path(project, relative)
        if destination.exists():
            if digest(destination.read_bytes()) != entry["hash"] and not args.force:
                conflicts.append(relative)
                continue
            changes.append(("remove", relative))
            if not args.check:
                destination.unlink()
        updated.pop(relative, None)

    if not args.no_templates:
        for relative in template_paths(targets):
            destination = safe_path(project, relative)
            if destination.exists():
                if (relative in RULE_FILES
                        and digest(destination.read_bytes()) != digest((TEMPLATES / relative).read_bytes())):
                    old = destination.read_text(encoding="utf-8", errors="replace").splitlines()
                    new = (TEMPLATES / relative).read_text(encoding="utf-8").splitlines()
                    diff = list(difflib.unified_diff(
                        old, new, fromfile=f"project/{relative}", tofile=f"templates/project/{relative}", lineterm=""
                    ))
                    diff_lines = sum(
                        1 for line in diff
                        if (line.startswith("+") and not line.startswith("+++"))
                        or (line.startswith("-") and not line.startswith("---"))
                    )
                    print(f"note: kept existing {relative} ({diff_lines} line(s) differ from templates/project/{relative})")
                    if args.diff_templates:
                        for line in diff:
                            print(line)
                continue
            if relative == "opencode.jsonc" and (project / "opencode.json").exists():
                print("note: opencode.json exists; merge templates/project/opencode.jsonc by hand")
                continue
            changes.append(("template", relative))
            if not args.check:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((TEMPLATES / relative).read_bytes())

    if not args.check:
        path = safe_path(project, MANIFEST)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"files": dict(sorted(updated.items()))}, indent=2) + "\n",
                        encoding="utf-8", newline="\n")

    for kind, relative in changes:
        print(f"{'would ' if args.check else ''}{kind}: {relative}")
    for relative in conflicts:
        print(f"conflict (edited locally or not created by RelayCrew): {relative}", file=sys.stderr)
    warning = dangling_default_agent(project, targets)
    if warning:
        print(f"warn: {warning}", file=sys.stderr)
    if missing:
        print(f"note: {len(missing)} skills not yet in skill-source: {', '.join(missing)}")
    print(f"{len(changes)} change(s), {len(conflicts)} conflict(s)")
    if conflicts or (args.check and changes):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
