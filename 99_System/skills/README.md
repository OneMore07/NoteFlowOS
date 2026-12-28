# Skills

Canonical skill files live here and are symlinked into `.agents/skills/` via `python3 99_System/scripts/sync_skills.py --apply`.

| Skill | Description |
|---|---|
| `/archive` | Logically archive a finished or paused project by updating its status and index row without breaking historical wikilinks. |
| `/ask` | Answer questions fast by searching your vault first with [[wikilink]] citations, without creating extra notes unless requested. |
| `/compile` | Organize selected inbox notes, raw sources, or finished project takeaways into 20_Projects/ or 30_Wiki/ without editing source originals. |
| `/distill` | Extract concrete conclusions, decisions, and reusable methods from the current AI chat into your vault. |
| `/hello-day` | Optional lightweight weekly planning helper for 10_Journal/ that checks active project Next Steps without forcing vault maintenance. |
| `/import` | Convert PDF, DOCX, PPTX, XLSX, or HTML files into clean Markdown inside 40_Sources/ with valid frontmatter injected at entry time. |
| `/kickoff` | Turn an idea, goal, or inbox draft into a structured project folder under 20_Projects/ with one main note and an index row. |
| `/lint` | Run deterministic vault checks (check_vault.py and sync_skills.py) and present a prioritized, read-only fix plan. |
| `/obsidian-markdown` | Create and edit valid Obsidian-flavored Markdown with compliant frontmatter, short wikilinks, embeds, and callouts. |
| `/reindex` | Incrementally update entry-level 00_Index.md files without listing hundreds of sub-files or wiping manual notes. |
| `/research` | Conduct structured research across the vault and web, saving raw external evidence in 40_Sources/ and synthesized findings in 30_Wiki/ or 20_Projects/. |
