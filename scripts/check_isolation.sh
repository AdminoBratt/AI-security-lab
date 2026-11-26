#!/usr/bin/env bash
# Proves the sandbox works: the toolbox must reach the lab targets and nothing else.
# Run after `docker compose up -d`:   bash scripts/check_isolation.sh
set -u
check() {
  docker compose exec -T toolbox python -c "
import urllib.request, sys
try:
    urllib.request.urlopen('$1', timeout=8); print('REACHABLE'); sys.exit(0)
except Exception as e:
    print('BLOCKED'); sys.exit(1)" >/dev/null 2>&1
}
fail=0
for url in http://juice-shop:3000/ http://dvwa/ http://ollama:11434/; do
  if check "$url"; then echo "OK      $url is reachable (expected)"; else echo "PROBLEM $url is NOT reachable"; fail=1; fi
done
for url in http://example.com/ http://1.1.1.1/ https://github.com/; do
  if check "$url"; then echo "DANGER  $url is reachable: the sandbox is leaking!"; fail=1; else echo "OK      $url is blocked (expected)"; fi
done
[ $fail -eq 0 ] && echo "Sandbox isolation looks correct." || echo "Fix the problems above before running the agent."
exit $fail
