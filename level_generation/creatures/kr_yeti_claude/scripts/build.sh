#!/usr/bin/env bash
# C-06 Yeti: Kore's own copy of MM9's Bigfoot with the palette's yeti skins (no credits). The skins start from MM9's
# white tier bf_c (its dark chest, channel 1, is kept); fur = channels 0 (body) and 3 (back), skin = channel 2; the
# fur paint spans 50x in luminance, so its spread is compressed (contrast 0.4, as MM9's own white tier does).
# Re-runnable: level_generation/creatures/kr_yeti_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_yeti_claude
S=level_generation/creatures/kr_shared
python3 $S/copy_body.py --project $P --world mm9 --glb mm9_bigfoot.glb \
    --expect-clips Standing,Walking,AttackMelee,AttackRanged,Hit,Death,Dead,Fidget
python3 $S/reskin.py $P/source/mm9_bigfoot.glb $P/export/kr_yeti.glb --family yetis --from bf_c \
    --map fur=0+3,skin=2 --contrast fur=0.4,skin=0.6 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_yeti.glb
python3 $S/copy_binding.py --project $P --world mm9 --source "MM9 Bigfoot C" --model kr_yeti.glb --factor 1.0 \
    --line "C-06, the Yeti" "KR Yeti A=kr_yeti_a" "KR Yeti B=kr_yeti_b" "KR Yeti C=kr_yeti_c"
python3 level_generation/creatures/xeen_tiers_claude/preview_tiers.py $P/export/kr_yeti.glb $P/work/skins.png \
    kr_yeti_a kr_yeti_b kr_yeti_c
