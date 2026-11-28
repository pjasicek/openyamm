#!/usr/bin/env bash
# One ladder candidate as a runtime-like LOD0 GLB (no LODs): export_cand.py -> swap_lod0.py into the project export
# (work/before/hh_cerberus_project_export.glb). Usage: scripts/cand_glb.sh <ladder label> <Cand_NN> -> work/cand_<label>_<NN>.glb
set -euo pipefail
cd "$(dirname "$0")/.."
BL="scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
cp work/ladder_$1.blend work/ladder.blend
REA_CAND=$2 REA_NODE=Cerberus $BL -P scripts/export_cand.py 2>&1 | grep -E "FLOOR|EXPORTED|Error"
python3 scripts/swap_lod0.py work/before/hh_cerberus_project_export.glb work/cand_export.glb work/cand_$1_${2#Cand_}.glb Cerberus
