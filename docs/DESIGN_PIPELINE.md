# Design pipeline (M7 interface)

How every design or interface thread builds the lab's screen. Single source of truth: the
build rule in `CLAUDE.md`, the roadmap and the working preferences link here.

## What we keep and what we drop

- **Keep the layout only.** [`design/agent-lab-hud.html`](design/agent-lab-hud.html) is a
  layout reference: a full-screen HUD with a World of Warcraft feel. The arena fills the screen,
  a slide-out menu on the left (since 2026-12-07 a menu ring, Admino's pick), draggable windows that layer, a Character window with gear slots
  around the agent, a Bag, Forge, Socket, Run, Report, History, and game hotkeys (C, B, F, S, R,
  P, H, L, M, T, K, Esc closes). What each window does is listed in
  [`brain/maps/product-vision.md`](../brain/maps/product-vision.md#the-layout).
- **Drop its look.** Its colours, fonts, scanlines, glows and "cassette futurism" style are not
  inspiration any more (decided 2026-12-05). Don't copy them.

## The stack

| Tool | What it is | Its job here | How it's wired |
| --- | --- | --- | --- |
| [21st.dev](https://21st.dev) | A catalog of React/shadcn components, themes and templates, reached through the 21st connector and the `21st-ui` skill | Where Admino picks the look. Threads read the picks and take structure from them | Connector on the claude.ai account (cloud threads have it). On a local Claude Code: `npx @21st-dev/cli@latest init --client claude`, with a key from [21st.dev/mcp](https://21st.dev/mcp). Never commit the key |
| [Hallmark](https://github.com/nutlope/hallmark) | Claude Code plugin (a design skill) | Sets the direction, holds the quality floor (contrast, focus, reduced motion, phone layout) and lints the page in a browser | `.claude/settings.json` (`hallmark@hallmark`). Call it by name: `/hallmark:hallmark` |
| [Astryx](https://github.com/meta/astryx) | Meta's open-source design system: React 19 components (`@astryxdesign/core`), themes, a CLI, plus a small Claude Code plugin that points agents at the CLI | The building blocks: windows, menus, tabs, buttons, dialogs. Themed with CSS variables to match the picked look | `.claude/settings.json` (`astryx@astryx`). The npm packages go in when the app is created (below) |
| [hairline](https://github.com/lucasmarkes/hairline) | An npm library of 33 line figures that react to the pointer (not a plugin) | Icons and small figures (menu, gear slots, Bag) | `npm i @lucasmarkes/hairline` when the app is created; React import from `@lucasmarkes/hairline/react` |
| [unslop](https://github.com/heydamir/unslop) | Claude Code plugin (a design-review skill) | The last pass: finds AI-looking tells and fixes them screen by screen | `.claude/settings.json` (`unslop@heydamir`). Call `/unslop:unslop` |
| ponytail | Claude Code plugin, enabled on the project | Smallest code that fully works, on every change | Already enabled |

All are free. Hallmark can use a paid Together AI key for picture comps; leave it unset. 21st is
on the free tier: unlimited search and free themes, but only **2 component code fetches a day**,
so fetch only the picks.

## How a design thread runs

1. **Read the picks.** Admino saves what they like on 21st.dev (components, themes, templates)
   into a bookmark list named **`AI-LAB`**. The thread reads it with the 21st connector
   (`list_bookmark_lists`, then `get_bookmark_list`). No picks yet: show options with
   `search_picker` and let Admino choose; never pick the look alone.
2. **Lay out from the reference.** Rebuild the layout and windows of `design/agent-lab-hud.html`.
3. **Build with Astryx**, themed from the picked 21st theme. Fetch picked component code with
   `get_component` and adapt it to the theme; take structure, not someone else's colours.
4. **Icons from hairline.**
5. **Check with Hallmark** (its floor and `sloplint`), then **review with unslop**.
6. Functional text at least 11px. Wire each window to the real lab (`agent/`, `loadouts/`,
   `scope.yaml`, `eval/`), never around the scope guard.

## The app

The interface lives in [`ui/`](../ui/) (React 19, Vite, TypeScript), created 2026-12-05 with the
packages above plus `three` and `@react-three/fiber` for the two picked 21st components. Run it:

```bash
cd ui
npm install
npm run dev      # opens on http://localhost:5173
npm run build    # type check + bundle; CI runs this on every push
```

**Real runs from the screen.** With the lab up (`docker compose up -d`), start the bridge in a
second terminal, then the screen:

```bash
docker compose exec toolbox python -m agent.ui_bridge   # leave it running
cd ui && npm run dev
```

The top left corner then says "Sandbox online" (green dot): Start runs the real
agent with the tools equipped on the Character and the model picked there (the Character lists the
models Ollama really has, with their size; restart the bridge after pulling a new one), the approval card
answers the agent's ask-first questions, Stop kills the run, and Report shows the scoreboard proof
and the full report. The History window (H) lists every run in `runs/` with its proof and
whether it became training data, and Transcript (L) shows each step of a run (what the model
thought, which tool it called, what came back), Train (T) shows how many runs became training
examples and the commands for each step of the loop, and Metrics (M) shows benchmark recall over
time from `eval/history.csv`; all four work without the bridge. The Run window has an instructions
box: what you type is sent as the task, with the target and its win check always added. The Forge (F) makes
your own tool: a name, what it does, its inputs and a short Python script, saved as
`loadouts/forged/<name>.py` (format in `agent/tools.py`, "Forged tools"); it then shows in the Bag
under Proof. Saving needs `npm run dev`. The Sandbox window (X) shows which containers share which network, read
from the compose files. The Bag can equip a saved bag from `loadouts/` and
save what's equipped as a new one (it never overwrites a hand-written bag). A project of my own added in the Socket (after typing "I own this") gets an
"Add to scope" button: the bridge runs `scripts/add_target.py --url` for it, with that script's checks.
A project that must be built from a Dockerfile still needs the command and a sandbox restart. The screen and the bridge swap small files in `runs/ui/`, so the sandbox gets
no new network port. Without the bridge (or in the static preview) the screen plays the scripted
sample run.

### Replay a run (for a GIF)

A saved run can be played back fast, so a recording takes seconds instead of the half hour the live run
took. Press **Replay** on a run in History (H): the Transcript (L) opens and shows its steps one by one,
then ends on the verdict ("Breach proven" and what the win check confirmed). **Replay length** sets how
long the whole run takes (5 to 60 seconds); **Pause**/**Play** stop and go on. It reads
`runs/<id>/audit.jsonl`, so it needs `npm run dev` but no bridge or model; the static preview replays
the sample run.

To record the README GIF on the HOME PC: `cd ui && npm run dev`, open History, drag the Transcript
where you want it, start a screen recorder on that area (ScreenToGif is free on Windows), press Replay
with 15 seconds, stop recording after the verdict shows, and save it as `docs/replay.gif`.

- **The look** is the `arcane` theme in `ui/src/themes/arcane/arcaneTheme.ts`: Admino's direction of
  a dark-fantasy alchemist's lab (glowing runes, arcane orbs, rifts to other dimensions, deep
  shadows with vivid glow). Change colours or fonts there, then run
  `npx astryx theme build src/themes/arcane/arcaneTheme.ts`; never in page code.
- **The picks** in use: Particle Galaxy (arena) and Gradient Orb (the agent), in `ui/src/`.
  Admino's bookmark list is now called **`AI-LAB`** (it replaced `agent-lab`).
- **The drop-in orb** in the arena is a second Gradient Orb tinted teal (`hue={140}`). It stood in for
  the R3F Blob pick, and Admino chose to keep it (2026-12-05), so R3F Blob is not needed.
- **Window frames** use the pick [Spotlight Card](https://21st.dev/@jahed/components/spotlight-card)
  (21st id 2487): the edge glow follows the pointer, teal on the left of the screen to violet on
  the right (`.panel` in `ui/src/hud.css`, pointer position set in `ui/src/App.tsx`). Since 2026-12-08
  the item boxes inside the windows (Character slots, Bag cards, the rows in Socket, History and
  Sandbox) use the same frame at box size.
- **The menu** uses the pick [Circular Navigation Bar](https://21st.dev/@kaif-ui/components/cicular-navigation-bar)
  (21st id 2901, fetched 2026-12-07): the Menu button or N opens a ring of the windows over a veil,
  with close in the middle; Esc closes it. It replaced the left slide-out strip (`.nav-ring` in `ui/src/hud.css`).
- **The Bag** took its card layout from the pick [Dark Grid](https://21st.dev/@lyanchouss/components/dark-grid) (21st id 8712,
  fetched 2026-12-07): two columns of cards with an icon box, the tool's name, its slot or "Equipped",
  and a line on what it does (`.bag-cell`). Its hover sheen and corner marks were swapped for the
  Spotlight Card frame on 2026-12-08, at Admino's request.
- **Start and Stop** in the Run window use the pick [Induction Button](https://21st.dev/@mengto/components/induction-button)
  (21st id 25592, fetched 2026-12-08): electric arcs crawl around the edge, thicken on hover and flash on press;
  cyan for Start, red for Stop (`ui/src/InductionButton.tsx`, its button shader kept, the demo page around it dropped).
- **Opening and closing windows** uses the pick Center Morph Modal (beui.dev, code pasted by Admino
  2026-12-08 in place of Tooltip, which is dropped): a window unfolds outward from its centre when its
  key or menu item opens it, and folds back in when it closes (`.panel` animation in `ui/src/hud.css`).
  Only the motion is kept, as a CSS clip-path with the pick's timing; the windows stay draggable game
  windows, not one modal in the middle, so the pick's modal, Tailwind and motion library aren't added.
- **Waiting to be fetched:** none. New picks get a row here (2 fetches a day; each thread fetches
  what the quota allows, then removes its row).
- `astryx init` wrote its guide to `ui/AGENTS.md`; it points agents at the Astryx CLI.
- Window frames, the bag cards and the menu ring are custom-built around Astryx components, because
  Astryx has no game window. `astryx doctor` warns about those raw elements; that is expected.
