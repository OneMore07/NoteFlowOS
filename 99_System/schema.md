---
type: system
created: 2026-12-29
---
# NoteFlowOS Schema

This single document defines how notes are placed, typed, linked, and checked in NoteFlowOS.

## 1. Where Things Go

Decide by **origin and shelf life**, not by complex tags:

1. **External material** (someone else's article, PDF, report, transcript, or web clip) → `40_Sources/<topic>/`.
2. **Your own ongoing work** (plans, drafts, analyses, notes tied to a specific goal) → `20_Projects/<project>/`.
3. **Reusable knowledge** (holds true across projects, makes sense on its own, and should still matter six months later) → `30_Wiki/Articles/` or `30_Wiki/Concepts/`.
4. **Unsorted thoughts** → `00_Inbox/`.

### Practical Boundaries
- `40_Sources/` is **append-only**. Never edit original materials to add backlinks or `compiled` markers.
- Project non-note files (CSV, JSON, scripts, raw exports) go inside `20_Projects/<project>/files/` and are skipped by note validation.
- Images and media go in `assets/`. Configure Obsidian (`Settings → Files and links → Attachment folder path`) to `assets` so pasted images do not scatter across the vault.
- `10_Journal/` is optional. If you prefer tracking work directly inside each project's main note, leave `10_Journal/` unused.
- Archiving a finished project means changing `status: archived` (or `done`) and updating `20_Projects/00_Index.md` — keep files in place so links do not break.

## 2. Note Types & Minimal Frontmatter

Every regular Markdown note starts on line 1 with `---` (no blank line right after the closing `---`) and includes `type` and `created` (`YYYY-MM-DD`).

| `type` | Folder | Required | Optional |
|---|---|---|---|
| `project` | `20_Projects/` | `type`, `created`, `status` (`active\|paused\|done\|archived`) | `area` (`work\|personal`), `tags`, `updated` |
| `source` | `40_Sources/` | `type`, `created` | `source_ref` (URL or origin), `tags` |
| `article` | `30_Wiki/Articles/` | `type`, `created`, `tags` | `area`, `updated` |
| `concept` | `30_Wiki/Concepts/` | `type`, `created`, `tags` | `area`, `updated` |
| `inbox` | `00_Inbox/` | `type`, `created` | `tags` |
| `system` | `99_System/` & `00_Index.md` | `type`, `created` | `tags`, `updated` |

If you enable `10_Journal/`, `journal` is also allowed as a `type`.

### Format Rules
- Write `type: project` without quotes.
- Use `created: YYYY-MM-DD` (actual date, never `date:` or unrendered `{{date:...}}` placeholders).
- Keep `area` as plain text (`work` or `personal`), never a wikilink.

## 3. Links & Indexes

- **`30_Wiki/`**: keep it well connected. Concepts should link to at least one related concept; Articles should include a `## Sources` (or `## 来源`) section.
- **`20_Projects/`**: link the project's main note from `20_Projects/00_Index.md`. Process notes do not need incoming links.
- **`40_Sources/` & `00_Inbox/`**: no mandatory links. Use Obsidian's Backlinks panel to see where a source is cited.
- **Link syntax**: prefer short links (`[[NoteName]]`). Avoid fragile relative `../` wikilinks. If two notes share a name, use the path from vault root (`[[30_Wiki/Concepts/Term]]`).
- **Entry-level indexes**: `20_Projects/00_Index.md` lists projects (not every sub-file); `40_Sources/00_Index.md` lists topic folders; `30_Wiki/00_Index.md` lists Wiki pages. Update only the changed row instead of rewriting whole tables.

## 4. Automated Checks & Tool Compatibility

- Run `python3 99_System/scripts/check_vault.py --all` (or `--file <path>`, `--staged`) to check YAML syntax, dead links, duplicate filenames, and accidental edits to `40_Sources/`.
- Run `python3 99_System/scripts/sync_skills.py --apply` to link `99_System/skills/` into `.agents/skills/` (or pass `--clients claude,codex,cursor`).
- All scripts use only the Python 3 standard library.
- When renaming or moving files, prefer Obsidian (or Obsidian CLI if available) so backlinks update automatically.
