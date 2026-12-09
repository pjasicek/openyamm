#!/usr/bin/env bash
# C-05 Rime Walker: copy MM8's Crystal Walker as Kore's own file and give it the palette's rime skins (no credits).
# The source has no skins and no mask (one look, tiers by scale): new_mask.py adds a working skin with an empty mask,
# add_region.py fills channel 0 with the crystal body (not the yellow eyes), reskin.py makes the Kore skins.
# Re-runnable: level_generation/creatures/kr_rime_walker_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_rime_walker_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m596.glb --expect-clips Standing,Walk2,Attack,Hit,Death,Dead,Fidget
python3 $X/new_mask.py $P/source/mm8_m596.glb $P/work/masked.glb src
python3 $X/add_region.py $P/work/masked.glb $P/work/with_region.glb $P/scripts/crystal_region.json \
    --mask-preview $P/work/crystal_mask
python3 $S/reskin.py $P/work/with_region.glb $P/export/kr_rime_walker.glb --family rime_walkers --from src \
    --map crystal=0 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_rime_walker.glb
python3 $S/copy_binding.py --project $P --world mm8 --source "Crystal Walker A" --model kr_rime_walker.glb \
    --factor 1.0 --line "C-05, the Rime Walker" "KR Rime Walker A=kr_rime_walker_a" \
    "KR Rime Walker B=kr_rime_walker_b" "KR Rime Walker C=kr_rime_walker_c"
python3 $X/preview_tiers.py $P/export/kr_rime_walker.glb $P/work/skins.png \
    kr_rime_walker_a kr_rime_walker_b kr_rime_walker_c
