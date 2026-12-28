---
name: hello-day
description: Optional lightweight weekly planning helper for 10_Journal/ that checks active project Next Steps without forcing vault maintenance.
---
# Hello Day (Optional)

A calm weekly check-in for users who choose to use `10_Journal/`.

## When to Use
- When the user wants to plan their week or review active project priorities in `10_Journal/`.
- Completely optional — NoteFlowOS works fully without running this skill.

## Workflow
1. **Check active project state**: read `20_Projects/00_Index.md` and the top `## Next Steps` block of active project homepages to spot upcoming review dates or blockers.
2. **Find or create this week's note**: `10_Journal/YYYY-Wnn.md` (real ISO week and `date +%Y-%m-%d`):
   ```yaml
   ---
   type: journal
   created: YYYY-MM-DD
   updated: YYYY-MM-DD
   tags: [weekly]
   ---
   ```
3. **Keep planning realistic**: ask about available time and help pick 1–3 concrete priorities plus items intentionally deferred.
4. **Update cleanly**: carry over only unfinished items the user still wants to do — drop stale tasks instead of endlessly copying them forward.
5. **Validate**:
   ```bash
   python3 99_System/scripts/check_vault.py --file "10_Journal/YYYY-Wnn.md"
   ```

## Guardrails
- **No hidden side effects**: never auto-run `/compile`, `/reindex`, `/lint`, or web scraping unless the user explicitly asks.
- Never nag about `00_Inbox/` backlog size or age.
