---
name: reindex
description: Incrementally update entry-level 00_Index.md files without listing hundreds of sub-files or wiping manual notes.
---
# Reindex

Keep the three `00_Index.md` navigation pages accurate using small, surgical updates.

## When to Use
- After creating, renaming, archiving, or reorganizing projects, Wiki pages, or source topic folders.

## Scope Rules
- `20_Projects/00_Index.md`: **one row per project** (project name, area, main note `[[link]]`, short summary, updated date). Never list every sub-note or `files/` entry.
- `40_Sources/00_Index.md`: **top-level topic folders only**, never hundreds of individual clipped files.
- `30_Wiki/00_Index.md`: full list of `Articles/` and `Concepts/` (volume stays compact by design).

## Workflow
1. **Default to the affected folder** unless the user explicitly asks to refresh all three indexes.
2. **Read the existing `00_Index.md` first**: preserve any custom sections, comments, or hand-written descriptions.
3. **Apply minimal diffs**: add missing rows, update changed statuses/links, and flag (or remove after confirmation) entries whose target files no longer exist.
4. **Update `updated: YYYY-MM-DD`** in the index frontmatter (preserve original `created`).
5. **Verify every link resolves**:
   ```bash
   python3 99_System/scripts/check_vault.py --file <updated_index_files...>
   ```

## Guardrails
- Never write timestamps or tracking markers back into `40_Sources/` source notes.
- Skip `20_Projects/<project>/files/` and any nested `.git` sub-repositories.
