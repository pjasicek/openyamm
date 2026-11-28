#!/usr/bin/env bash
# Lane O's scratch root output/hesper_hive/O/root: lane W's root (links) with its worlds/hesper mirrored, plus
# interim copies of MM6 textures under lane T's names for every hh_* face texture T has not installed yet. Only for
# layout builds and pictures: nothing built against it is called done (lanes/O.md).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../../../.." && pwd)"
W="$REPO/output/hesper_hive/root"
R="$REPO/output/hesper_hive/O/root"
mkdir -p "$R/worlds/hesper"
for n in engine campaigns languages; do ln -sfn "$REPO/assets_dev/$n" "$R/$n"; done
for w in mm6 mm7 mm8 mm9 xeen; do ln -sfn "$REPO/assets_dev/worlds/$w" "$R/worlds/$w"; done
H="$R/worlds/hesper"
for entry in "$W"/worlds/hesper/*; do
  name="$(basename "$entry")"
  case "$name" in
    data_tables) mkdir -p "$H/data_tables"; rsync -a --delete "$entry/" "$H/data_tables/" ;;
    maps|textures_x4) ;;
    *) ln -sfn "$entry" "$H/$name" ;;
  esac
done
mkdir -p "$H/textures_x4" "$H/maps"
# T's installed textures win; else an interim MM6 copy.
S="$REPO/assets_dev/worlds/mm6/textures_x4"
for pair in hh_flesh_wall:hvwl3 hh_flesh_floor:hvflorb hh_chitin_panel:hvflore hh_chitin_floor:hvflord \
  hh_chitin_girder:hvtrim2 hh_bone:hvtrim4 hh_horn:hvtrim3 hh_basalt_dressed:6voltyl hh_basalt_rough:6voltyl \
  hh_obsidian_floor:hvflorc hh_lava_crust:hvflorh hh_ember_grate:hvdorc hh_scorched_iron:hvdord hh_membrane:hvwl3a \
  hh_door_jaw:hvdore hh_door_iris:hvdorf hh_alloy_wall:d6wlactr hh_alloy_floor:d6flora hh_alloy_trim:d6ebeam \
  hh_alloy_light:d6uniqa; do
  n=${pair%%:*}; s=${pair##*:}
  if [ -f "$W/worlds/hesper/textures_x4/$n.oytex" ]; then
    ln -sfn "$W/worlds/hesper/textures_x4/$n.oytex" "$H/textures_x4/$n.oytex"
  else
    cp --remove-destination "$S/$s.oytex" "$H/textures_x4/$n.oytex"
  fi
done
echo "scratch root ready: $R"
