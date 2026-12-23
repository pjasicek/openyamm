#!/usr/bin/env bash
# head_quick.sh <from: shape|paint|maps> <out.png>: like head_all.sh with the UVs kept; pictures: bust in three views and a close-up of the new head only
set -eo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; cd $P; V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; f=$1
[[ $f == shape ]] && { python3 -B scripts/head_src.py; $V -B scripts/new_head.py | grep -E "UVs|hair |open"; $V -B scripts/head_hi.py > /dev/null; CAP=16 bash scripts/bl.sh "head_bake.py" -- "bake.py Head ao" | grep -E "^==|rror"; f=paint; }
[[ $f == paint ]] && { $V -B scripts/head_paint.py; f=maps; }
bash scripts/maps.sh head | grep -E "face grade|lid edge|rror|WROTE"
bash scripts/bl.sh "headcmp.py $2 new=work/lod0.glb:a res=640 size=.34 clay=0 az=0,40,90,180" -- "view.py work/lod0.glb ${2%.png}_zoom.png a cols=2 res=900 Standing:0:0/0:@B_Head+0,-.02,.035:.19 Standing:0:40/0:@B_Head+0,-.02,.035:.19" | grep -E "^==|rror"
