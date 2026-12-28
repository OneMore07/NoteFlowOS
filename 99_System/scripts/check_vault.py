#!/usr/bin/env python3
"""NoteFlowOS deterministic vault validator (Python 3 stdlib only).

Modes:
  --file <path> [...]   Check specific Markdown file(s).
  --staged              Check Git staged files (grandfathers pre-existing errors, blocks new ones).
  --all                 Full-vault health report (supports --json and --strict).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

VALID_TYPES = {"project", "source", "article", "concept", "inbox", "system", "journal"}
PROJECT_STATUSES = {"active", "paused", "done", "archived"}
VALID_AREAS = {"work", "personal"}

SKIP_DIRS = {
    ".git",
    ".obsidian",
    ".trash",
    ".agents",
    "assets",
    "node_modules",
    ".venv",
    "__pycache__",
}

EXEMPT_BASENAMES = {"README.md", "README_CN.md", "LICENSE"}

WIKILINK_RE = re.compile(r"!?\[\[([^\[\]\n]+?)\]\]")
FENCED_CODE_RE = re.compile(r"```[\s\S]*?```|~~~[\s\S]*?~~~")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SOURCE_BACKWRITE_RE = re.compile(r"(^##\s+已编译\b|^last_indexed\s*:)", re.M)


@dataclass
class Issue:
    severity: str  # ERROR | WARN | LEGACY_WARN
    code: str
    path: str
    message: str

    def signature(self) -> Tuple[str, str]:
        return (self.code, self.message)


def find_nested_git_roots(root: Path) -> List[str]:
    nested: List[str] = []
    for dp, dns, _ in os.walk(root, followlinks=False):
        p = Path(dp)
        if p != root and ".git" in dns:
            nested.append(p.relative_to(root).as_posix())
            dns[:] = []
            continue
        for skip in SKIP_DIRS:
            if skip in dns:
                dns.remove(skip)
    return nested


def is_skipped_path(rel_posix: str, nested_gits: Sequence[str]) -> bool:
    for ng in nested_gits:
        if rel_posix == ng or rel_posix.startswith(ng + "/"):
            return True
    parts = rel_posix.split("/")
    if any(seg in SKIP_DIRS for seg in parts[:-1]):
        return True
    # Project non-note / scratch folders
    if "files" in parts[:-1] and parts[0] == "20_Projects":
        return True
    # Templates and skill definitions use their own frontmatter format
    if rel_posix.startswith("99_System/templates/"):
        return True
    if rel_posix.startswith("99_System/skills/") and parts[-1] != "README.md":
        return True
    return False


def parse_frontmatter(text: str) -> Tuple[Optional[str], Dict[str, str], str, List[Tuple[str, str]]]:
    if not (text.startswith("---\n") or text.startswith("---\r\n")):
        return None, {}, text, []
    lines = text.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return "unclosed", {}, text, [("unclosed_frontmatter", "Frontmatter starts with '---' on line 1 but never closes.")]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    raw_issues: List[Tuple[str, str]] = []
    if end_idx + 1 < len(lines) and lines[end_idx + 1].strip() == "":
        raw_issues.append(("blank_line_after_frontmatter", "Do not leave a blank line immediately after closing '---'."))

    data: Dict[str, str] = {}
    cur_key: Optional[str] = None
    for ln in fm_lines:
        stripped = ln.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", ln)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if v and not (v.startswith('"') or v.startswith("'")):
                v = re.sub(r"\s+#.*$", "", v).strip()
            cur_key = k
            data[k] = v
            if k == "type" and (v.startswith('"') or v.startswith("'")):
                raw_issues.append(("quoted_type", f"Field 'type' must not be quoted: {v}"))
            if k == "area" and "[[" in v:
                raw_issues.append(("area_wikilink", f"Field 'area' must be plain text ('work' or 'personal'), got: {v}"))
            if "{{" in v or "<%" in v or v == "YYYY-MM-DD":
                raw_issues.append(("unreplaced_placeholder", f"Unrendered placeholder in '{k}': {v}"))
        elif ln.startswith("  ") or ln.startswith("\t") or stripped.startswith("-"):
            if cur_key:
                data[cur_key] = (data.get(cur_key, "") + " " + stripped).strip()
        else:
            raw_issues.append(("yaml_syntax", f"Malformed YAML line: {ln}"))

    if "date" in data and "created" not in data:
        raw_issues.append(("date_instead_of_created", "Use 'created: YYYY-MM-DD' instead of 'date:'."))

    return "ok", data, body, raw_issues


def strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCED_CODE_RE.sub("", text))


def build_vault_index(root: Path, nested_gits: Sequence[str]) -> Tuple[Set[str], Dict[str, List[str]], Set[str], Set[str]]:
    md_rel_noext: Set[str] = set()
    md_stems: Dict[str, List[str]] = defaultdict(list)
    all_files_rel: Set[str] = set()
    all_files_names: Set[str] = set()

    for dp, dns, fns in os.walk(root, followlinks=False):
        p = Path(dp)
        for skip in SKIP_DIRS:
            if skip in dns:
                dns.remove(skip)
        rel_dir = p.relative_to(root).as_posix()
        if rel_dir != "." and any(rel_dir == ng or rel_dir.startswith(ng + "/") for ng in nested_gits):
            dns[:] = []
            continue
        for fn in fns:
            if fn == ".DS_Store":
                continue
            rel = (p / fn).relative_to(root).as_posix()
            all_files_rel.add(rel)
            all_files_names.add(fn)
            if fn.endswith(".md") and not is_skipped_path(rel, nested_gits):
                md_rel_noext.add(rel[:-3])
                md_stems[fn[:-3]].append(rel)
    return md_rel_noext, md_stems, all_files_rel, all_files_names


def resolve_wikilink(target: str, md_rel_noext: Set[str], md_stems: Dict[str, List[str]], all_files_rel: Set[str], all_files_names: Set[str]) -> Tuple[bool, List[str], Optional[str]]:
    clean = target.split("|")[0].split("#")[0].strip()
    if not clean:
        return True, [], None
    t_noext = clean[:-3] if clean.endswith(".md") else clean
    if t_noext in md_rel_noext:
        return True, [t_noext + ".md"], None
    if clean in all_files_rel:
        return True, [clean] if clean.endswith(".md") else [], None
    if t_noext in md_stems:
        return True, list(md_stems[t_noext]), None
    if clean in all_files_names:
        return True, [], None
    for r in all_files_rel:
        if r.endswith("/" + clean) or r.endswith("/" + t_noext + ".md"):
            return True, [r] if r.endswith(".md") else [], None
    hint = None
    if "/" in t_noext:
        stem = Path(t_noext).name
        if stem in md_stems:
            hint = f"file exists at {', '.join(md_stems[stem])}"
    return False, [], hint


def validate_note(
    rel_posix: str,
    text: str,
    md_rel_noext: Set[str],
    md_stems: Dict[str, List[str]],
    all_files_rel: Set[str],
    all_files_names: Set[str],
) -> Tuple[List[Issue], List[str]]:
    issues: List[Issue] = []
    resolved_targets: List[str] = []
    basename = Path(rel_posix).name
    if basename in EXEMPT_BASENAMES:
        return issues, resolved_targets

    state, fm, body, fm_issues = parse_frontmatter(text)
    if state is None:
        issues.append(Issue("ERROR", "missing_frontmatter", rel_posix, "Missing YAML frontmatter starting on line 1 ('---')."))
        return issues, resolved_targets
    if state == "unclosed":
        for code, msg in fm_issues:
            issues.append(Issue("ERROR", code, rel_posix, msg))
        return issues, resolved_targets

    for code, msg in fm_issues:
        issues.append(Issue("ERROR", code, rel_posix, msg))

    t_val = fm.get("type", "").strip().strip('"').strip("'")
    if not t_val:
        issues.append(Issue("ERROR", "missing_type", rel_posix, "Missing required field 'type'."))
    elif t_val not in VALID_TYPES:
        issues.append(Issue("ERROR", "invalid_type", rel_posix, f"Unknown type '{t_val}'. Allowed: {sorted(VALID_TYPES)}"))

    cr_val = fm.get("created", "").strip().strip('"').strip("'")
    if not cr_val:
        issues.append(Issue("ERROR", "missing_created", rel_posix, "Missing required field 'created' (YYYY-MM-DD)."))
    elif not DATE_RE.match(cr_val):
        issues.append(Issue("ERROR", "invalid_created_format", rel_posix, f"Field 'created' must be YYYY-MM-DD, got: '{cr_val}'"))

    if t_val == "project":
        st_val = fm.get("status", "").strip().strip('"').strip("'")
        if not st_val:
            issues.append(Issue("ERROR", "missing_status", rel_posix, "Project notes require 'status' (active | paused | done | archived)."))
        elif st_val not in PROJECT_STATUSES:
            issues.append(Issue("ERROR", "invalid_status", rel_posix, f"Invalid project status '{st_val}'. Allowed: {sorted(PROJECT_STATUSES)}"))

    area_val = fm.get("area", "").strip().strip('"').strip("'")
    if area_val and "[[" not in area_val and area_val not in VALID_AREAS:
        issues.append(Issue("ERROR", "invalid_area", rel_posix, f"Field 'area' must be 'work' or 'personal', got: '{area_val}'"))

    if rel_posix.startswith("40_Sources/") and not basename.startswith("00_"):
        if SOURCE_BACKWRITE_RE.search(text):
            issues.append(Issue("ERROR", "source_backwrite", rel_posix, "40_Sources/ is append-only; do not write back compilation markers."))

    if rel_posix.startswith("30_Wiki/Articles/") and not basename.startswith("00_"):
        if not re.search(r"^##\s+(Sources|来源|References|参考)\b", body, re.M):
            issues.append(Issue("WARN", "missing_wiki_sources", rel_posix, "Wiki articles should include a '## Sources' (or '## 来源') section."))

    for raw in WIKILINK_RE.findall(strip_code(body)):
        target = raw.split("|")[0].split("#")[0].strip()
        if not target or "{{" in target:
            continue
        if target.startswith("../"):
            issues.append(Issue("ERROR", "relative_parent_link", rel_posix, f"Avoid fragile relative link '{target}'; use short name or vault-root path."))
            continue
        ok, targets, hint = resolve_wikilink(target, md_rel_noext, md_stems, all_files_rel, all_files_names)
        if not ok:
            msg = f"Dead wikilink '[[{target}]]'" + (f" ({hint})" if hint else "")
            issues.append(Issue("ERROR", "dead_link", rel_posix, msg))
        else:
            resolved_targets.extend(targets)

    return issues, resolved_targets


def git_cmd(root: Path, args: Sequence[str]) -> Tuple[int, str]:
    proc = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True)
    return proc.returncode, proc.stdout


def run_staged(root: Path, nested_gits: Sequence[str]) -> List[Issue]:
    rc, out = git_cmd(root, ["diff", "--cached", "--name-status", "--diff-filter=ACM"])
    if rc != 0:
        return [Issue("ERROR", "git_error", ".", "Failed to read git staged files. Is this a git repository?")]
    staged = []
    for line in out.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if parts[-1].endswith(".md"):
            staged.append((parts[0], parts[-1]))
    if not staged:
        return []

    md_rel_noext, md_stems, all_files_rel, all_files_names = build_vault_index(root, nested_gits)
    for _, rel in staged:
        if not is_skipped_path(rel, nested_gits):
            md_rel_noext.add(rel[:-3])
            stem = Path(rel).stem
            if rel not in md_stems[stem]:
                md_stems[stem].append(rel)
            all_files_rel.add(rel)
            all_files_names.add(Path(rel).name)

    results: List[Issue] = []
    for status, rel in staged:
        if is_skipped_path(rel, nested_gits):
            continue
        rc_new, new_text = git_cmd(root, ["show", f":{rel}"])
        if rc_new != 0:
            continue
        new_issues, _ = validate_note(rel, new_text, md_rel_noext, md_stems, all_files_rel, all_files_names)
        head_sigs: Set[Tuple[str, str]] = set()
        if not status.startswith("A"):
            rc_old, old_text = git_cmd(root, ["show", f"HEAD:{rel}"])
            if rc_old == 0:
                old_issues, _ = validate_note(rel, old_text, md_rel_noext, md_stems, all_files_rel, all_files_names)
                head_sigs = {i.signature() for i in old_issues}
        for iss in new_issues:
            if iss.severity == "ERROR" and iss.signature() in head_sigs:
                results.append(Issue("LEGACY_WARN", iss.code, iss.path, f"[existing] {iss.message}"))
            else:
                results.append(iss)
    return results


def run_all(root: Path, nested_gits: Sequence[str]) -> Tuple[List[Issue], dict]:
    md_rel_noext, md_stems, all_files_rel, all_files_names = build_vault_index(root, nested_gits)
    all_issues: List[Issue] = []
    in_degree: Dict[str, int] = defaultdict(int)
    wiki_notes: List[str] = []
    checked = 0

    for dp, dns, fns in os.walk(root, followlinks=False):
        p = Path(dp)
        for skip in SKIP_DIRS:
            if skip in dns:
                dns.remove(skip)
        rel_dir = p.relative_to(root).as_posix()
        if rel_dir != "." and any(rel_dir == ng or rel_dir.startswith(ng + "/") for ng in nested_gits):
            dns[:] = []
            continue
        for fn in sorted(fns):
            if not fn.endswith(".md"):
                continue
            rel = (p / fn).relative_to(root).as_posix()
            if is_skipped_path(rel, nested_gits):
                continue
            try:
                text = (p / fn).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            checked += 1
            f_issues, targets = validate_note(rel, text, md_rel_noext, md_stems, all_files_rel, all_files_names)
            all_issues.extend(f_issues)
            for tgt in targets:
                if tgt != rel:
                    in_degree[tgt] += 1
            if rel.startswith("30_Wiki/") and fn not in EXEMPT_BASENAMES and not fn.startswith("00_"):
                wiki_notes.append(rel)

    for wrel in wiki_notes:
        if in_degree[wrel] == 0:
            all_issues.append(Issue("WARN", "wiki_orphan", wrel, "Wiki note has no incoming links."))

    dup_groups = 0
    for stem, rels in sorted(md_stems.items()):
        filtered = [r for r in rels if Path(r).name not in EXEMPT_BASENAMES and not Path(r).name.startswith("00_")]
        if len(filtered) > 1:
            dup_groups += 1
            all_issues.append(Issue("WARN", "duplicate_stem", filtered[0], f"Duplicate note name '{stem}' in: {', '.join(filtered)}"))

    summary = {
        "checked_files": checked,
        "errors": sum(1 for i in all_issues if i.severity == "ERROR"),
        "warnings": sum(1 for i in all_issues if i.severity == "WARN"),
        "legacy_warnings": sum(1 for i in all_issues if i.severity == "LEGACY_WARN"),
        "duplicate_names": dup_groups,
    }
    return all_issues, summary


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="NoteFlowOS vault validator (Python 3 stdlib only).")
    parser.add_argument("--root", default=".", help="Vault root directory.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--file", nargs="+", help="Validate specific Markdown file(s).")
    mode.add_argument("--staged", action="store_true", help="Validate Git staged Markdown files.")
    mode.add_argument("--all", action="store_true", help="Validate entire vault.")
    parser.add_argument("--json", action="store_true", help="Output JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings too.")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    nested_gits = find_nested_git_roots(root)

    if args.file:
        md_rel_noext, md_stems, all_files_rel, all_files_names = build_vault_index(root, nested_gits)
        issues: List[Issue] = []
        checked = 0
        for raw_p in args.file:
            p = Path(raw_p)
            fp = p.resolve() if p.is_absolute() else (root / p).resolve()
            if not fp.exists():
                issues.append(Issue("ERROR", "file_not_found", str(raw_p), f"File not found: {raw_p}"))
                continue
            rel = fp.relative_to(root).as_posix()
            if is_skipped_path(rel, nested_gits):
                continue
            checked += 1
            f_issues, _ = validate_note(rel, fp.read_text(encoding="utf-8", errors="ignore"), md_rel_noext, md_stems, all_files_rel, all_files_names)
            issues.extend(f_issues)
        summary = {
            "checked_files": checked,
            "errors": sum(1 for i in issues if i.severity == "ERROR"),
            "warnings": sum(1 for i in issues if i.severity == "WARN"),
            "legacy_warnings": 0,
        }
    elif args.staged:
        issues = run_staged(root, nested_gits)
        summary = {
            "errors": sum(1 for i in issues if i.severity == "ERROR"),
            "warnings": sum(1 for i in issues if i.severity == "WARN"),
            "legacy_warnings": sum(1 for i in issues if i.severity == "LEGACY_WARN"),
        }
    else:
        issues, summary = run_all(root, nested_gits)

    if args.json:
        print(json.dumps({"summary": summary, "issues": [asdict(i) for i in issues]}, ensure_ascii=False, indent=2))
    else:
        for iss in issues:
            print(f"[{iss.severity}] {iss.path} ({iss.code}): {iss.message}")
        print(
            f"Summary: errors={summary.get('errors', 0)}, warnings={summary.get('warnings', 0)}, "
            f"legacy_warnings={summary.get('legacy_warnings', 0)}"
        )

    if summary.get("errors", 0) > 0:
        return 1
    if args.strict and summary.get("warnings", 0) > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
