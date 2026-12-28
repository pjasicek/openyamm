#!/usr/bin/env bash
# stopa_all.sh: everything for STOP A from the current work/fin_*.npz: tables, gates, look corners, posed meshes, stills, films, sheets.
P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
$V $P/scripts/model_table.py | grep -E "OVER|limit"; $V $P/scripts/look.py > /dev/null; FIN=work/look $V $P/scripts/glb_grey.py $P/work/look.glb | tail -1; $V $P/scripts/trace_plot.py; $V $P/scripts/posed.py
bash $P/scripts/gates_final.sh 2.34 | grep -E "OVER|PASSED|FAILED|SPIN|during|  ok|robe" | cut -c1-120; $V $P/scripts/cloth_motion.py > $P/review/stopA/gates/cloth_motion.txt 2>&1
W="view=0:0,-45:0,-90:0,-135:0,180:0 at=.12,0,.92 size=1.92 asp=.72 res=1000"
bash $P/scripts/bl.sh "grey.py work/tmp/b_h.png s_poseH which=high $W" "grey.py work/tmp/b_l.png s_poseL which=low $W" "grey.py work/tmp/b_o.png s_poseO which=low cull=0 $W" 2>&1 | grep -E "Err"
$V $P/scripts/stopa_body.py; bash $P/scripts/stopa_films.sh; $V $P/scripts/stopa_head.py; $V $P/scripts/overlay.py $P/review/stopA/5_outline_stand.png Standing:0=sa 01234 4 | tail -1; $V $P/scripts/overlay.py $P/review/stopA/5_outline_draw.png Attack:25=af 0124 4 | tail -1; bash $P/scripts/holes.sh | grep "rays"
