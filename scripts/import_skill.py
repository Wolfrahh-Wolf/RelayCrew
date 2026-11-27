#!/usr/bin/env python3
"""Import generated skills into skill-source/ and validate them.

    python scripts/import_skill.py reply.txt [more-parts.txt ...]
    python scripts/import_skill.py skill.zip
    add --force to replace files that already exist

Text input uses these blocks:

    <<<FILE: skill-source/<skill>/SKILL.md>>>
    ...content...
    <<<END FILE>>>

Only paths listed in catalogue.yaml are accepted. Input is treated as untrusted
text: nothing in it is executed.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

from common import SKILL_SOURCE, skills_by_id
from validate import Report, check_skill

BLOCK = re.compile(r"^<<<FILE: *(?P<path>[^>\n]+?) *>>>[ \t]*\n(?P<body>.*?)^<<<END FILE>>>[ \t]*$",
                   re.MULTILINE | re.DOTALL)
OPENING = re.compile(r"^<<<FILE:", re.MULTILINE)
ALLOWED = re.compile(r"^skill-source/(?P<skill>[a-z0-9-]+)/(?P<file>SKILL\.md|references/(?P<ref>[a-z0-9-]+)\.md)$")
MAX_BYTES = 400_000


def parse_text(text: str) -> list:
    text = text.replace("\r\n", "\n")
    blocks = [(m.group("path"), m.group("body")) for m in BLOCK.finditer(text)]
    opened = len(OPENING.findall(text))
    if opened != len(blocks):
        raise ValueError(f"{opened} file blocks opened but {len(blocks)} closed; the reply may be truncated")
    return blocks


def parse_zip(path: Path) -> list:
    blocks = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            name = info.filename.replace("\\", "/")
            start = name.find("skill-source/")
            if start < 0:
                raise ValueError(f"unexpected file in zip: {info.filename}")
            if info.file_size > MAX_BYTES:
                raise ValueError(f"file too large: {info.filename}")
            blocks.append((name[start:], archive.read(info).decode("utf-8")))
    return blocks


def resolve(blocks: list) -> dict:
    catalogue = skills_by_id()
    files: dict = {}
    for path, body in blocks:
        match = ALLOWED.match(path)
        if not match:
            raise ValueError(f"path not allowed: {path}")
        skill = catalogue.get(match.group("skill"))
        if skill is None:
            raise ValueError(f"unknown skill: {match.group('skill')}")
        if match.group("ref") and match.group("ref") not in skill["references"]:
            raise ValueError(f"reference not in catalogue: {path}")
        if path in files:
            raise ValueError(f"file supplied twice: {path}")
        if len(body.encode("utf-8")) > MAX_BYTES:
            raise ValueError(f"file too large: {path}")
        files[path] = body.rstrip() + "\n"
    if not files:
        raise ValueError("no files found")
    return files


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    try:
        blocks = []
        for source in args.inputs:
            if source.suffix.lower() == ".zip":
                blocks += parse_zip(source)
            else:
                blocks += parse_text(source.read_text(encoding="utf-8-sig"))
        files = resolve(blocks)
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    root = SKILL_SOURCE.resolve()
    targets = {}
    for relative, body in files.items():
        destination = SKILL_SOURCE / relative.split("/", 1)[1]
        if root not in destination.resolve().parents:
            print(f"error: {relative} escapes skill-source", file=sys.stderr)
            return 1
        if destination.exists() and not args.force:
            print(f"error: {relative} exists; use --force to replace", file=sys.stderr)
            return 1
        targets[destination] = body
    for destination, body in targets.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(body, encoding="utf-8", newline="\n")
        print(f"wrote {destination.relative_to(SKILL_SOURCE.parent).as_posix()}")

    report = Report()
    catalogue = skills_by_id()
    for skill_id in sorted({path.split("/")[1] for path in files}):
        check_skill(catalogue[skill_id], report)
    return report.show()


if __name__ == "__main__":
    sys.exit(main())
