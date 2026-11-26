# Put copies of your own projects here

Each folder here is mounted read-only into the sandbox at `/workspace/code`.
The agent can read and scan code only inside this folder (see `code_paths` in `scope.yaml`).

Example:

```bash
git clone https://github.com/you/your-app code/your-app
```

Everything in this folder except this README is ignored by git, so your
project copies are never pushed with the lab.
