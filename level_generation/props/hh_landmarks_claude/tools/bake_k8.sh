#!/bin/bash
# Bake lane K8's private Kreegfall (the game refuses a bake made for other geometry): a bake root
# output/hesper_hive/K8/broot (the shared root's top folders linked, worlds/hesper hard-linked because the game reads
# no file symlinks in a world, K8's built hh_kreegfall in place of the installed one), the Hesper bake profile of
# maps/bake.py (kreegfall), the result copied into the K8 mount. Blender in a slot (cap 16).
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
K8=$REPO/output/hesper_hive/K8
WORK=$K8/bake
mkdir -p "$WORK"
python3 - <<'PY'
import os
import shutil
from pathlib import Path
repo = Path('/home/pjasicek/github/OpenYAMM')
root, k8 = repo / 'output/hesper_hive/root', repo / 'output/hesper_hive/K8'
br = k8 / 'broot'
if br.exists():
    shutil.rmtree(br)  # hard links and symlinks only: the shared root's files stay
(br / 'worlds').mkdir(parents=True)
for top in ('campaigns', 'engine', 'languages'):
    (br / top).symlink_to((root / top).resolve(), target_is_directory=True)
for w in (root / 'worlds').iterdir():
    if w.name != 'hesper':
        (br / 'worlds' / w.name).symlink_to(w.resolve(), target_is_directory=True)
# Hard-link copy (never written through: replaced files are unlinked first).
shutil.copytree(root / 'worlds/hesper', br / 'worlds/hesper', copy_function=os.link, symlinks=True)
maps, lua = br / 'worlds/hesper/maps', br / 'worlds/hesper/events/maps'
for name in ('hh_kreegfall.odm', 'hh_kreegfall.scene.yml', 'hh_kreegfall.studio.yml', 'hh_kreegfall.lighting',
             'hh_kreegfall.bake.json'):
    (maps / name).unlink(missing_ok=True)
(lua / 'hh_kreegfall.lua').unlink(missing_ok=True)
mount = k8 / 'mount/worlds/hesper'
for name in ('hh_kreegfall.odm', 'hh_kreegfall.scene.yml', 'hh_kreegfall.studio.yml'):
    shutil.copy2(mount / 'maps' / name, maps / name)
shutil.copy2(mount / 'events/maps/hh_kreegfall.lua', lua / 'hh_kreegfall.lua')
PY
# The profile maps/bake.py uses for Kreegfall.
cd "$REPO/level_generation/projects/hesper_hive/maps"
python3 - "$WORK/profile.yml" <<'PY'
import json, sys
sys.path.insert(0, '../art/tools')
from hh_sky import SUN_AZIMUTH, SUN_ELEVATION
profile = dict(world='hesper', map='hh_kreegfall.odm', units_per_texel=32, samples=64, azimuth=SUN_AZIMUTH,
               elevation=SUN_ELEVATION, sun_energy=1.0, sky_energy=0.26, building_page_size=1024, terrain_size=1024,
               decoration_shadows=True, preview_position=[-23808, -20480, 3800], preview_target=[-2048, -7168, 1200])
open(sys.argv[1], 'w').write(json.dumps(profile, indent=2) + '\n')
PY
cd "$REPO"
while pgrep -x cmake >/dev/null; do sleep 5; done   # the bake runs the build-hesper game binary
level_generation/projects/hesper_hive/tools/slot.sh 16 blender --background --factory-startup --threads 8 \
  --python-exit-code 1 --python tools/lighting/bake_outdoor.py -- --profile "$WORK/profile.yml" --output "$WORK" \
  --assets "$K8/broot" --sources "$REPO/output/hesper_hive/assets_source" \
  --game-binary "$REPO/build-hesper/game/openyamm" > "$WORK/bake.log" 2>&1 || { tail -5 "$WORK/bake.log"; exit 1; }
cp "$WORK/hh_kreegfall.lighting" "$WORK/hh_kreegfall.bake.json" "$K8/mount/worlds/hesper/maps/"
echo "baked into the K8 mount"
