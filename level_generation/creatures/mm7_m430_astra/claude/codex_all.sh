#!/usr/bin/env bash
# codex_all.sh <set ...>: all at once, the shared slots limit them
for s in "$@";do bash $(dirname "$0")/codex_set.sh $s & sleep 1;done;wait
