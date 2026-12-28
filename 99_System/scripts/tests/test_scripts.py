#!/usr/bin/env python3
"""Unit tests for NoteFlowOS helper scripts (Python 3 stdlib only)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import check_vault  # noqa: E402
import sync_skills  # noqa: E402


def write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, check=True)


class TestScripts(unittest.TestCase):
    def _make_vault(self, root: Path) -> None:
        write(root / "20_Projects/00_Index.md", "---\ntype: system\ncreated: 2026-12-29\n---\n# Projects\n- [[Demo]]\n")
        write(root / "30_Wiki/00_Index.md", "---\ntype: system\ncreated: 2026-12-29\n---\n# Wiki\n- [[Term]]\n- [[DeepDive]]\n")
        write(root / "40_Sources/00_Index.md", "---\ntype: system\ncreated: 2026-12-29\n---\n# Sources\n")
        write(root / "20_Projects/Demo/Demo.md", "---\ntype: project\nstatus: active\narea: personal\ncreated: 2026-12-29\n---\n# Demo\nSee [[Term]] and [[Orig]].\n")
        write(root / "30_Wiki/Concepts/Term.md", "---\ntype: concept\ncreated: 2026-12-29\ntags: [core]\n---\n# Term\nRelated: [[DeepDive]]\n")
        write(root / "30_Wiki/Articles/DeepDive.md", "---\ntype: article\ncreated: 2026-12-29\ntags: [core]\n---\n# DeepDive\nLinks [[Term]].\n\n## Sources\n- [[Orig]]\n")
        write(root / "40_Sources/Topic/Orig.md", "---\ntype: source\ncreated: 2026-12-29\n---\n# Orig\nExternal reference.\n")

    def test_clean_vault_passes_strict(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_vault(root)
            write(root / "20_Projects/Demo/files/scratch.md", "Raw scratch without frontmatter")
            (root / "20_Projects/SubRepo/.git").mkdir(parents=True)
            write(root / "20_Projects/SubRepo/notes.md", "Inside nested repo")
            self.assertEqual(check_vault.main(["--root", str(root), "--all", "--strict"]), 0)

    def test_catches_metadata_links_and_source_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_vault(root)
            write(root / "20_Projects/Demo/Bad.md", '---\ntype: "project"\ndate: 2026-12-29\nstatus: completed\narea: "[[Demo]]"\n---\n\n# Bad\n[[../30_Wiki/Concepts/Term]] [[WrongDir/Term]]\n')
            write(root / "40_Sources/Topic/Mutated.md", "---\ntype: source\ncreated: 2026-12-29\n---\n## 已编译\n")
            issues, summary = check_vault.run_all(root, [])
            codes = {i.code for i in issues}
            self.assertGreater(summary["errors"], 0)
            for expected in ("blank_line_after_frontmatter", "quoted_type", "date_instead_of_created", "invalid_status", "area_wikilink", "relative_parent_link", "dead_link", "source_backwrite"):
                self.assertIn(expected, codes)

    def test_staged_grandfathers_existing_blocks_new(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_vault(root)
            legacy = write(root / "20_Projects/Demo/Old.md", "---\ntype: project\ncreated: 2026-01-01\nstatus: completed\n---\n# Old\nBody.\n")
            git(root, "init")
            git(root, "config", "user.email", "test@example.com")
            git(root, "config", "user.name", "Test")
            git(root, "add", ".")
            git(root, "commit", "-m", "init")

            legacy.write_text("---\ntype: project\ncreated: 2026-01-01\nstatus: completed\n---\n# Old\nUpdated.\n", encoding="utf-8")
            git(root, "add", "20_Projects/Demo/Old.md")
            self.assertEqual(check_vault.main(["--root", str(root), "--staged"]), 0)

            write(root / "20_Projects/Demo/NewBad.md", "---\ntype: project\ncreated: YYYY-MM-DD\nstatus: active\n---\n# New\n")
            git(root, "add", "20_Projects/Demo/NewBad.md")
            self.assertEqual(check_vault.main(["--root", str(root), "--staged"]), 1)

    def test_sync_skills_relative_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write(root / "99_System/skills/ask/SKILL.md", "---\nname: ask\ndescription: Vault Q&A.\n---\n# Ask\n")
            self.assertEqual(sync_skills.main(["--root", str(root), "--apply"]), 0)
            link = root / ".agents/skills/ask"
            self.assertTrue(link.is_symlink())
            self.assertFalse(os.path.isabs(os.readlink(link)))
            self.assertEqual(sync_skills.main(["--root", str(root), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
