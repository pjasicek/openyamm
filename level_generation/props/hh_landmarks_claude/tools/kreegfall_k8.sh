#!/bin/bash
# Lane K8's private build of Kreegfall: K9's project (maps/kreegfall) copied to output/hesper_hive/K8/kreegfall,
# generated (gen.py hooks landmarks_k8.apply in) with the current K8 GLBs, built and installed into the K8 mount only. Game runs with
# tools/capture.sh <tour> hh_kreegfall.odm then show the K8 landmarks; the shared root is untouched.
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
SRC=$REPO/level_generation/projects/hesper_hive/maps/kreegfall
K8=$REPO/output/hesper_hive/K8
PROJ=$K8/kreegfall
OYMAP=$REPO/openyamm-studio/build-hesper/oymap
ROOT=$REPO/output/hesper_hive/root
mkdir -p "$PROJ" "$K8/kbuild" "$K8/mount"
rsync -a --delete --exclude __pycache__ "$SRC/" "$PROJ/"
cd "$PROJ"
K8_GLB_BASE="$PROJ" SRC="$SRC" PROJ="$PROJ" python3 - <<'PY'
import os
import sys
from pathlib import Path
sys.path.insert(0, os.environ['SRC'])
import gen
import yaml
proj = Path(os.environ['PROJ'])
gen.write = lambda name, data: (proj / name).write_text(
    yaml.dump(data, Dumper=gen.Dumper, sort_keys=False, width=120, allow_unicode=True))
# gen.py's sketch() applies landmarks_k8 itself (K9 added the hook, 2026-11-25).
gen.write('project.yml', gen.project())
gen.write('plan.yml', gen.plan())
gen.write('sketch.yml', gen.sketch())
gen.write('atmosphere.yml', gen.atmosphere())
print('generated with K8 landmarks')
PY
"$OYMAP" fmt "$PROJ" >/dev/null
"$OYMAP" validate "$PROJ" --assets "$ROOT"
"$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 8 "$OYMAP" build "$PROJ" --assets "$ROOT" --out "$K8/kbuild"
"$OYMAP" install "$PROJ" --mount "$K8/mount" --assets "$ROOT" --build "$K8/kbuild"
