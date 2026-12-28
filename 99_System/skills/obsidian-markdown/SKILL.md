---
name: obsidian-markdown
description: Create and edit valid Obsidian-flavored Markdown with compliant frontmatter, short wikilinks, embeds, and callouts.
---
# Obsidian Markdown

Reference syntax conventions for writing clean notes that render properly in Obsidian and pass `check_vault.py`.

## Frontmatter
- Start on **line 1** with `---` and leave **no blank line** immediately after the closing `---`.
- Quote values only when YAML requires it (for example, strings containing `: ` or `[[links]]`). **Never** quote `type`.
- Always write real dates (`created: 2026-12-29`); never leave `{{date:YYYY-MM-DD}}` or `<% ... %>` in finished notes.

## Wikilinks & Embeds
- Prefer short links when filenames are unique: `[[NoteName]]` or `[[NoteName|Display Text]]`.
- Link to specific headings or blocks when helpful: `[[NoteName#Heading]]`.
- Disambiguate duplicate filenames using paths from vault root: `[[30_Wiki/Concepts/Term]]`.
- **Never write relative parent links** (`[[../30_Wiki/...]]`); they break on folder changes.
- Embed images stored in `assets/`: `![[diagram.png]]` or `![[diagram.png|600]]`.

## Callouts & Formatting
- Standard callouts:
  ```markdown
  > [!note] Title
  > Concise note body.
  ```
  Common types: `note`, `tip`, `warning`, `info`, `example`, `quote`.
- Always specify a language on fenced code blocks (`python`, `bash`, `yaml`, `json`).
- Keep tables aligned and readable; avoid wrapping long prose paragraphs inside narrow table cells.
