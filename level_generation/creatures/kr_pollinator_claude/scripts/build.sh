#!/usr/bin/env bash
# C-18, the Pollinator: copy mm8's mm8_m556.glb ("Wasp Warrior A") as Kore's own file and give it the palette's `pollinators` skins (no
# credits). The source's MM8 sword and shield are left off (stint 8: b02's Pollinator is a bumblebee with no
# weapon, and a Kore body references no other world's model). Re-runnable: level_generation/creatures/kr_pollinator_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_pollinator_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m556.glb --expect-clips Fly,Attack,Hit,Death,Dead
python3 $X/add_region.py $P/source/mm8_m556.glb $P/work/region_1.glb $P/scripts/bands_region.json --mask-preview $P/work/mask_1
python3 $X/add_region.py $P/work/region_1.glb $P/work/region_2.glb $P/scripts/dark_region.json --mask-preview $P/work/mask_2
python3 $S/reskin.py $P/work/region_2.glb $P/export/kr_pollinator.glb --family pollinators --from wasp_a --map bands=1,dark=2,wings=0 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_pollinator.glb
python3 $S/copy_binding.py --project $P --world mm8 --source "Wasp Warrior A" --model kr_pollinator.glb \
    --set "attachments=[]" --factor 1.0 --line "C-18, the Pollinator" "KR Pollinator A=kr_pollinator_a" "KR Pollinator B=kr_pollinator_b" "KR Pollinator C=kr_pollinator_c" "KR Pollinator D=kr_pollinator_a"
python3 $X/preview_tiers.py $P/export/kr_pollinator.glb $P/work/skins.png kr_pollinator_a kr_pollinator_b kr_pollinator_c 
