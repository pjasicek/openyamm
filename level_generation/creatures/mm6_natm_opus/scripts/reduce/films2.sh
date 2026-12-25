#!/usr/bin/env bash
# films2.sh <tag>: the two extra films of old and <tag>: walk and run from four sides (skygaps.py lays them on a bright ground); close shadows at model_shadow_quality 3
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/reduce/film.py mm6_natm"
for t in old "$1"; do G=$P/work/reduce/$t.glb; S=$P/work/reduce/mm6_natm_spear_opus.glb; [[ $t == old ]] && { G=$P/work/before_reduce/mm6_natm.glb; S=$P/work/before_reduce/mm6_natm_spear_opus.glb; }
VIEWS=sky $V ${t}_sky "$G" weapon="$S" weapon="${S/spear/buckler}" shots=1:550,2:440,3:330,0:550,0:440,0:330
$V ${t}_shadow "$G" weapon="$S" weapon="${S/spear/buckler}" shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 views=sf,sq,a1,a4,c2,dh shots=0:500,1:500,2:500,3:500; done
