#!/usr/bin/env bash
# C-27 the Islandback (the Lilymere's boss): MM8's Dragon Turtle (mm8_m580.glb, "Dragon Turtle C") copied as Kore's
# own file with its own skin (palette `islandback`: stone-brown shell plates, grey-green skin; channel 0 is the source's
# green shell patches, add_region.py makes 1 the rest of the shell and 2 the skin), its own death (Death_Boss: the neck
# rears and it rolls), and the rigid meadow and canister on Shell (scripts/parts.py, painted once each). The source
# skin turtle_a has no region mask, so the skin is made from turtle_b's materials. The source
# binding is sized by its sprite: the scale is by hand, 1363.6445 for the row's 700 (the shell's top; the meadow and
# the oak stand over it to about 1,300).
# Re-runnable: level_generation/creatures/kr_islandback_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_islandback_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m580.glb \
    --expect-clips SwimIdle,Swim,Bite,Fidget,Hit,Death,Dead --expect-nodes Shell,Neck1,Head,Root
python3 $X/add_region.py $P/source/mm8_m580.glb $P/work/region_1.glb $P/scripts/shell_region.json --mask-preview $P/work/mask_1
python3 $X/add_region.py $P/work/region_1.glb $P/work/region_2.glb $P/scripts/skin_region.json --mask-preview $P/work/mask_2
python3 $S/reskin.py $P/work/region_2.glb $P/work/skins.glb --family islandback --from turtle_b \
    --map shell=0+1,skin=2 --drop-source
python3 $S/boss_death.py $P/work/skins.glb $P/work/boss.glb --node Neck1 --degrees -28 --rear 0.5 \
    --shudder 5 --roll 14 --seconds 1.4 --lift Root
# The row is a ground row (fly N): the Islandback wades in the Lilymere's shallows, its flippers on the bed and its shell
# and meadow out of the water (the concept, first_v9). The source's swim clips hang the body 258 units over its origin
# (a swimmer's centre), so every living clip is put on the floor key by key.
python3 level_generation/creatures/claude_shared/floor/floor_fix.py $P/work/boss.glb $P/export/kr_islandback.glb \
    --ground-loop SwimIdle --ground-loop Swim --ground-loop Fidget --ground-loop Bite --ground-loop Hit
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_islandback.glb
ATTACH="[]"
if [[ -f $P/export/kr_islandback_meadow.glb && -f $P/export/kr_islandback_canister.glb ]]; then
    ATTACH="[{model: worlds/kore/models/kr_islandback_meadow.glb, node: Shell},
        {model: worlds/kore/models/kr_islandback_canister.glb, node: Shell}]"
fi
python3 $S/copy_binding.py --project $P --world mm8 --source "Dragon Turtle C" --model kr_islandback.glb \
    --scale 1363.6445 --set "attachments=$ATTACH" \
    --line "C-27, the Islandback" "KR Islandback Boss=kr_islandback" --boss-death "KR Islandback Boss"
python3 $X/preview_tiers.py $P/export/kr_islandback.glb $P/work/skins.png kr_islandback
echo ISLANDBACK_BUILD_DONE
