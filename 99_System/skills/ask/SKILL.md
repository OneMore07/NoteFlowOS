---
name: ask
description: Answer questions fast by searching your vault first with [[wikilink]] citations, without creating extra notes unless requested.
---
# Ask

Vault-first Q&A with zero note-taking overhead.

## When to Use
- The user wants a quick answer, lookup, or synthesis from their own notes without creating a new document.

## Workflow
1. **Search the vault in priority order**:
   - `30_Wiki/` (distilled conclusions & definitions)
   - `20_Projects/` (active decisions & project notes)
   - `40_Sources/` (raw external originals)
2. **Answer directly**:
   - Lead with the concise answer.
   - Cite specific vault notes using `[[NoteName]]` (or vault-root paths when filenames collide).
   - Explicitly separate what comes from the user's vault vs. general outside knowledge.
   - If the vault has no record on a specific private fact or number, state that clearly instead of guessing.
3. **Keep it read-only by default**: do **not** write or modify any files during `/ask`.
4. **Optional promotion**: only if the exchange produces a durable insight worth keeping long-term, offer one short line at the end asking whether to save it to `30_Wiki/` or append to an existing project note (and run `check_vault.py --file` if accepted).
