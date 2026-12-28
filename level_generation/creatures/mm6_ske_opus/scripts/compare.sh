#!/usr/bin/env bash
# compare.sh <out png relative to P>: five standing views at equal height; rows sprite, new game mesh, installed model (its own stand)
D="$(cd "$(dirname "$0")" && pwd)"; P="$D/.."; W="$P/work/tmp/cmp"; S="$P/../opus_wave/leadg_stills.sh"; R="$P/../../.."
V=v0=0:0,v1=-45:0,v2=-90:0,v3=-135:0,v4=180:0; export MODE=${MODE-grey} SIZE=900
"$S" "$P/work/tools/export/ske.glb" "$W/new" Standing:0 "$V" "$P/export/mm6_ske_sword_opus.glb=Sword" || exit 1
[ -f "$W/old/v4.png" ] || "$S" "$R/assets_source/worlds/mm6/models/mm6_ske.glb" "$W/old" Standing:0 "$V" "$R/assets_source/worlds/mm6/models/mm6_ske_sword.glb=Sword" || exit 1
python3 "$D/compare.py" "$P/$1"
