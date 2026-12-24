#!/usr/bin/env bash
# build.sh [project|merge|compose] : paint -> maps -> LOD0 with tiers and glowing eyes (work/lod0.glb). From the given step on.
set -euo pipefail
D=$(dirname "$(dirname "$(realpath "$0")")"); S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; s=${1:-project}
[[ $s == project ]] && { $PY $S/project.py face hair > $D/work/logs/project_a.log & $PY $S/project.py plate skulls > $D/work/logs/project_b.log & $PY $S/project.py handl handr > $D/work/logs/project_c.log; wait; cat $D/work/logs/project_{a,b,c}.log; }
[[ $s != compose ]] && { $PY $S/merge.py Head > $D/work/logs/merge_Head.log & $PY $S/merge.py Body > $D/work/logs/merge_Body.log; wait; cat $D/work/logs/merge_Head.log $D/work/logs/merge_Body.log; }
$PY $S/compose.py | tee $D/work/logs/compose.log
$PY $S/export.py $D/work/maps $D/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0_tiers.glb $D/work/maps/ramps.json | tail -2
e() { python3 -c "import json;t=json.load(open('$S/tune.json'))['eye'];f=lambda v:((v/255+.055)/1.055)**2.4 if v>10.3 else v/255/12.92;print(','.join('%.4f'%f(v) for v in t['$1']))"; }
python3 -B $C/emission.py $D/work/lod0_tiers.glb $D/work/lod0.glb --material NecromancerHead --mask $D/work/maps/eye_glow.png --color necromancer_a=$(e glow_a) --color necromancer_b=$(e glow_b) --color necromancer_c=$(e glow_c) --strength $(python3 -c "import json;print(json.load(open('$S/tune.json'))['eye']['strength'])") | tail -1
for x in 0:m472 1:m472_head; do python3 -B $C/tier_textures.py $D/work/maps/${x#*:}_basecolor.png $D/work/maps/${x#*:}_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_${x#*:} ${x%%:*} | tail -1; done
