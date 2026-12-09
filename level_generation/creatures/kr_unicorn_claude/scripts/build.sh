#!/usr/bin/env bash
# C-26, the Unicorn: copy mm8's mm8_m544.glb ("Unicorn A") as Kore's own file and give it the palette's `unicorns`
# skins (no credits). The source mask holds the coat (0) and the mane and tail (1); scripts/ribbon_bands.py cuts the
# palette's ribbon (2) out of channel 1 as bands across the mane and tail, by the bind-pose point under each texel.
# The horn and hooves keep the source paint. The Cast clip (unicorn.lua's mend) stays bound as animation.cast.
# Re-runnable: level_generation/creatures/kr_unicorn_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_unicorn_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m544.glb \
    --expect-clips Standing,Walk2,Running,Attack,Cast,Hit,Death,Dead,Fidget --expect-nodes HornTip,Neck1
python3 $P/scripts/ribbon_bands.py $P/source/mm8_m544.glb $P/work/ribbon.glb $P/scripts/ribbon_bands.json \
    --preview $P/work/ribbon_mask.png
# The file's first mesh is the BreathCloud card: --mesh 1 draws the body.
python3 $X/preview_tiers.py $P/work/ribbon.glb $P/work/source_mask.png unicorn --mask --size 320 --mesh 1
python3 $S/reskin.py $P/work/ribbon.glb $P/export/kr_unicorn.glb --family unicorns --from unicorn \
    --map coat=0,mane=1,ribbon=2 --drop-source
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_unicorn.glb
# monsters.yml's Herd Sire carries size 1.12 and the build applies it.
python3 $S/copy_binding.py --project $P --world mm8 --source "Unicorn A" --model kr_unicorn.glb \
    --factor 1.0 --line "C-26, the Unicorn" \
    "KR Unicorn A=kr_unicorn_a" "KR Unicorn B=kr_unicorn_b" "KR Unicorn C=kr_unicorn_c"
python3 $X/preview_tiers.py $P/export/kr_unicorn.glb $P/work/skins.png kr_unicorn_a kr_unicorn_b kr_unicorn_c \
    --size 320 --mesh 1
