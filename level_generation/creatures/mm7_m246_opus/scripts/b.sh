#!/usr/bin/env bash
# b.sh "<cap> <script.py> [args]" ...: independent steps at once
D=$(dirname "$(realpath "$0")"); for j in "$@"; do (r=$("$D/bl.sh" $j 2>&1); echo "== $j -> $?"; echo "$r" | tail -${T:-8}) & done; wait
