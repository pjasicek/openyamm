#!/usr/bin/env bash
# C-04 Frost Weaver: copy MM7's spider as Kore's own file and give it the palette's frost skins (no credits).
# Re-runnable: level_generation/creatures/kr_weaver_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_weaver_claude
S=level_generation/creatures/kr_shared
python3 $S/copy_body.py --project $P --world mm7 --glb mm7_m402.glb --expect-clips Standing,Walk2,Run2,Attack,Hit,Death,Dead
# The source mask covers only the abdomen: channel 1 = the red leg fur, so the frost skins recolour the legs too.
python3 level_generation/creatures/xeen_tiers_claude/add_region.py $P/source/mm7_m402.glb $P/work/with_legs.glb \
    $P/scripts/legs_region.json --mask-preview $P/work/legs_mask
python3 $S/reskin.py $P/work/with_legs.glb $P/export/kr_weaver.glb --family weavers --from m402_a \
    --map carapace=0,legs=1 --drop-source
# At 1.5x the source's idle dips a leg 3.2 units under the floor (2.1 at MM7's 1.0, inside its tolerance): ground the
# idle loop (claude_shared/floor/README.md), animation samplers only.
mkdir -p $P/work/floor_fix_base
cp $P/export/kr_weaver.glb $P/work/floor_fix_base/kr_weaver.glb
python3 level_generation/creatures/claude_shared/floor/floor_fix.py $P/work/floor_fix_base/kr_weaver.glb \
    $P/work/floor_fixed.glb --ground-loop Standing
# MM7's detached parts (fangs swung off the head by far pivots, palps on the fang joints, a floating claw, a carapace
# plate on a leg joint): scripts/fix_parts.py, then the audit at 0.
python3 $P/scripts/fix_parts.py $P/work/floor_fixed.glb $P/export/kr_weaver.glb
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_weaver.glb
python3 $S/copy_binding.py --project $P --world mm7 --source "Spider A" --model kr_weaver.glb --factor 1.5 \
    --line "C-04, the Frost Weaver" "KR Frost Weaver A=kr_weaver_a" "KR Frost Weaver B=kr_weaver_b" \
    "KR Frost Weaver C=kr_weaver_c"
python3 level_generation/creatures/xeen_tiers_claude/preview_tiers.py $P/export/kr_weaver.glb $P/work/skins.png \
    kr_weaver_a kr_weaver_b kr_weaver_c
