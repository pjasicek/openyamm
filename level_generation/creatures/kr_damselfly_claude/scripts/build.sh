#!/usr/bin/env bash
# C-19, the Damselfly: copy mm7's mm7_m186.glb ("Dragonfly A") as Kore's own file and give it the palette's `damselflies` skins (no
# credits). Re-runnable: level_generation/creatures/kr_damselfly_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_damselfly_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm7 --glb mm7_m186.glb --expect-clips Fly,Attack,Hit,Death,Dead
python3 $X/add_region.py $P/source/mm7_m186.glb $P/work/region_1.glb $P/scripts/body_region.json --mask-preview $P/work/mask_1
python3 $S/reskin.py $P/work/region_1.glb $P/export/kr_damselfly.glb --family damselflies --from m186_a --map body=1,wings=0 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_damselfly.glb
python3 $S/copy_binding.py --project $P --world mm7 --source "Dragonfly A" --model kr_damselfly.glb \
    --factor 1.4 --line "C-19, the Damselfly" "KR Damselfly A=kr_damselfly_a" "KR Damselfly B=kr_damselfly_b" "KR Damselfly C=kr_damselfly_c"
python3 $X/preview_tiers.py $P/export/kr_damselfly.glb $P/work/skins.png kr_damselfly_a kr_damselfly_b kr_damselfly_c 
