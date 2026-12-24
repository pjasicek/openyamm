#!/usr/bin/env bash
# codex_all.sh <set ...>: the sets side by side; hair and hands wait for the finished face
S=$(dirname "$(realpath "$0")"); for s in "$@"; do bash $S/codex_repaint.sh $s & done; wait
