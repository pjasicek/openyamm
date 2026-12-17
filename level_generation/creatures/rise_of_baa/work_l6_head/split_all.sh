#!/usr/bin/env bash
# L6 head route: staged head-split copies of the five bases (work/before_texpass/<stem>_headsplit.glb), and a split of
# each family's current body-applied GLB (work/applied.glb) into work/head_split_check_applied.glb for the identity test.
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
for spec in servant:mm7_m274 devotee:mm6_sor1 prophet:mm7_m174 recruit:mm7_m226 crossbowman:mm7_m154; do
    f=${spec%%:*}; st=${spec##*:}
    P=$C/rob_${f}_claude
    echo "== $f"
    python3 $S/l6_head_split.py $f $P/work/before_texpass/$st.glb $P/work/before_texpass/${st}_headsplit.glb | cut -c1-900
    python3 $S/l6_head_split.py $f $P/work/applied.glb $P/work/head_split_check_applied.glb | tail -1
    python3 $C/rise_of_baa/work_l6_head/same_head_prim.py $f $P/work/before_texpass/${st}_headsplit.glb $P/work/head_split_check_applied.glb
done
