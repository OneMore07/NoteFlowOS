---
name: lint
description: Run deterministic vault checks (check_vault.py and sync_skills.py) and present a prioritized, read-only fix plan.
---
# Lint

Let Python scripts compute exact facts first; use AI only to group findings and propose fixes.

## When to Use
- Weekly or monthly vault hygiene check, after moving/renaming folders, or before sharing/cleaning up a large set of notes.

## Workflow
1. **Run deterministic checks first** (do not eyeball files manually):
   ```bash
   python3 99_System/scripts/check_vault.py --all --json
   python3 99_System/scripts/sync_skills.py --check
   ```
2. **Summarize by priority**:
   - **Errors (Fix first)**: dead wikilinks (call out candidate paths when a moved file still exists), fragile `../` links, invalid or missing frontmatter, unrendered `{{date:...}}` placeholders, `date:` instead of `created:`, accidental edits in `40_Sources/`, broken skill symlinks.
   - **Warnings (Review as needed)**: `30_Wiki/` notes with zero incoming links, `30_Wiki/Articles/` missing `## Sources`, duplicate filenames across folders.
3. **Stay read-only by default**:
   - Do **not** auto-fill guessed frontmatter values, auto-create stub notes for dead links, or rewrite files silently.
   - Do **not** complain about `00_Inbox/` age or orphan notes inside `20_Projects/`, `40_Sources/`, or `00_Inbox/`.
4. **Propose next action**: group small safe fixes (e.g., updating shifted link paths or fixing blank lines after `---`) and ask the user which groups to apply. After any user-approved fixes, re-run `check_vault.py --all` to confirm the new counts.
