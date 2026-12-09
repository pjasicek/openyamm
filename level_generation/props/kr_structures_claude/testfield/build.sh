#!/bin/bash
# Build lane P's test field (kr_pfield.odm, map 9397) and install it into lane P's private mount only
# (output/kore/P/mount), never into the package: PLAN.md 10.14, P.md section 6. Binaries from output/kore/bin.
#   ./build.sh            (gen.py first; the build holds a Kore heavy slot, cap 8)
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")" && pwd)"
OYMAP=$REPO/output/kore/bin/oymap
ROOT=$REPO/output/kore/root
P=$REPO/output/kore/P
SLOT=$REPO/level_generation/props/kr_structures_claude/tools/p_heavy.sh
mkdir -p "$P/mount" "$P/testfield/build"
python3 "$HERE/gen.py"
"$OYMAP" fmt "$HERE" >/dev/null
"$OYMAP" validate "$HERE" --assets "$ROOT"
"$SLOT" 8 "$OYMAP" build "$HERE" --assets "$ROOT" --out "$P/testfield/build"
"$OYMAP" install "$HERE" --mount "$P/mount" --assets "$ROOT" --build "$P/testfield/build"
# The map's rows in the mount: the root's tables plus 9397 (made fresh every build, so the root's rows stay current).
DT=$P/mount/worlds/kore/data_tables
mkdir -p "$DT"
{ grep -v -P '^9397\t' "$ROOT/worlds/kore/data_tables/map_stats.txt"
  grep -P '^9306\t' "$ROOT/worlds/kore/data_tables/map_stats.txt" | sed 's/^9306\tKore Proof Field\tkr_p1.odm/9397\tLane P Test Field\tkr_pfield.odm/'
} > "$DT/map_stats.txt.tmp" && mv "$DT/map_stats.txt.tmp" "$DT/map_stats.txt"
B=$(python3 -c "import json; print(int(json.load(open('$P/testfield/build/build.json')).get('outdoor_bounds', 11571)))" 2>/dev/null || echo 11571)
{ grep -v '^kr_pfield.odm' "$ROOT/worlds/kore/data_tables/map_navigation.txt"
  printf 'kr_pfield.odm\t-%s\t%s\t-%s\t%s\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n' "$B" "$B" "$B" "$B"
} > "$DT/map_navigation.txt.tmp" && mv "$DT/map_navigation.txt.tmp" "$DT/map_navigation.txt"
# Firstleaf's morning sky for the field (a copy of the root's sky.yml with this map added).
SKY=$P/mount/worlds/kore/rendering/sky
mkdir -p "$SKY"
python3 - "$ROOT/worlds/kore/rendering/sky/sky.yml" "$SKY/sky.yml" <<'PY'
import sys
text = open(sys.argv[1]).read()
entry = '  kr_pfield.odm:\n    theme: kr_first_morning\n'
if '\nmaps:\n' in text:
    text = text.replace('\nmaps:\n', '\nmaps:\n' + entry, 1)
else:
    text = text.rstrip('\n') + '\nmaps:\n' + entry
open(sys.argv[2], 'w').write(text)
PY
# Terrain look: kr_p1's materials (lane O) under this map's name, every node meadow (a level field needs no more).
TM=$P/mount/worlds/kore/terrain_materials
mkdir -p "$TM"
python3 - "$ROOT/worlds/kore/terrain_materials/kr_p1.yml" "$TM" <<'PY'
import sys
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
text = open(src).read().replace('kr_p1_weights', 'kr_pfield_weights')
open(f'{out}/kr_pfield.yml', 'w').write('# lane P test field: kr_p1.yml (lane O) renamed by testfield/build.sh\n' + text)
side = 96 * 16   # the field's side (96 since stint 4) x 16
w0 = np.zeros((side, side, 4), np.uint8)
w0[..., 0] = 255
Image.fromarray(w0, 'RGBA').save(f'{out}/kr_pfield_weights0.png')
Image.fromarray(np.zeros((side, side, 4), np.uint8), 'RGBA').save(f'{out}/kr_pfield_weights1.png')
PY
echo "installed kr_pfield.odm into $P/mount (bounds $B)"
