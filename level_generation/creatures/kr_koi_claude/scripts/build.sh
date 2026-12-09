#!/usr/bin/env bash
# C-09 Koi Serpent and the Thawed: copy MM7's Sea Monster (a shark) as Kore's own file and give it the palette's koi
# skins (no credits). Its mask has one channel (the back): kr_shared/pattern_region.py replaces it with ground,
# kohaku patches (3D noise on the bind pose, above the white belly) and fins (the fin bones, the dorsal and tail fins
# by box), scripts/koi_pattern.json; reskin.py maps ground = 0, patches = 1, fins = 2.
# Re-runnable: level_generation/creatures/kr_koi_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_koi_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm7 --glb mm7_m394.glb \
    --expect-clips Standing,Walking,Attack,Hit,Death,Dead --expect-nodes Fin_L,Fin_R,Head,Jaw,Socket_Mouth
python3 $S/pattern_region.py $P/source/mm7_m394.glb $P/work/pattern.glb $P/scripts/koi_pattern.json \
    --preview $P/work/pattern_mask.png
python3 $S/reskin.py $P/work/pattern.glb $P/work/skins.glb --family koi --from m394_a \
    --map ground=0,patches=1,fins=2 --drop-source
# The Thawed's own death (a boss): it rears its head and thrashes, rolling, then the family's death plays faster.
python3 $S/boss_death.py $P/work/skins.glb $P/export/kr_koi.glb --node Spine2 --degrees -28 --rear 0.55 \
    --shudder 5 --roll 30 --seconds 1.4 --lift Spine1
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_koi.glb
python3 $S/copy_binding.py --project $P --world mm7 --source "Sea Monster A" --model kr_koi.glb \
    --factor 1.0 --line "C-09, the Koi Serpent and the Thawed" "KR Koi Serpent A=kr_koi_a" \
    "KR Koi Serpent B=kr_koi_b" "KR Koi Serpent C=kr_koi_c" "KR The Thawed=kr_the_thawed" \
    "KR Koi Serpent II A=kr_koi_b" "KR Koi Serpent II B=kr_koi_c" "KR Koi Serpent II C=kr_koi_c" \
    --boss-death "KR The Thawed"
python3 $X/preview_tiers.py $P/export/kr_koi.glb $P/work/skins.png kr_koi_a kr_koi_b kr_koi_c kr_the_thawed
