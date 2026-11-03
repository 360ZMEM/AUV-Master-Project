#!/usr/bin/env python3
"""Static existence check for authoritative AUV TeX image and Bib references."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "thuthesis"
FILES = sorted((TEX / "data").glob("auv-chap0*.tex")) + sorted((TEX / "data").glob("auv-appendix*.tex"))
IMAGES = re.compile(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}")
CITES = re.compile(r"\\(?:auto|text|paren|super)?cite(?:\[[^]]*\])*\{([^}]+)\}")
KEYS = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")


def main() -> int:
    available = set(KEYS.findall((TEX / "ref/auv-references.bib").read_text(errors="replace")))
    figures = []
    cites = []
    errors = []
    for source in FILES:
        content = source.read_text(errors="replace")
        for name in IMAGES.findall(content):
            figures.append(name)
            image = TEX / name if name.startswith("..") else ROOT / "docs/thesis/figures" / name
            if not image.is_file():
                errors.append(f"{source.relative_to(ROOT)}: missing image {name}")
        for group in CITES.findall(content):
            cites.extend(key.strip() for key in group.split(","))
    for key in sorted(set(cites) - available):
        errors.append(f"missing bibliography key {key}")
    print(f"tex_files={len(FILES)} figure_refs={len(figures)} missing_figures="
          f"{sum('missing image' in line for line in errors)} citation_keys={len(set(cites))} "
          f"missing_keys={sum('bibliography key' in line for line in errors)}")
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
