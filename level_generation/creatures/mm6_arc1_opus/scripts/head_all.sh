#!/usr/bin/env bash
# head_all.sh <out.png>: the whole head from the source on: shape, UVs, bakes, paint, maps, pictures
set -eo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; cd $P; V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
python3 -B scripts/head_src.py > /dev/null; $V -B scripts/new_head.py | grep -E '^hair|open edges|UVs'; bash scripts/bl.sh "headclay.py ${1%.png}_clay.png az=0,40,90,180 cols=4 res=560 size=.31 at=0,-.03,1.585" | grep -E "^==|rror"; [[ ${CLAY:-} ]] && exit 0
bash scripts/bl.sh "uv.py Head" | grep -E "^==|rror|UV Head|px per"; bash scripts/head_round.sh hi $1
bash scripts/bl.sh "view.py work/lod0.glb ${1%.png}_zoom.png a cols=2 res=900 Standing:0:0/0:@B_Head+0,-.02,.035:.19 Standing:0:40/0:@B_Head+0,-.02,.035:.19" | grep -E "^==|rror"
