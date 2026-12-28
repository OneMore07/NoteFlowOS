---
name: archive
description: Logically archive a finished or paused project by updating its status and index row without breaking historical wikilinks.
---
# Archive

Close out finished projects cleanly while keeping links intact.

## When to Use
- A project is complete, cancelled, or paused indefinitely and should leave the active list.

## Workflow
1. **Check for reusable knowledge first**: briefly review the project's main note and key outcomes. If any lessons or concepts deserve a permanent spot in `30_Wiki/`, offer to `/compile` them before archiving.
2. **Update the project main note** (logical archive — do **not** move the folder):
   - Set `status: done` or `status: archived`.
   - Set `updated: YYYY-MM-DD` (keep original `created`).
   - Optionally add one closing line under `## Next Steps` noting the final outcome.
3. **Update `20_Projects/00_Index.md`**: move the project's row from `## Active` to `## Paused / Done / Archived`.
4. **Validate**:
   ```bash
   python3 99_System/scripts/check_vault.py --file "<project_main_note>" 20_Projects/00_Index.md
   ```

## Guardrails
- **Prefer logical archiving over physical moves**: moving folders breaks old links across notes.
- Only move files physically when fixing a placement mistake (e.g., an external source saved in `20_Projects/`), and ask for confirmation first. Prefer Obsidian (or Obsidian CLI) for link-safe moves.
