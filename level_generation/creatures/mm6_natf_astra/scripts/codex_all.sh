#!/usr/bin/env bash
# codex_all.sh <sets...>: the sets side by side, every one in its own Codex slot
S="$(dirname "$(realpath "$0")")"; for s in "$@"; do bash "$S/codex_repaint.sh" "$s" & done; wait
