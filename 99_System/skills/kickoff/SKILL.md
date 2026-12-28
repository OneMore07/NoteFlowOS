---
name: kickoff
description: Turn an idea, goal, or inbox draft into a structured project folder under 20_Projects/ with one main note and an index row.
---
# Kickoff

Start a new project cleanly without creating unnecessary clutter.

## When to Use
- The user wants to launch a new project, analysis, product, or multi-step deliverable.
- An existing `00_Inbox/` draft has grown into an active goal.

## Workflow
1. **Check for duplicates first**: inspect `20_Projects/` and `20_Projects/00_Index.md`. If a related active project already exists, ask whether to fold the new work into it instead of creating a second folder.
2. **Confirm 4 lightweight inputs** (skip anything the user already stated):
   - Project name (short, readable folder & filename)
   - `area`: `work` or `personal`
   - One-sentence goal (what "done" looks like)
   - First concrete next action
3. **Create the project folder and main note**:
   - Path: `20_Projects/<project-name>/<project-name>.md`
   - Base it on `99_System/templates/Project.md`, replacing `{{date:YYYY-MM-DD}}` with today's real date (`date +%Y-%m-%d`).
   - Fill out the top `## Next Steps` block (`Goal`, `Current status`, `Next action`, `Review date`).
   - Link any related `40_Sources/` or `30_Wiki/` notes under `## Related`.
   - Do **not** pre-create empty `files/` folders until non-note files actually exist.
4. **Register in `20_Projects/00_Index.md`**: add one row under `## Active` (never list sub-files).
5. **Handle inbox origin (if applicable)**: if started from an `00_Inbox/` note, ask before deleting or moving the original draft.
6. **Validate**:
   ```bash
   python3 99_System/scripts/check_vault.py --file "20_Projects/<project-name>/<project-name>.md" 20_Projects/00_Index.md
   ```

## Guardrails
- One project = one main note. Sub-deliverables live in the same folder and do not get separate rows in `20_Projects/00_Index.md`.
- Keep frontmatter minimal (`type: project`, `status: active`, `area`, `created`, `updated`, `tags`).
