---
title: 2026-12-07 forge own tools
type: log
tags: [note, software-engineering, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 forge own tools

## Goal

Keep building what doesn't need the HOME PC: capability 4 of [[product-vision]], making my own tools,
as backend item 5 and frontend item 5 of [[2026-12-06-whats-left]]. Also write down what only the
HOME PC can do, so the next session there starts from a list.

## What was done

- **Forged tools.** My own tool is one small Python file in `loadouts/forged/<name>.py`. Its
  docstring says what it does (the model reads this) and ends with a line `inputs: a, b`. A bag
  names it like any built-in tool. When the model calls it, the inputs go into `ARGS` and the
  script runs in the prover, exactly like `run_python`. Example: `loadouts/forged/login_as.py`
  logs in to Juice Shop as a given user.
- **Forge window (F).** Name, what it does, inputs and the script; "Save to the Bag" writes the
  file through the dev server, and the tool then shows in the Bag under Proof. The UI bridge now
  lets forged tool names through as well as built-in ones.
- **Next HOME PC session checklist** on [[roadmap]]: save the two leftover files, update, first
  proven breach with `qwen3:4b`, optional memory raise for `qwen3:8b`, score it.
- Tests: a forged tool's inputs arrive as data (never as code), it is refused when `proof` isn't
  allowed in scope, a forged file can't take a built-in tool's name, and odd names can't reach
  outside the folder. The screen's save was checked end to end in a browser, and a save from
  another website is refused.

## Decisions (and why)

- **Forged tools reuse the prover instead of a new kind of tool.** Like a guest who may only use
  the house's one guarded door: the script can do anything Python can, but its only way out is
  the scope proxy, so no new lock was needed and the scope guard still decides what it reaches.
- **The file is Python with a docstring, not YAML.** It's a real script I can open and run in an
  editor, and the description lives next to the code it describes. The lab only reads the
  docstring; the script never runs in the toolbox.
- **A forged tool can't replace a built-in one.** Same name as a built-in = refused, so a file
  can't quietly change what `http_request` does.

## Open questions / next steps

- Tools that aren't Python scripts (a new command-line program) still need a code change.
- Tomorrow: Tooltip and Induction Button picks.

## Connections

- [[2026-12-07-metrics-and-instructions]]: the same day's other window work
- [[ai-security-lab-architecture]]: loadouts now include forged tools
