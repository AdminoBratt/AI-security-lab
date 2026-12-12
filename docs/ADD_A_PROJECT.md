# Attack any project, not just your current ones

The lab is built to take **any** project you own, drop it in, and attack it. One command adds
a target; deleting two files removes it. The sandbox rules (no internet, scope guard, approvals)
apply to every project automatically, so you never lower the safety bar to add one.

> You still only test what you own. The helper makes you confirm ownership, and public internet
> addresses are refused. Put code you don't own nowhere near this.

## The quick loop, from the screen

The main use of the lab: point the agent at your own app and see if it can break in. No commands
after step 1.

1. **Start the lab** on the HOME PC: `docker compose up -d --build`, then the screen
   (`docker compose exec toolbox python -m agent.ui_bridge`, and in a second window
   `cd ui && npm run dev`).
2. **Character (C): pick the brain.** A local model, or a hosted one from a provider that permits
   authorized security testing (not Claude's API, which declines breach work): paste your API key
   and press **Save hosted model** ([MODEL_SETUP.md](MODEL_SETUP.md#using-a-hosted-model-any-openai-compatible-one)).
3. **Socket (S): put your app in scope.** Add it as a drop-in with its address, type "I own this",
   then press **Add to scope** on it.
4. **Socket (S): make a secret marker.** Press **Make one** and plant the marker where a stranger
   must never reach (see the referee section below).
5. **Bag (B): equip `web-breach`.**
6. **Run (R): Start.** Optionally type a goal first ("get into another user's account"). Watch the
   steps in the Transcript (L).
7. **Report (P): read the verdict.** A **proven breach** means your marker came back through the app;
   anything else is a flagged warning that doesn't count.
8. **History (H): compare runs**, proven breaches per run and per model.

What a clean pass means: nothing this agent knew to try got through. That's confidence, not proof
the app is airtight, and a stronger brain finds more than a weak one.

## The one command

```bash
python scripts/add_target.py <name> <how> [--code ./path] [--i-own-this]
```

It writes two small, reviewable files and nothing else:

- `scope.d/<name>.yaml` — puts the target in scope (merged in automatically at load time).
- `targets/<name>.compose.yml` — runs a staging copy on the lab network (container modes only).

Both are git-ignored, because they can name private projects; they stay on your machine.

## Three ways in

**1. The project has a Dockerfile.**

```bash
python scripts/add_target.py shopapp --build ../shopapp --port 3000 --code ../shopapp
docker compose -f docker-compose.yml -f targets/shopapp.compose.yml up -d
```

**2. The project has its own `docker-compose.yml`** (for example app + database).

```bash
python scripts/add_target.py shopapp --compose ../shopapp --service web --port 3000
docker compose -f docker-compose.yml -f targets/shopapp.compose.yml up -d
```

The helper includes the project's own compose and joins the service you name to the lab network,
so its database and other services come up with it. Review the project's compose file first.

**3. It already runs somewhere you own** (a staging VM, another machine on your LAN).

```bash
python scripts/add_target.py shopapp --url http://192.168.1.50:8080
```

No container is created. The address must be private/LAN (public IPs are refused). Because the
agent's container has no internet, run the agent on the same machine or network as the target.

## Then attack it

```bash
docker compose exec toolbox python -m agent --task "Breach shopapp: get admin access or read another user's data"
```

Give it a breach goal, not "find bugs". Add a one-line threat model in the task (what's valuable,
who the users are) and the agent focuses on real compromise.

## Tell the lab what counts as a breach (the referee)

Juice Shop has a scoreboard that says when a challenge is solved. Your app doesn't, so you give it a
**referee**: secret markers. A marker is a long random string, like a tripwire only a burglar can trip.

1. Make a marker: press **Make one** in the Socket on the screen, or run
   `python -c "import secrets; print('CANARY-' + secrets.token_hex(12))"`.
2. Plant it in the **running** app where a stranger must never reach: the text of another user's
   private note, a line on the `/admin` page, a file on the server outside the upload folder.
   Put it in the app's data, not in its source code, and never in the task you type.
3. On the screen, the marker in the Socket is used automatically when you press Start. From the
   command line, copy [`referees/example.yaml`](../referees/example.yaml) to `referees/<name>.yaml`
   (it stays on your machine), fill in your markers and add `--referee referees/<name>.yaml`.

A win is proven only when its marker comes back **from your app** in a tool result before the model
ever wrote it. So the model can't fake it by claiming, guessing, echoing it back or reading it from
source code, and the report, History and training all count only those wins.

What it can't see yet: a breach that *changes* something (a changed password, a deleted row). Prove
those by planting a marker the change would expose, or note them in the task as goals.

## Remove a project

```bash
rm scope.d/<name>.yaml targets/<name>.compose.yml
```

It's gone from scope on the next run. If you started a staging copy, stop it with
`docker compose ... down`.

## Running many at once

Add each `-f targets/<name>.compose.yml` to the `up` command, or let the agent work through them
one task at a time. Every target in `scope.d/` is in scope; everything else stays refused.
