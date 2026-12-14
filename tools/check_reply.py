#!/usr/bin/env python3
"""Check a code-talk reply or transcript (Markdown) against the marker rules.

Every fenced block has to open with one of:

    # ~talk                 conversation; never ran, in no file
    # ~real: path/to/file   exists on disk; the block is a contiguous excerpt of it
                            (a note in brackets may follow: "(lines 8-50 of 90)")
    # ~ran: the command     word-for-word output of a command that ran

The comment prefix may be any common one (#, //, --, ;, %, /* */, <!-- -->).

    python3 tools/check_reply.py reply.md --root .

Exit status is 0 when nothing is wrong, 1 otherwise. Needs only the standard library.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
MARKER = re.compile(
    r"^\s*(?:#|//|--|;|%|/\*|<!--)\s*~(talk|real|ran)\b"
    r"[\s:]*(.*?)\s*(?:\*/|-->)?\s*$"
)
PATH_NOTE = re.compile(r"^(.*?)\s+\([^()]*\)$")     # "src/money.py  (lines 8-50 of 90)"


@dataclass
class Block:
    line: int          # 1-based line of the opening fence
    lang: str
    body: list[str]
    kind: str = "unmarked"     # talk | real | ran | unmarked
    arg: str = ""              # label, path or command


def parse_blocks(text: str) -> list[Block]:
    blocks: list[Block] = []
    current: Block | None = None
    fence = ""
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if current is None:
            if match:
                fence = match.group(1)
                current = Block(line=number, lang=match.group(2).strip(), body=[])
            continue
        closes = (
            match is not None
            and match.group(1)[0] == fence[0]
            and len(match.group(1)) >= len(fence)
            and not match.group(2).strip()
        )
        if closes:
            blocks.append(current)
            current = None
        else:
            current.body.append(line)
    if current is not None:        # an unclosed fence still counts as a block
        blocks.append(current)

    for block in blocks:
        first = next((line for line in block.body if line.strip()), "")
        marker = MARKER.match(first)
        if marker:
            block.kind = marker.group(1)
            block.arg = (marker.group(2) or "").strip()
            noted = PATH_NOTE.match(block.arg) if block.kind == "real" else None
            if noted:                      # keep the path, drop the bracketed note
                block.arg = noted.group(1).strip()
    return blocks


def _content(block: Block) -> list[str]:
    """The block's lines without its marker line and without blank edges."""
    lines = [line.rstrip() for line in block.body]
    for index, line in enumerate(lines):
        if line.strip():
            lines = lines[index + 1:]
            break
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return lines


def _is_excerpt(needle: list[str], haystack: list[str]) -> bool:
    if not needle:
        return True
    span = len(needle)
    return any(haystack[i:i + span] == needle for i in range(len(haystack) - span + 1))


def check(text: str, root: Path | None = None) -> dict:
    """Return counts and a list of problems. `root` turns on the on-disk checks."""
    blocks = parse_blocks(text)
    problems: list[str] = []

    for block in blocks:
        where = f"line {block.line}"
        if block.kind == "unmarked":
            problems.append(f"{where}: block has no ~talk, ~real or ~ran marker")
        elif block.kind == "ran" and not block.arg:
            problems.append(f"{where}: ~ran names no command")
        elif block.kind == "real":
            if not block.arg:
                problems.append(f"{where}: ~real names no path")
                continue
            if root is None:
                continue
            path = Path(block.arg)
            path = path if path.is_absolute() else root / path
            if not path.is_file():
                problems.append(f"{where}: ~real path does not exist: {block.arg}")
                continue
            on_disk = [line.rstrip() for line in path.read_text().splitlines()]
            if not _is_excerpt(_content(block), on_disk):
                problems.append(f"{where}: block is not a contiguous excerpt of {block.arg}")

    in_code = sum(len("".join(line.split())) for block in blocks for line in block.body)
    total = len("".join(text.split()))
    counts = {kind: sum(block.kind == kind for block in blocks)
              for kind in ("talk", "real", "ran", "unmarked")}
    return {
        "blocks": len(blocks),
        **counts,
        "code_share": round(in_code / total, 3) if total else 0.0,
        "real_paths": [block.arg for block in blocks if block.kind == "real" and block.arg],
        "problems": problems,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("reply", type=Path, help="Markdown file holding the reply or transcript")
    parser.add_argument("--root", type=Path,
                        help="directory that ~real paths are relative to; enables the on-disk checks")
    parser.add_argument("--min-code-share", type=float, default=0.0,
                        help="fail when less than this share of the text is inside blocks (0 to 1)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)

    report = check(args.reply.read_text(), args.root)
    if report["code_share"] < args.min_code_share:
        report["problems"].append(
            f"code share {report['code_share']} is below {args.min_code_share}")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['blocks']} blocks: {report['talk']} talk, {report['real']} real, "
              f"{report['ran']} ran, {report['unmarked']} unmarked; "
              f"code share {report['code_share']}")
        for problem in report["problems"]:
            print(f"  problem: {problem}")
    return 1 if report["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
