#!/usr/bin/env bash
# C-24, the Couatl: copy mm8's mm8_m408.glb ("Couatl (winged snake) A") as Kore's own file and give it the palette's
# `couatls` skins (no credits). The source mask uses all four channels, by colour band, each spanning body and wings:
# 0 the dorsal scales and the upper wing and crest, 1 the flank stripe and the middle feathers, 2 the belly and the
# wing tips, 3 the wing's leading-edge band. reskin.py maps scales = 0+2 and plumes = 1+3, so the scales key carries
# each tier (jade, gold, peacock blue) and the plumes key bands the wings and flanks; scales = 0 with plumes = 1+2+3
# made A gold and B orange, too close (work/try_ab.png, 2026-12-05).
# Re-runnable: level_generation/creatures/kr_couatl_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_couatl_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m408.glb \
    --expect-clips Standing,Walk,Run,Attack,Cast,Hit,Death,Dead,Fidget
python3 $X/preview_tiers.py $P/source/mm8_m408.glb $P/work/source_mask.png m408_a m408_b m408_c --mask --size 300
python3 $S/reskin.py $P/source/mm8_m408.glb $P/export/kr_couatl.glb --family couatls --from m408_a \
    --map scales=0+2,plumes=1+3 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_couatl.glb
# monsters.yml's Feathered Elder carries size 1.15 and the build applies it.
python3 $S/copy_binding.py --project $P --world mm8 --source "Couatl (winged snake) A" --model kr_couatl.glb \
    --factor 1.5 --line "C-24, the Couatl" \
    "KR Couatl A=kr_couatl_a" "KR Couatl B=kr_couatl_b" "KR Couatl C=kr_couatl_c"
python3 $X/preview_tiers.py $P/export/kr_couatl.glb $P/work/skins.png kr_couatl_a kr_couatl_b kr_couatl_c --size 300
