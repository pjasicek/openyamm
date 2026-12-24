#!/usr/bin/env bash
# finish.sh <run name>: after build.sh: far levels, candidate, every game picture, all gates (about 9 min, run in the background). Installs nothing.
P=$(realpath "$(dirname "$0")/.."); S=$P/scripts; n=${1:?run name}; mkdir -p $P/work/tmp; export TMPDIR=$P/work/tmp
bash $S/lods.sh far | tail -1; grep "triangles" $P/work/logs/lods.log | cut -c1-60
bash $S/candidate.sh | grep bound
bash $S/stop_b_game.sh $n
for l in 0 2 3; do python3 -B $S/ingame.py $P ${n}_face$l --world mm7 --ids 256,257,258 --cand --lod $l --face 90 2>&1 | grep exit; done
$P/../claude_shared/gltf_venv/bin/python $S/faces_sheet.py $n 023 $P/review/B_ingame_faces.png
bash $S/final_gates.sh > $P/work/logs/fin.log 2>&1
grep "FAIL\|PASS\|OK\|  ok$\|triangles, " $P/work/logs/fin.log | cut -c1-170; grep -h "SEE M226" $P/work/logs/fin_see_*.log
(builtin cd $P/export; sha256sum mm7_m226.glb mm7_m226_sword_opus.glb > SHA256SUMS; cat SHA256SUMS)
