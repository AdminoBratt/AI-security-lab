# Attack any project, not just your current ones

The lab is built to take **any** project you own, drop it in, and attack it. One command adds
a target; deleting two files removes it. The sandbox rules (no internet, scope guard, approvals)
apply to every project automatically, so you never lower the safety bar to add one.

> You still only test what you own. The helper makes you confirm ownership, and public internet
> addresses are refused. Put code you don't own nowhere near this.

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

## Remove a project

```bash
rm scope.d/<name>.yaml targets/<name>.compose.yml
```

It's gone from scope on the next run. If you started a staging copy, stop it with
`docker compose ... down`.

## Running many at once

Add each `-f targets/<name>.compose.yml` to the `up` command, or let the agent work through them
one task at a time. Every target in `scope.d/` is in scope; everything else stays refused.
