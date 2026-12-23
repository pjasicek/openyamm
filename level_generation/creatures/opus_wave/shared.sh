#!/usr/bin/env bash
# shared.sh <command...>: run an install or an edit script for a shared file (actors.yml, astra_prompts/README.md, ...) alone.
D="$(cd "$(dirname "$0")" && pwd)"; exec flock -w 900 "$D/locks/shared.lock" "$@"
