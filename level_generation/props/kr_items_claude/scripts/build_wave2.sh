#!/usr/bin/env bash
# One Blender heavy slot for wave 2's geometry (work/WAVE2_STATE.md): the staff (arms hybrid), the two reliefs, then
# clay renders of the staff and of the downloaded Meshy models, textured renders of the reliefs, and the GI route's
# prep + repack (guides) of the three painted designs (run_route.py skips a prep whose guides are current). Run through lane
# P's gate from this folder:
#   ../kr_structures_claude/tools/p_heavy.sh 16 scripts/build_wave2.sh
set -uo pipefail
cd "$(dirname "$0")/.."
B="/snap/bin/blender --background --factory-startup"
$B --python scripts/build_kr_arms.py -- kr_relic_heartwood_staff 2>&1 | grep -E "^BUILT|Error|Traceback|line [0-9]+"
$B --python scripts/relief_kr.py -- kr_herb_dewbell kr_graft_pollinators_eye 2>&1 \
    | grep -E "^RELIEF|WINDING|Error|Traceback|line [0-9]+"
meshy=()
for d in kr_relic_rimefin kr_relic_jelly_crown; do
    [[ -f meshy/meshy/${d}_st_v1/model_urls_glb.glb ]] && meshy+=(meshy/meshy/${d}_st_v1/model_urls_glb.glb)
done
$B --python scripts/batch_render.py -- plain review/plain work/procedural/kr_relic_heartwood_staff.glb "${meshy[@]}" \
    > /dev/null 2>&1
$B --python scripts/batch_render.py -- textured review/relief work/relief/kr_herb_dewbell_export.glb \
    work/relief/kr_graft_pollinators_eye_export.glb > /dev/null 2>&1
$B --python scripts/stage_batch.py -- prep kr_relic_heartwood_staff kr_relic_rimefin kr_relic_jelly_crown 2>&1 \
    | grep -E "^STAGE|^REPACK|^REST|Error|Traceback"
echo BUILD_WAVE2_DONE
