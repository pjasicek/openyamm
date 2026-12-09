#!/usr/bin/env bash
# C-15, the Snap Pod: copy mm9's mm9_lobberpod.glb ("MM9 Lobber A") as Kore's own file and give it the palette's `snap_pods` skins (no
# credits). Re-runnable: level_generation/creatures/kr_snap_pod_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_snap_pod_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm9 --glb mm9_lobberpod.glb --expect-clips Standing,AttackMelee,Hit,Death,Dead
python3 $S/reskin.py $P/source/mm9_lobberpod.glb $P/export/kr_snap_pod.glb --family snap_pods --from pod_a --map pod=0,legs=1 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_snap_pod.glb
python3 $S/copy_binding.py --project $P --world mm9 --source "MM9 Lobber A" --model kr_snap_pod.glb \
    --factor 1.4 --line "C-15, the Snap Pod" "KR Snap Pod=kr_snap_pod" "KR Snap Pod II=kr_snap_pod"
python3 $X/preview_tiers.py $P/export/kr_snap_pod.glb $P/work/skins.png kr_snap_pod 
