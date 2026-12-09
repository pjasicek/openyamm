#!/usr/bin/env bash
# C-16, the Snapdragon: copy mm9's mm9_lobber.glb ("MM9 Lobber C") as Kore's own file and give it the palette's `snapdragons` skins (no
# credits). Re-runnable: level_generation/creatures/kr_snapdragon_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_snapdragon_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm9 --glb mm9_lobber.glb --expect-clips Standing,AttackRanged,Cast,Hit,Death,Dead
python3 $S/reskin.py $P/source/mm9_lobber.glb $P/export/kr_snapdragon.glb --family snapdragons --from lobber_a --map head=0,stem=1 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_snapdragon.glb
python3 $S/copy_binding.py --project $P --world mm9 --source "MM9 Lobber C" --model kr_snapdragon.glb \
    --factor 1.3 --line "C-16, the Snapdragon" "KR Snapdragon A=kr_snapdragon_a" "KR Snapdragon B=kr_snapdragon_b" "KR Snapdragon C=kr_snapdragon_c"
python3 $X/preview_tiers.py $P/export/kr_snapdragon.glb $P/work/skins.png kr_snapdragon_a kr_snapdragon_b kr_snapdragon_c 
