#!/usr/bin/env bash
# C-11 Pheasant Griffin and the First Griffin: copy MM7's griffin as Kore's own file and give it the palette's
# pheasant skins (no credits for this stage). add_region.py splits the head out of channel 0 by place (channel 3,
# scripts/head_region.json); reskin.py maps plumage = 1+2 (flight feathers, lion body), breast = 0, head = 3. The First
# Griffin dies by its own Death_Boss (boss_death.py: it rears its neck and rolls, then the family's fall).
# The rigid tail plume and crest (stage 2, scripts/parts.py) are attachments on Tail5 and Head once exported; they
# carry the body's skin names, so each tier's parts follow its body.
# Re-runnable: level_generation/creatures/kr_griffin_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_griffin_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm7 --glb mm7_m258.glb \
    --expect-clips Fly,Attack,Hit,Death,Dead --expect-nodes Head,Neck1,Spine1,Tail5
python3 $X/add_region.py $P/source/mm7_m258.glb $P/work/head.glb $P/scripts/head_region.json
python3 $S/reskin.py $P/work/head.glb $P/work/skins.glb --family griffins --from m258_a \
    --map plumage=1+2,breast=0,head=3 --drop-source
python3 $S/boss_death.py $P/work/skins.glb $P/export/kr_griffin.glb --node Neck1 --degrees -30 --rear 0.5 \
    --shudder 6 --roll 22 --seconds 1.4 --lift Spine1
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_griffin.glb
ATTACH=()
if [[ -f $P/export/kr_griffin_tail.glb && -f $P/export/kr_griffin_crest.glb ]]; then
    ATTACH=(--set "attachments=[{model: worlds/kore/models/kr_griffin_tail.glb, node: Tail5},
        {model: worlds/kore/models/kr_griffin_crest.glb, node: Head}]")
fi
python3 $S/copy_binding.py --project $P --world mm7 --source "Griffin A" --model kr_griffin.glb "${ATTACH[@]}" \
    --factor 1.6 --line "C-11, the Pheasant Griffin and the First Griffin" "KR Griffin A=kr_griffin_a" \
    "KR Griffin B=kr_griffin_b" "KR Griffin C=kr_griffin_c" "KR First Griffin=kr_first_griffin" \
    --boss-death "KR First Griffin"
python3 $X/preview_tiers.py $P/export/kr_griffin.glb $P/work/skins.png kr_griffin_a kr_griffin_b kr_griffin_c kr_first_griffin
