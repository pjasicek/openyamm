#!/usr/bin/env bash
# Codex masters for every prop, six at a time (each run takes a shared Codex slot).
cd "$(dirname "$0")/.."
printf '%s\n' "$@" | xargs -P 6 -I{} sh -c 'python3 scripts/kit.py codex {} >> work/masters.log 2>&1'
echo MASTERS_ALL_DONE >> work/masters.log
