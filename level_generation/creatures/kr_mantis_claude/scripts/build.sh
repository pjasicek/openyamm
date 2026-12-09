#!/usr/bin/env bash
# C-12 Orchid Mantis and the Pale Lady: copy Xeen's mantis as Kore's own file and give it the palette's orchid skins
# (no credits). The source's four mask channels are all used (body, joint rings, eyes, the abdomen band) and its red
# abdomen has none: extend_region.py lets channel 2 (the eyes) take the abdomen too, then reskin.py maps body = 0 and
# petals = 1+2+3 (rings, eyes and abdomen, band).
# Re-runnable: level_generation/creatures/kr_mantis_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_mantis_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world xeen --glb xeen_mantis.glb \
    --expect-clips Standing,Walking,Attack,Hit,Death,Dead,Fidget --expect-nodes Head,Thorax
python3 $S/extend_region.py $P/source/xeen_mantis.glb $P/work/abdomen.glb $P/scripts/abdomen_region.json
python3 $S/reskin.py $P/work/abdomen.glb $P/work/skins.glb --family mantises --from mantis_a \
    --map body=0,petals=1+2+3 --drop-source
# The Pale Lady's own death (a boss): she rears on her thorax, shuddering, then the family's fall plays faster.
python3 $S/boss_death.py $P/work/skins.glb $P/export/kr_mantis.glb --node Thorax --degrees -38 --rear 0.5 \
    --shudder 7 --seconds 1.4 --lift Body
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_mantis.glb
python3 $S/copy_binding.py --project $P --world xeen --source "Xeen Mantis A" --model kr_mantis.glb \
    --factor 1.0 --line "C-12, the Orchid Mantis and the Pale Lady" "KR Mantis A=kr_mantis_a" \
    "KR Mantis B=kr_mantis_b" "KR Mantis C=kr_mantis_c" "KR Pale Lady=kr_pale_lady" --boss-death "KR Pale Lady"
python3 $X/preview_tiers.py $P/export/kr_mantis.glb $P/work/skins.png kr_mantis_a kr_mantis_b kr_mantis_c kr_pale_lady
