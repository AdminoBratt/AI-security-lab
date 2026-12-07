# CLAUDE.md

Read this first in every session. It is the shortcut to the full picture.

## Who and what

- Owner: Admino. New to software engineering: explain jargon plainly, with analogies.
  Their full working style is below (imported from the brain) and applies to every session.
- This repo is the **AI security lab**: a free, local, open-weight AI that attacks the owner's
  own projects inside an isolated sandbox, so they can be hardened. Overview:
  [brain/wiki/ai-security-lab.md](brain/wiki/ai-security-lab.md) and [README.md](README.md).
  Current status and decisions: [brain/maps/ai-security-lab-project.md](brain/maps/ai-security-lab-project.md).
  How the parts fit together: [brain/maps/ai-security-lab-architecture.md](brain/maps/ai-security-lab-architecture.md).
  The plan and milestone status: [brain/maps/roadmap.md](brain/maps/roadmap.md) (single source of truth).
- Plan work backward from the outcome and pick the most efficient path. Prefer free options.
- Heavy work (model serving, training) runs on the owner's HOME PC, not in cloud sessions.
- Only ever test systems in `scope.yaml` / `scope.d/`. Never weaken the scope guard or the
  sandbox network isolation.

## How Admino likes to work

@brain/maps/working-preferences.md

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
[docs/SECOND_BRAIN.md](docs/SECOND_BRAIN.md). `brain/.obsidian/` is local only (gitignored); the shared starter settings are in `docs/obsidian/`. Don't edit either unless asked.

## Standing rule: the brain fills itself

Do this at the end of **every** work session on this repo, without being asked. The brain
should grow as a byproduct of the work, so the owner never has to maintain it by hand.

1. **Log it.** Write or update `brain/logs/YYYY-MM-DD-<topic>.md` from the log template (goal,
   what was done, decisions and why, next steps) and add it under "Recent logs" in
   `brain/index.md`. `/brain-log` does this.
2. **Update the roadmap**, [brain/maps/roadmap.md](brain/maps/roadmap.md), whenever a milestone
   moves: its row in the Status table (status and next action), "Current focus" and "Blocked
   on", and any plan detail the work proved wrong. Don't copy milestone status anywhere else.
3. **Update the project hub**, [brain/maps/ai-security-lab-project.md](brain/maps/ai-security-lab-project.md):
   current focus, a line under "Key decisions" for each decision (linking the log), open
   questions added or closed, and the log under "Logs".
4. **Update the architecture page**, [brain/maps/ai-security-lab-architecture.md](brain/maps/ai-security-lab-architecture.md),
   in the same commit as any change that adds, removes, renames or rewires a component (a
   folder, service, network, tool, data flow or safety boundary): the diagram, the parts table,
   the boundaries and the run flow. A test fails if a top-level folder is missing from it.
5. **Update every wiki page a decision touched**: change what's now wrong, add new examples
   from the work, bump `updated:`. If the work used an idea with no page yet, write one or add
   it to "Pages to write" in `brain/index.md`.
6. **Update the working preferences**, [brain/maps/working-preferences.md](brain/maps/working-preferences.md),
   when the owner states or shows a new lasting preference (how they want plans, explanations,
   tools, costs, automation): add it under the right heading with today's date, or change the
   old line if it was replaced. One-off requests for a single task don't count.
7. Run `python scripts/check_brain.py` and fix what it reports. Commit the brain changes with
   the rest of the work.

Also: when the owner shares a book, article or idea, file it with `/brain-ingest`. When they
share a **dataset**, evaluate it and write a dataset card in `brain/sources/datasets/` from
`brain/templates/dataset.md`, add it to the catalog in `brain/maps/datasets.md` with its
verdict, and tell them the verdict and why. Judge it by the questions at the top of that
catalog. Raw data goes in `training/data/raw/<slug>/`, never in the brain or on GitHub. If you learn
a lasting fact about the project, put it in the brain, not only in chat.

## Design pipeline (interface work)

Any interface or design work (M7) follows [docs/DESIGN_PIPELINE.md](docs/DESIGN_PIPELINE.md):
the owner's 21st.dev picks set the look, Astryx gives the components, hairline the icons, Hallmark
and unslop check the result, ponytail keeps it small. The plugins are switched on in
`.claude/settings.json`. `docs/design/agent-lab-hud.html` is a **layout reference only**: copy its
layout and windows, never its colours, fonts or effects. Don't pick the look for the owner.

## Pull requests

CI is the merge gate (`.github/workflows/`). Every PR description needs a `Ponytail applied: ...`
line and a `Cleanup: ...` line (what the change made obsolete and removed, or "nothing made
obsolete"); the `pr-rules` check fails without them. Tests also fail on stray TODO/FIXME/XXX/HACK
markers in code and on `shortcut:` comments not in the form `shortcut: <the limit>, <when to upgrade>`.

## Commands

```bash
python -m pytest -q              # tests (safety layer, eval scorer, brain checker)
python scripts/check_brain.py    # check brain/ against its conventions
```
