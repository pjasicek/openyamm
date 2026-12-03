#!/usr/bin/env bash
set -eu
proj=$PWD
dst="$proj/review/lods"
mkdir -p "$dst"
python3 ../lod_repair_claude/scripts/lod_split.py "$dst" export/mm7_m362.glb
# The official Blender launcher names its log under /tmp explicitly. Route that one template to the project.
mktemp() {
    if [[ $# == 1 && $1 == /tmp/openyamm-creature-blender-XXXXXXXX.log ]]; then
        command mktemp "$TMPDIR/openyamm-creature-blender-XXXXXXXX.log"
    else
        command mktemp "$@"
    fi
}
export -f mktemp
export LOD_RENDER_CULL=1 BLENDER_USER_CONFIG="$proj/work/tmp/blender-config" BLENDER_USER_RESOURCES="$proj/work/tmp/blender-resources"
cd ../../..
msg=$(tools/run_creature_blender.sh level_generation/creatures/mm7_m362_rework_codex/scripts/lod_render.py "$dst" mm7_m362)
cat "${msg#Blender log: }" > "$proj/work/blender.log"
cd "$proj"
python3 ../lod_repair_claude/scripts/lod_score.py "$dst" >review/gates/lods.tsv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('review/gates/lods.tsv'),delimiter='\t'))
assert len(rows)==3
for i,r in enumerate(rows):
    assert float(r['outline_pct'])<[5,6,13][i] and float(r['colour_diff'])<[15,max(16,float(rows[0]['colour_diff'])+3),19.5][i],r
PY
