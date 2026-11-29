#!/usr/bin/env bash
# Kept for old instructions: the real check is scripts/check_isolation.py (works in PowerShell too).
exec python3 "$(dirname "$0")/check_isolation.py" "$@"
