#!/usr/bin/env bash
D=$(dirname "$(realpath "$0")")
for s in vest trousers sleeve armour legs belt helmet plume locks arm hands sword; do bash "$D/codex_paint.sh" $s & done
( bash "$D/codex_paint.sh" face; bash "$D/codex_paint.sh" head ) & wait; ls -la "$D/../references_paint"
