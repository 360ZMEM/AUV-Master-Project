#!/usr/bin/env python3
"""Create reviewable, compilable single-file AUV text from the chaptered sources.

The generated files are independent editing copies.  Ordinary ``make *-single``
never regenerates them, so an editor's changes cannot be silently overwritten.
Run this script with --write to create a missing copy, or with --force to replace
one intentionally after reviewing the differences.
"""

from __future__ import annotations

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
THESIS_DIR = ROOT / "thuthesis"
SPECS = {
    "thesis": {
        "entry": "auv-thesis.tex",
        "output": "auv-thesis-single.tex",
        "inline": [
            "data/auv-abstract",
            "data/auv-denotation",
            *(f"data/auv-chap{i:02d}" for i in range(1, 7)),
            "data/auv-appendix-a",
        ],
    },
    "middle": {
        "entry": "auv-middle-defense.tex",
        "output": "auv-middle-defense-single.tex",
        "inline": [
            "middle/overview",
            "middle/chap01-background",
            "middle/chap02-design",
            "middle/chap03-magnetic",
            "middle/chap04-systems",
            "middle/chap05-discussion",
            "middle/chap06-plan",
            "middle/round2-update",
        ],
    },
}


def replace_once(text: str, old: str, new: str, description: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"Expected one {description}; found {count}")
    return text.replace(old, new, 1)


def render(kind: str) -> str:
    spec = SPECS[kind]
    text = (THESIS_DIR / spec["entry"]).read_text(encoding="utf-8")
    if kind == "middle":
        # The smoke-only branch is not part of the report's substantive text.
        smoke_and_body = (
            "\\ifdefined\\MiddleSmoke\n"
            "  \\tableofcontents\n"
            "  \\mainmatter\n"
            "  \\input{middle/format-smoke}\n"
            "\\else\n"
            "  \\input{middle/overview}\n"
            "  \\tableofcontents\n"
            "  \\mainmatter\n"
            "  \\input{middle/chap01-background}\n"
            "  \\input{middle/chap02-design}\n"
            "  \\input{middle/chap03-magnetic}\n"
            "  \\input{middle/chap04-systems}\n"
            "  \\input{middle/chap05-discussion}\n"
            "  \\input{middle/chap06-plan}\n"
            "\\fi"
        )
        body = (
            "\\input{middle/overview}\n"
            "\\tableofcontents\n"
            "\\mainmatter\n"
            "\\input{middle/chap01-background}\n"
            "\\input{middle/chap02-design}\n"
            "\\input{middle/chap03-magnetic}\n"
            "\\input{middle/chap04-systems}\n"
            "\\input{middle/chap05-discussion}\n"
            "\\input{middle/chap06-plan}"
        )
        text = replace_once(text, smoke_and_body, body, "middle smoke/body branch")
        text = replace_once(
            text,
            "\\ifdefined\\MiddleSmoke\\else\n"
            "  \\input{middle/round2-update}\n"
            "\\fi",
            "\\input{middle/round2-update}",
            "middle round-two branch",
        )
        text = replace_once(
            text,
            "\\documentclass[degree=master,degree-type=professional,fontset=fandol]{thuthesis}",
            "\\def\\MiddleSchool{1}\n"
            "\\documentclass[degree=master,degree-type=professional,fontset=fandol]{thuthesis}",
            "school format selection",
        )
    for relative in spec["inline"]:
        source = THESIS_DIR / f"{relative}.tex"
        content = source.read_text(encoding="utf-8").rstrip("\n")
        if "\\endinput" in content:
            raise ValueError(f"Cannot safely inline \\endinput in {source}")
        replacement = (
            f"\n% BEGIN INLINE {relative}.tex\n"
            f"{content}\n"
            f"% END INLINE {relative}.tex\n"
        )
        text = replace_once(text, f"\\input{{{relative}}}", replacement, relative)
    header = (
        "% Single-file editing copy of the substantive report text.\n"
        f"% Initially assembled from {spec['entry']} by tools/generate_single_tex.py.\n"
        "% Edit this file directly for the *-single target. Chaptered targets stay independent.\n"
        "% Run from thuthesis/ or through the repository root Makefile.\n"
    )
    return header + text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=SPECS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="create a missing single-file copy")
    mode.add_argument("--force", action="store_true", help="replace an existing copy deliberately")
    mode.add_argument("--check", action="store_true", help="compare an unchanged copy to current chapters")
    args = parser.parse_args()
    output = THESIS_DIR / SPECS[args.kind]["output"]
    expected = render(args.kind)
    if args.check:
        if not output.is_file() or output.read_text(encoding="utf-8") != expected:
            parser.error(f"{output} differs from chaptered sources; review before refreshing")
        print(f"PASS: {output} matches the chaptered source at generation time")
    else:
        if output.exists() and not args.force:
            parser.error(f"{output} exists; use --force only after reviewing its edits")
        output.write_text(expected, encoding="utf-8")
        print(f"Wrote {output}")


if __name__ == "__main__":
    main()
