# Design pipeline (M7 interface)

How every design or interface thread builds the lab's screen. Single source of truth: the
build rule in `CLAUDE.md`, the roadmap and the working preferences link here.

## What we keep and what we drop

- **Keep the layout only.** [`design/agent-lab-hud.html`](design/agent-lab-hud.html) is a
  layout reference: a full-screen HUD with a World of Warcraft feel. The arena fills the screen,
  a slide-out menu on the left, draggable windows that layer, a Character window with gear slots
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

- **The look** is the `arcane` theme in `ui/src/themes/arcane/arcaneTheme.ts`: Admino's direction of
  a dark-fantasy alchemist's lab (glowing runes, arcane orbs, rifts to other dimensions, deep
  shadows with vivid glow). Change colours or fonts there, then run
  `npx astryx theme build src/themes/arcane/arcaneTheme.ts`; never in page code.
- **The picks** in use: Particle Galaxy (arena) and Gradient Orb (the agent), in `ui/src/`.
  Admino's bookmark list is now called **`AI-LAB`** (it replaced `agent-lab`).
- **Waiting to be fetched** (the free plan's 2 fetches a day ran out). A placeholder stands in until
  the next thread fetches it with `get_component`:

  | Pick | 21st id | Where it goes | Placeholder now |
  | --- | --- | --- | --- |
  | [R3F Blob](https://21st.dev/@uilayout.contact/components/r3f-blob) | 4331 | The Socket drop-in in the arena, beside the agent orb and joined to it by a beam (`.dropin-orb` in `ui/src/App.tsx`). Needs `@react-three/drei` | A teal Gradient Orb |
- `astryx init` wrote its guide to `ui/AGENTS.md`; it points agents at the Astryx CLI.
- Window frames, the bag grid and the menu are custom-built around Astryx components, because
  Astryx has no game window. `astryx doctor` warns about those raw elements; that is expected.
