#!/usr/bin/env python3
"""Sync `99_System/skills/` into `.agents/skills/` (and optional client folders) with portable relative symlinks."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

CLIENT_MOUNTS = {
    "claude": ".claude/skills",
    "codex": ".codex/skills",
    "cursor": ".cursor/skills",
    "gemini": ".gemini/skills",
}


def discover_skills(root: Path) -> List[Tuple[str, Path, str]]:
    skills_dir = root / "99_System/skills"
    found: List[Tuple[str, Path, str]] = []
    if not skills_dir.exists():
        return found
    for item in sorted(skills_dir.iterdir()):
        if not item.is_dir() or item.name.startswith("."):
            continue
        sm = item / "SKILL.md"
        if not sm.exists():
            continue
        text = sm.read_text(encoding="utf-8", errors="ignore")
        desc = ""
        m = re.search(r"^description\s*:\s*(.+)$", text[:600], re.M)
        if m:
            desc = m.group(1).strip().strip('"').strip("'")
        found.append((item.name, item, desc))
    return found


def render_readme(skills: Sequence[Tuple[str, Path, str]]) -> str:
    lines = [
        "# Skills",
        "",
        "Canonical skill files live here and are symlinked into `.agents/skills/` via `python3 99_System/scripts/sync_skills.py --apply`.",
        "",
        "| Skill | Description |",
        "|---|---|",
    ]
    for name, _, desc in skills:
        safe_desc = desc.replace("|", "\\|")
        lines.append(f"| `/{name}` | {safe_desc} |")
    lines.append("")
    return "\n".join(lines)


def sync_mounts(root: Path, skills: Sequence[Tuple[str, Path, str]], mounts: Sequence[str], apply_changes: bool) -> List[str]:
    errors: List[str] = []
    skill_map = {name: path for name, path, _ in skills}

    for rel_mount in mounts:
        mdir = root / rel_mount
        if apply_changes:
            mdir.mkdir(parents=True, exist_ok=True)
        elif not mdir.exists():
            errors.append(f"Missing skill mount directory: {rel_mount}")
            continue

        existing = {p.name: p for p in mdir.iterdir() if not p.name.startswith(".")} if mdir.exists() else {}
        for name, p in sorted(existing.items()):
            if name not in skill_map:
                if apply_changes:
                    if p.is_symlink():
                        p.unlink()
                    else:
                        errors.append(f"Refused to remove non-symlink entry: {p.relative_to(root).as_posix()}")
                else:
                    errors.append(f"Stale entry in '{rel_mount}': {name}")

        for name, target in sorted(skill_map.items()):
            link = mdir / name
            expected = os.path.relpath(target, mdir)
            if link.is_symlink():
                if os.readlink(link) != expected or not link.exists():
                    if apply_changes:
                        link.unlink()
                        link.symlink_to(expected)
                    else:
                        errors.append(f"Broken or non-relative symlink: {rel_mount}/{name}")
            elif link.exists():
                errors.append(f"Non-symlink conflict at {rel_mount}/{name}")
            else:
                if apply_changes:
                    link.symlink_to(expected)
                else:
                    errors.append(f"Missing symlink: {rel_mount}/{name}")
    return errors


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Sync NoteFlowOS skill symlinks.")
    parser.add_argument("--root", default=".", help="Vault root directory.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply", action="store_true", help="Create/update symlinks and refresh 99_System/skills/README.md.")
    mode.add_argument("--check", action="store_true", help="Verify symlinks and README are in sync.")
    parser.add_argument("--clients", default="", help="Optional extra client mounts (comma-separated: claude,codex,cursor,gemini).")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    mounts = [".agents/skills"]
    for alias in [c.strip().lower() for c in args.clients.split(",") if c.strip()]:
        if alias in CLIENT_MOUNTS and CLIENT_MOUNTS[alias] not in mounts:
            mounts.append(CLIENT_MOUNTS[alias])

    skills = discover_skills(root)
    errors = sync_mounts(root, skills, mounts, apply_changes=args.apply)

    readme_path = root / "99_System/skills/README.md"
    expected_readme = render_readme(skills)
    if args.apply:
        readme_path.write_text(expected_readme, encoding="utf-8")
    elif not readme_path.exists() or readme_path.read_text(encoding="utf-8", errors="ignore").strip() != expected_readme.strip():
        errors.append("99_System/skills/README.md is out of sync; run sync_skills.py --apply.")

    for e in errors:
        print(f"[ERROR] {e}")
    print(f"Skills sync ({'apply' if args.apply else 'check'}): total={len(skills)}, errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
