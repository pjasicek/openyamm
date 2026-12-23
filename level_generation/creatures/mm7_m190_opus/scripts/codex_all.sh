#!/usr/bin/env bash
# codex_all.sh [sheets]: all picture sheets at once, the head's side views after its front
D=$(dirname "$(realpath "$0")")
if [[ $# -gt 0 ]]; then for s in "$@"; do bash "$D/codex_paint.sh" $s & done; wait; else
for s in armour pauldrons helmet boots bracers belt collar rags arms hands beard braidL braidR moustache hair; do bash "$D/codex_paint.sh" $s & done
( bash "$D/codex_paint.sh" face; bash "$D/codex_paint.sh" head ) & wait; fi; ls -la "$D/../references_paint"
