#!/usr/bin/env bash
# final.sh <far plan> <name>: whole.sh, then test 2 on every level (film f_<name>), the tiers (t_<name>), the shadows (g_<name>) and the gates
P=$(realpath "$(dirname "$0")/../.."); W=$P/work/reduce; D=$P/scripts/reduce; O=old=$W/before/mm7_m246.glb+$W/before/mm7_m246_sword.glb; N=new=$W/$2/cand.glb+$W/sword1.glb
bash $D/whole.sh $1 $2 2>&1 | grep -v Warn; bash $D/gates.sh $2 > $W/$2/gates.txt 2>&1 &
wait; for i in 1; do python3 -B $D/film.py $W/config.json f_$2 up $O $N; F=$W/film/f_$2; python3 $D/compare.py $F old new sheet=0:$F/LOD0.png:new:1:3600 sheet=1:$F/LOD1.png:new:1:3000 sheet=2:$F/LOD2.png:new:2 sheet=3:$F/LOD3.png:new:3
python3 -B $D/film.py $W/config.json t_$2 tiers=1,2 poses=stand,dead $O $N; F=$W/film/t_$2; python3 $D/compare.py $F old new sheet=0:$F/LOD0.png:new:1:3000 sheet=1:$F/LOD1.png:new:1:3000 sheet=2:$F/LOD2.png:new:2:2400 sheet=3:$F/LOD3.png:new:3; done; echo ALLDONE
