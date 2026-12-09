#!/usr/bin/env bash
# C-22 the Comb Queen (D05's boss): MM8's Wasp Warrior (mm8_m556.glb, "Wasp Warrior C", x 2.4) copied as Kore's own
# file with her own skin (palette `comb_queen`; the bands and dark regions are the Pollinator's, same source), her own
# death (Death_Boss: she rears on the thorax and shudders, then the family's fall), a rigid royal abdomen on Abdomen1
# and a crown on Head (scripts/parts.py, painted once each), and the `honey` socket at the royal sting's tip for
# KRHoney. The source's MM8 sword and shield are left off (a queen with no weapon; no other world's model).
# Re-runnable: level_generation/creatures/kr_comb_queen_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_comb_queen_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m556.glb \
    --expect-clips Fly,FlyFast,Attack,Fidget,Hit,Death,Dead --expect-nodes Head,Thorax,Abdomen1,Abdomen4,Root
python3 $X/add_region.py $P/source/mm8_m556.glb $P/work/region_1.glb $P/scripts/bands_region.json
python3 $X/add_region.py $P/work/region_1.glb $P/work/region_2.glb $P/scripts/dark_region.json
python3 $S/reskin.py $P/work/region_2.glb $P/work/skins.glb --family comb_queen --from wasp_a \
    --map bands=1,dark=2,wings=0 --drop-source
python3 $S/boss_death.py $P/work/skins.glb $P/export/kr_comb_queen.glb --node Thorax --degrees -30 --rear 0.5 \
    --shudder 7 --roll 18 --seconds 1.4 --lift Root
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_comb_queen.glb
ATTACH="[]"
if [[ -f $P/export/kr_comb_queen_abdomen.glb && -f $P/export/kr_comb_queen_crown.glb ]]; then
    ATTACH="[{model: worlds/kore/models/kr_comb_queen_abdomen.glb, node: Abdomen1},
        {model: worlds/kore/models/kr_comb_queen_crown.glb, node: Head}]"
fi
HONEY=$(python3 $P/scripts/parts.py socket)
python3 $S/copy_binding.py --project $P --world mm8 --source "Wasp Warrior C" --model kr_comb_queen.glb \
    --set "attachments=$ATTACH" --set "animation.sockets={honey: {node: Abdomen1, offset: $HONEY}}" \
    --set "animation.events.attack_ranged={impact: 0.875, release: honey}" \
    --factor 2.4 --line "C-22, the Comb Queen" "KR Comb Queen=kr_comb_queen" --boss-death "KR Comb Queen"
python3 $X/preview_tiers.py $P/export/kr_comb_queen.glb $P/work/skins.png kr_comb_queen
echo COMB_QUEEN_BUILD_DONE
