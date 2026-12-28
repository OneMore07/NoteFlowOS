# NoteFlowOS

A lightweight Obsidian folder structure, skill set, and validator for working with AI coding assistants.

[![Obsidian](https://img.shields.io/badge/Obsidian-1.4%2B-7c3aed.svg)](https://obsidian.md/)
[![Python](https://img.shields.io/badge/Python-3%20stdlib%20only-16a34a.svg)](./99_System/scripts/)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b.svg)](./LICENSE)

**English** | [简体中文](./README_CN.md)

---

## Why NoteFlowOS

Connecting an AI assistant to an Obsidian vault makes it easy to generate notes quickly, and just as easy to lose control of the vault a few months later. Clippings, project drafts, scripts, and long-term notes get mixed together. Rigid tagging rules get abandoned. Broken links pile up quietly because nobody checks them.

NoteFlowOS keeps the rules small enough that both you and your AI tools actually follow them over time:

- **Sort by origin, skip manual queues.** Put external material in `40_Sources/`, active work in `20_Projects/`, and reusable reference notes in `30_Wiki/`. `00_Inbox/` is just a scratchpad with no status workflow to maintain.
- **Keep source material untouched.** Files in `40_Sources/` are append-only. Write your own analysis in `20_Projects/` or `30_Wiki/` and link back to the original.
- **Let projects drive the work.** Each project has one main note with a short `## Next Steps` block at the top, plus an optional `files/` subfolder for CSVs, scripts, and rough working files. `10_Journal/` is optional — leave it empty if you do not keep weekly notes.
- **Keep metadata minimal.** Six core note types (`project`, `source`, `article`, `concept`, `inbox`, `system`) and two required fields (`type`, `created`). All templates use Obsidian's built-in `{{date:YYYY-MM-DD}}` syntax with zero third-party plugins.
- **Check formatting with Python, not LLM guesswork.** A zero-dependency script (`check_vault.py`) catches bad YAML, unrendered template placeholders, dead links, and accidental edits to `40_Sources/` in milliseconds.

---

## Folder Structure

```text
NoteFlowOS/
├── AGENTS.md                 # Single instruction file for AI coding tools
├── .agents/skills/           # Relative symlinks to 99_System/skills/
├── 00_Inbox/                 # Scratchpad for quick thoughts (no status queue)
├── 10_Journal/               # Optional weekly or daily notes
├── 20_Projects/              # Ongoing work (one folder + one main note per project)
│   ├── 00_Index.md           # One row per project
│   └── <project>/files/      # Non-note files (data, scripts, scratch), skipped by lint
├── 30_Wiki/                  # Long-term reusable knowledge
│   ├── 00_Index.md
│   ├── Articles/             # Deep dives (include a ## Sources section)
│   └── Concepts/             # Short atomic definitions
├── 40_Sources/               # External originals (append-only)
│   └── 00_Index.md           # Top-level topic folders
├── assets/                   # Images and media attachments
└── 99_System/
    ├── schema.md             # Complete folder, metadata, and link rules
    ├── templates/            # 5 lightweight Obsidian templates
    ├── scripts/              # check_vault.py and sync_skills.py (Python 3 stdlib)
    └── skills/               # 11 core AI skills
```

### How Notes Move

```mermaid
flowchart LR
    EXT["External Material<br/>PDF / Web / Transcript"] --> SRC["40_Sources/<br/>Append-only"]
    IDEA["Quick Thought"] --> INB["00_Inbox/<br/>Scratchpad"]
    INB -.->|"When you choose"| PRJ["20_Projects/<br/>Active Work"]
    SRC -->|"Cite via [[link]]"| PRJ
    SRC -->|"Reusable & self-contained"| WIKI["30_Wiki/<br/>Articles & Concepts"]
    PRJ -->|"Distill key takeaways"| WIKI
```

---

## Quick Start

**Requirements:** [Obsidian](https://obsidian.md/) 1.4+, Python 3.8+, and an AI coding assistant (Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Antigravity, etc.).

```bash
git clone https://github.com/OneMore07/NoteFlowOS.git
cd NoteFlowOS

# Verify skill symlinks and run a baseline vault check
python3 99_System/scripts/sync_skills.py --check
python3 99_System/scripts/check_vault.py --all
```

In Obsidian, configure two built-in settings:

1. **Attachments:** *Settings → Files and links → Default location for new attachments* → **In the folder specified below** → `assets`
2. **Templates:** Enable the core **Templates** plugin and set *Template folder location* to `99_System/templates`

If you use Claude Code, Codex, Cursor, or Gemini and want skills mounted into their client folders, run:

```bash
python3 99_System/scripts/sync_skills.py --apply --clients claude,codex,cursor
```

Then open your AI assistant in the vault root and try:

- `/kickoff` to create your first project folder and main note
- `/import` to convert a PDF or Word doc into `40_Sources/` (requires `pip install markitdown`)
- `/ask` to query your notes with citations
- `/distill` to save useful conclusions from a chat back into the vault

---

## Validation Script

`99_System/scripts/check_vault.py` uses only the Python 3 standard library:

```bash
# Check one or more notes after editing
python3 99_System/scripts/check_vault.py --file 20_Projects/MyApp/MyApp.md

# Check only Git staged files (existing errors in older notes warn; new errors fail)
python3 99_System/scripts/check_vault.py --staged

# Audit the whole vault (add --json for machine-readable output)
python3 99_System/scripts/check_vault.py --all
```

It checks YAML syntax, unrendered template placeholders, invalid `type` / `status` / `area` values, dead links (with path hints if a moved file still exists elsewhere), fragile `../` links, and edits inside `40_Sources/`. Project `files/` folders and any nested `.git` sub-repositories are skipped automatically.

---

## Core Skills

All 11 skills live in `99_System/skills/` and are symlinked into `.agents/skills/`:

| Skill | What it does |
|---|---|
| `/kickoff` | Create a new project folder, main note, and index row |
| `/compile` | Turn selected inbox or source notes into project notes or Wiki entries |
| `/distill` | Save durable conclusions from an AI conversation into the vault |
| `/ask` | Search the vault first and answer with `[[citations]]` |
| `/import` | Convert PDF/Word/PPT/Excel/HTML via `markitdown` into `40_Sources/` |
| `/research` | Research a topic, keeping raw sources in `40_Sources/` and synthesis in `30_Wiki/` |
| `/lint` | Run `check_vault.py` and summarize what needs fixing |
| `/reindex` | Update only changed rows in `00_Index.md` files |
| `/archive` | Mark a finished project as `archived` or `done` without moving files |
| `/hello-day` | Optional weekly planning helper for `10_Journal/` |
| `obsidian-markdown` | Obsidian Markdown and short-wikilink syntax rules |

---

## Compatible AI Tools

`AGENTS.md` (~28 lines) is the single shared entry point so the repo stays clean and tool-neutral:

- **OpenAI Codex / Antigravity / Cursor / GitHub Copilot:** reads `AGENTS.md` directly.
- **Claude Code or other clients that expect a tool-specific filename:** create a local one-line wrapper pointing to `AGENTS.md` (for example, `echo "@AGENTS.md" > CLAUDE.md`) rather than duplicating rules.
- **Chat-only tools:** paste `AGENTS.md` into the system prompt.

---

## License

[MIT](./LICENSE)
