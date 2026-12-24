#!/usr/bin/env bash
# paint_sets.sh <set...>: the painter works on all named sets at the same time (codex_slot.sh keeps the common cap)
D=$(dirname "$(readlink -f "$0")"); for s in "$@"; do bash "$D/codex_repaint.sh" "$s" & done; wait
