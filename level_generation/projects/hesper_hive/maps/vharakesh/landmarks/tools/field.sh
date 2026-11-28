#!/bin/bash
# Build lane V-L's test field of a group and install it into its private mount output/hesper_hive/VL/mount_<group>.
#   tools/field.sh <shelf|crown|hornholt>
set -euo pipefail
G="$1"
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OYMAP=$REPO/openyamm-studio/build-hesper/oymap
ROOT=$REPO/output/hesper_hive/root
VL=$REPO/output/hesper_hive/VL
PROJ=$VL/field_$G
MOUNT=$VL/mount_$G
python3 "$HERE/tools/field.py" "$G"
STEM=$(python3 -c "import yaml;print(yaml.safe_load(open('$PROJ/project.yml'))['id'])")
MID=$(python3 -c "import yaml;print(yaml.safe_load(open('$PROJ/project.yml'))['map_stats']['id'])")
TITLE=$(python3 -c "import yaml;print(yaml.safe_load(open('$PROJ/project.yml'))['name'])")
mkdir -p "$MOUNT" "$VL/build_$G"
"$OYMAP" fmt "$PROJ" >/dev/null
"$OYMAP" validate "$PROJ" --assets "$ROOT"
"$HERE/tools/vl_heavy.sh" 8 "$OYMAP" build "$PROJ" --assets "$ROOT" --out "$VL/build_$G"
"$OYMAP" install "$PROJ" --mount "$MOUNT" --assets "$ROOT" --build "$VL/build_$G"
# Terrain look: Kreegfall's materials and weights (160 grid) under this map's name.
TM=$MOUNT/worlds/hesper/terrain_materials
mkdir -p "$TM"
sed "s/hh_kreegfall_weights/${STEM}_weights/g" "$ROOT/worlds/hesper/terrain_materials/hh_kreegfall.yml" > "$TM/$STEM.yml"
cp "$ROOT/worlds/hesper/terrain_materials/hh_kreegfall_weights0.png" "$TM/${STEM}_weights0.png"
cp "$ROOT/worlds/hesper/terrain_materials/hh_kreegfall_weights1.png" "$TM/${STEM}_weights1.png"
# The map's row (made fresh every build from the root's rows plus this field).
DT=$MOUNT/worlds/hesper/data_tables
mkdir -p "$DT"
{ cat "$ROOT/worlds/hesper/data_tables/map_stats.txt"
  grep -P '^9205\t' "$ROOT/worlds/hesper/data_tables/map_stats.txt" | sed "s/^9205\tKreegfall\thh_kreegfall.odm/$MID\t$TITLE\t$STEM.odm/"
} > "$DT/map_stats.txt"
# Sky: the Shelf's storm, the Crown's eclipse.
SKY=$MOUNT/worlds/hesper/rendering/sky
mkdir -p "$SKY"
THEME=hh_crown_eclipse; [ "$G" = shelf ] && THEME=hh_vhar_storm
python3 - "$ROOT/worlds/hesper/rendering/sky/sky.yml" "$SKY/sky.yml" "$STEM.odm" "$THEME" <<'PY'
import sys
text = open(sys.argv[1]).read()
assert '\nmaps:\n' in text
text = text.replace('\nmaps:\n', f'\nmaps:\n  {sys.argv[3]}:\n    theme: {sys.argv[4]}\n', 1)
open(sys.argv[2], 'w').write(text)
PY
echo "field $G built into $MOUNT"
