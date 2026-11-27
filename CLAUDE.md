# CLAUDE.md

Read this first in every session. It is the shortcut to the full picture.

## Who and what

- Owner: Admino. New to software engineering: explain jargon plainly, with analogies.
- This repo is the **AI security lab**: a free, local, open-weight AI that attacks the owner's
  own projects inside an isolated sandbox, so they can be hardened. Overview:
  [brain/wiki/ai-security-lab.md](brain/wiki/ai-security-lab.md) and [README.md](README.md).
- Plan work backward from the outcome and pick the most efficient path. Prefer free options.
- Heavy work (model serving, training) runs on the owner's GPU PC, not in cloud sessions.
- Only ever test systems in `scope.yaml` / `scope.d/`. Never weaken the scope guard or the
  sandbox network isolation.

## The second brain (`brain/`)

`brain/` is the owner's knowledge base: notes on books and articles, wiki pages for ideas,
maps by domain, and dated work logs. It is an Obsidian-compatible vault of plain Markdown.

**Before creating or editing anything in `brain/`, read [brain/CONVENTIONS.md](brain/CONVENTIONS.md).**
It is the single source of truth for the rules. In short:

- **Folders:** `inbox/` quick captures, `sources/books/`, `sources/articles/`, `wiki/` one idea
  per page, `maps/` hubs per domain, `logs/` dated session logs (`YYYY-MM-DD-topic.md`),
  `templates/` to copy from. Start from [brain/index.md](brain/index.md).
- **Tags:** lowercase kebab-case. Exactly one content-type tag (`mental-model`, `framework`,
  `note`, `guide`) plus 1–3 domain tags (`psychology`, `economics`, `leadership`, `security`,
  ...). New domain tags are fine, added organically, but list them in `brain/index.md`.
- **Wiki page sections:** one-line definition (bold, under the title), Core idea, Key principles,
  Examples, Connections, Source.
- **Frontmatter:** YAML on every page: `title, type, tags, aliases, created, updated, source, status`.
- **Links:** `[[file-name]]` wikilinks. 2–5 selective links per wiki page, each with a reason;
  link the first mention only; no orphan pages; link to pages that exist.

After editing `brain/`, run `python scripts/check_brain.py` and fix what it reports.

Slash commands for the brain live in `.claude/commands/`: `/brain-ingest`, `/brain-ask`,
`/brain-lint`, `/brain-log`. Full source texts go in `brain/sources/raw/` (never pushed).
The owner browses the brain in Obsidian with `brain/` as the vault; setup is in
[docs/SECOND_BRAIN.md](docs/SECOND_BRAIN.md). Don't edit `brain/.obsidian/` unless asked.

## Habits for every session

- When the owner shares a book, article or idea, file it in `brain/` using the templates.
- At the end of a meaningful work session, add or update a log in `brain/logs/` (what was done,
  decisions and why, next steps) and link it from `brain/index.md` under Recent logs
  (`/brain-log` does this).
- If you learn a lasting fact about the project, put it in the brain, not only in chat.

## Commands

```bash
python -m pytest -q              # tests (safety layer, eval scorer, brain checker)
python scripts/check_brain.py    # check brain/ against its conventions
```
