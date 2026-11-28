#!/bin/bash
# Build the K8 test field and install it into the private mount (never the shared Hesper root).
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")" && pwd)"
OYMAP=$REPO/openyamm-studio/build-hesper/oymap
ROOT=$REPO/output/hesper_hive/root
K8=$REPO/output/hesper_hive/K8
mkdir -p "$K8/mount" "$K8/build"
python3 "$HERE/gen.py"
"$OYMAP" fmt "$HERE" >/dev/null
"$OYMAP" validate "$HERE" --assets "$ROOT"
"$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 8 "$OYMAP" build "$HERE" --assets "$ROOT" --out "$K8/build"
"$OYMAP" install "$HERE" --mount "$K8/mount" --assets "$ROOT" --build "$K8/build"
# Terrain look: Cinder's materials and weights under this map's name (a level field needs no weights of its own).
TM=$K8/mount/worlds/hesper/terrain_materials
mkdir -p "$TM"
sed 's/hh_cinder_weights/hh_k8field_weights/g' "$ROOT/worlds/hesper/terrain_materials/hh_cinder.yml" > "$TM/hh_k8field.yml"
cp "$ROOT/worlds/hesper/terrain_materials/hh_cinder_weights0.png" "$TM/hh_k8field_weights0.png"
cp "$ROOT/worlds/hesper/terrain_materials/hh_cinder_weights1.png" "$TM/hh_k8field_weights1.png"
# The map's row: the root's map_stats plus 9298 (made fresh every build, so the root's own rows stay current).
DT=$K8/mount/worlds/hesper/data_tables
mkdir -p "$DT"
{ cat "$ROOT/worlds/hesper/data_tables/map_stats.txt"
  grep -P '^9201\t' "$ROOT/worlds/hesper/data_tables/map_stats.txt" | sed 's/^9201\tCinder Reach\thh_cinder.odm/9298\tK8 Landmark Field\thh_k8field.odm/'
} > "$DT/map_stats.txt"
# Cinder's sky theme for the field (a copy of the root's sky.yml with this map added).
SKY=$K8/mount/worlds/hesper/rendering/sky
mkdir -p "$SKY"
python3 - "$ROOT/worlds/hesper/rendering/sky/sky.yml" "$SKY/sky.yml" <<'PY'
import sys
text = open(sys.argv[1]).read()
assert '\nmaps:\n' in text
text = text.replace('\nmaps:\n', '\nmaps:\n  hh_k8field.odm:\n    theme: hh_cinder\n', 1)
open(sys.argv[2], 'w').write(text)
PY
