---
name: distill
description: Extract concrete conclusions, decisions, and reusable methods from the current AI chat into your vault.
---
# Distill

Save what actually matters from a working session — never dump raw chat logs.

## When to Use
- At the end of a useful analysis, brainstorm, debugging session, or architecture discussion.
- When the user says "save this", "record what we decided", or invokes `/distill`.

## Two Modes
- **Quick distill (default)**: update the `## Next Steps` or `## Notes` section of an existing project homepage, or add/append a short `30_Wiki/Concepts/` card.
- **Full distill**: create a standalone note in `20_Projects/<project>/` or a structured `30_Wiki/Articles/` synthesis (only if the conclusion is reusable across projects).

## Workflow
1. **Filter ruthlessly**: keep conclusions, decisions, trade-offs, and verified methods; drop back-and-forth chatter and rejected guesses.
2. **Search first**: check `20_Projects/` and `30_Wiki/` for an existing home. Prefer appending over creating a new file.
3. **Preserve fidelity**: keep numbers, dates, scope limits, and certainty levels exact — never upgrade tentative hypotheses ("might / untested") into confirmed facts.
4. **Write with minimal metadata**:
   - Include `type`, `created` (actual `YYYY-MM-DD`), and `updated` when editing an existing note.
   - Link referenced sources or related concepts via short `[[wikilinks]]`.
   - Note invalidation conditions when a conclusion depends on a specific version or assumption.
5. **Confirm risky writes**: ask before creating a brand-new project folder or overwriting a large existing section.
6. **Validate**:
   ```bash
   python3 99_System/scripts/check_vault.py --file <changed_files...>
   ```
