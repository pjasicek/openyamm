#!/usr/bin/env bash
# C-25, the Treant: copy mm7's mm7_m479.glb ("Treant A") as Kore's own file and give it the palette's `treants` skins
# (blossom A/B/C and russet A/B/C; no credits). The source has no skins and no mask, and its paint is bare bark (no
# leaves; the only pale texels are the teeth): new_mask.py adds a working skin with an empty mask, add_region.py makes
# channel 0 the outer crown twigs by place (the palette's blossom region) and channel 1 the rest of the bark; the teeth
# and green eyes keep the source paint. Rooted body: Standing, Attack, Hit, Death, Dead.
# Re-runnable: level_generation/creatures/kr_treant_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_treant_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm7 --glb mm7_m479.glb --expect-clips Standing,Attack,Hit,Death,Dead
python3 $X/new_mask.py $P/source/mm7_m479.glb $P/work/masked.glb src
python3 $X/add_region.py $P/work/masked.glb $P/work/region_1.glb $P/scripts/crown_region.json --mask-preview $P/work/mask_1
python3 $X/add_region.py $P/work/region_1.glb $P/work/region_2.glb $P/scripts/bark_region.json --mask-preview $P/work/mask_2
python3 $X/preview_tiers.py $P/work/region_2.glb $P/work/source_mask.png src --mask --size 320
python3 $S/reskin.py $P/work/region_2.glb $P/export/kr_treant.glb --family treants --from src --map blossom=0,bark=1 \
    --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_treant.glb
# monsters.yml's rows carry the tier sizes (B 1.15, C 1.3; II B 1.1, II C 1.2) and the build applies them; the Russet
# Treants' base x 1.15 (the family's scale_x, which the build does not apply) goes into their rows here.
python3 $S/copy_binding.py --project $P --world mm7 --source "Treant A" --model kr_treant.glb \
    --factor 1.0 --line "C-25, the Treant" \
    "KR Treant A=kr_treant_a" "KR Treant B=kr_treant_b" "KR Treant C=kr_treant_c" \
    "KR Treant II A=kr_treant_russet_a*1.15" "KR Treant II B=kr_treant_russet_b*1.15" \
    "KR Treant II C=kr_treant_russet_c*1.15"
python3 $X/preview_tiers.py $P/export/kr_treant.glb $P/work/skins.png kr_treant_a kr_treant_b kr_treant_c \
    kr_treant_russet_a kr_treant_russet_b kr_treant_russet_c --size 260
