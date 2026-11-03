#!/usr/bin/env python3
"""Inventory Markdown assets and check repository-relative links without network access."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
ENTRIES = (
    "README.md", "AGENTS.md", "docs/INDEX.md", "docs/AGENTS.md",
    "docs/user-guide/INDEX.md", "docs/real_deployment/INDEX.md",
    "docs/thesis/INDEX.md", "docs/handover/HANDOVER.md",
)


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)


def commit_map() -> dict[str, str]:
    result: dict[str, str] = {}
    commit = ""
    for line in git("log", "--name-only", "--format=COMMIT %H", "--", "*.md").splitlines():
        if line.startswith("COMMIT "):
            commit = line.removeprefix("COMMIT ")
        elif line.endswith(".md") and line not in result:
            result[line] = commit
    return result


def paths() -> list[str]:
    current = set(git("ls-files", "-co", "--exclude-standard", "--", "*.md").splitlines())
    # docs_old is intentionally ignored by Git, yet its local history needs
    # inventory and per-file comparison before any cleanup decision.
    current.update(str(path.relative_to(ROOT)) for path in (ROOT / "docs_old").rglob("*.md"))
    return sorted(current)


def classification(path: str, exists: bool) -> tuple[str, str, str | None, str]:
    if not exists:
        return "UNRESOLVED", "preserve parallel-session deletion; inspect before commit", "docs/INDEX.md", "tracked path absent in current worktree"
    if path == "docs_old/01_getting_started/02_quick_install.md":
        return "HISTORICAL", "knowledge migrated; retain ignored source locally", "docs/user-guide/00_install.md", "old commands have unverified and unsafe assumptions"
    if path.startswith((".trae/", "docs/thesis/paper/")):
        return "HISTORICAL", "retain with date and scope", "docs/INDEX.md", "historical research or agent material"
    if path.startswith("docs_old/"):
        return "HISTORICAL", "retain locally pending comparison", "docs/INDEX.md", "ignored prior documentation"
    if path in ENTRIES or path == "docs/user-guide/00_install.md":
        return "CANONICAL", "maintain", None, "designated current entry"
    if path.startswith(("docs/", "thuthesis/", "real_experiments/", "PPT制作/")):
        return "SUPPLEMENT", "retain and link from task entry where applicable", "docs/INDEX.md", "topic or evidence record"
    return "UNRESOLVED", "review owner and relevance before cleanup", None, "not classified by current entry rules"


def references(source: Path, content: str) -> list[dict]:
    result = []
    for match in LINK.finditer(content):
        raw = match.group(1).strip().split(" ", 1)[0].strip("<>")
        if not raw:
            continue
        if raw.startswith("#"):
            kind, target, exists = "anchor", raw, True
        else:
            parsed = urlsplit(raw)
            if parsed.scheme == "file":
                kind, target, exists = "local_external", raw, None
            elif parsed.scheme or raw.startswith("//"):
                kind, target, exists = "external", raw, None
            else:
                target_path = unquote(parsed.path)
                candidate = (source.parent / target_path).resolve()
                target = str(candidate.relative_to(ROOT)) if candidate.is_relative_to(ROOT) else str(candidate)
                exists = candidate.exists()
                kind = "internal" if candidate.is_relative_to(ROOT) else "local_external"
        result.append({"raw": raw, "kind": kind, "target": target, "exists": exists})
    return result


def inventory() -> list[dict]:
    commits = commit_map()
    result = []
    for path in paths():
        source = ROOT / path
        exists = source.is_file()
        content = source.read_text(encoding="utf-8", errors="replace") if exists else ""
        title = next((line.lstrip("# ").strip() for line in content.splitlines() if line.startswith("# ")), "")
        status, action, canonical, reason = classification(path, exists)
        owner = path.split("/", 1)[0] if "/" in path else "root"
        result.append({
            "path": path, "title": title, "purpose": title,
            "owner_scope": owner, "last_commit": commits.get(path),
            "last_verified": None, "references": references(source, content),
            "canonical_target": canonical, "status": status,
            "action": action, "reason": reason,
        })
    return result


def compare_docs_old() -> list[dict]:
    result = []
    for path in git("ls-files", "docs_new").splitlines():
        if not path.endswith(".md"):
            continue
        old_path = path.replace("docs_new/", "docs_old/", 1)
        old = ROOT / old_path
        source = subprocess.check_output(["git", "-C", str(ROOT), "show", f"HEAD:{path}"])
        actual = old.read_bytes() if old.is_file() else None
        normalized = lambda data: data.replace(b"\r\n", b"\n")
        result.append({
            "tracked_source_at_head": path, "local_old_path": old_path,
            "source_sha256": hashlib.sha256(source).hexdigest(),
            "old_sha256": hashlib.sha256(actual).hexdigest() if actual is not None else None,
            "classification": ("MISSING" if actual is None else "BYTE_IDENTICAL" if actual == source
                               else "LINE_ENDINGS_ONLY" if normalized(actual) == normalized(source)
                               else "CONTENT_DIFFERENT"),
            "action": "inspect current docs before deletion; preserve source in Git history",
        })
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check-entries", action="store_true")
    parser.add_argument("--check-active", action="store_true")
    parser.add_argument("--check-all", action="store_true")
    args = parser.parse_args()
    assets = inventory()
    broken = [
        {"source": item["path"], "target": ref["target"], "raw": ref["raw"], "status": item["status"]}
        for item in assets for ref in item["references"]
        if ref["kind"] == "internal" and ref["exists"] is False
    ]
    active = [item for item in broken if item["status"] not in ("HISTORICAL", "UNRESOLVED")]
    report = {"asset_count": len(assets), "broken_internal_links": broken,
              "broken_active_internal_links": active,
              "broken_historical_or_unresolved_links": [item for item in broken if item not in active],
              "external_links_unchecked": sum(ref["kind"] == "external" for item in assets for ref in item["references"]),
              "legacy_file_links": sum(ref["kind"] == "local_external" for item in assets for ref in item["references"])}
    if args.write:
        dest = ROOT / "docs/handover"
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "ASSET_INDEX.json").write_text(json.dumps(assets, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (dest / "DOC_LINK_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (dest / "DOCS_OLD_COMPARISON.json").write_text(
            json.dumps(compare_docs_old(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    scope = set(ENTRIES) if args.check_entries else None
    relevant = [item for item in broken if (scope is None or item["source"] in scope)
                and (not args.check_active or item in active)]
    print(f"assets={len(assets)} broken_all={len(broken)} broken_active={len(active)} broken_in_scope={len(relevant)}")
    for item in relevant[:50]:
        print(f"{item['source']}: {item['raw']} -> {item['target']}")
    return 1 if (args.check_entries or args.check_active or args.check_all) and relevant else 0


if __name__ == "__main__":
    raise SystemExit(main())
