#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
project=$PWD
source=${1:?supply evaluated GLB}
test -s "$source"
cp "$source" export/mm7_m372.pending
mv export/mm7_m372.pending export/mm7_m372.glb
python3 scripts/stage.py
scripts/cook.sh
python3 scripts/receipt.py
sha256sum export/mm7_m372.glb work/runtime_root/worlds/mm7/models/mm7_m372.glb >review/gates/stage.sha256
