#!/usr/bin/env bash
# head_show.sh <name>: after head_quick.sh or head_all.sh: old | installed | candidate sheets in review/, and the LOD0-only candidate in the game (three tiers, close and at play distance). Installs nothing.
set -eo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; cd $P; export TMPDIR=$P/work/tmp
bash scripts/bl.sh "headcmp.py work/tmp/$1.png old=work/before_install/assets_source/worlds/mm6/models/mm6_arc1.glb installed=work/stateB4/export/mm6_arc1.glb candidate=work/lod0.glb:a res=640 size=.34 az=0,40,90,180" | grep -E "^==|rror"
python3 -B scripts/head_stop.py work/tmp/$1.png - review/$1
SRC=$P/work/lod0.glb bash scripts/candidate.sh | tail -2
for i in 1 2; do python3 -B scripts/ingame.py $P ${1}_near --world mm6 --ids 475,476,477 --cand 2>&1 | tail -2; ls review/ingame/${1}_near/*.png > /dev/null 2>&1 && break; done
