#!/usr/bin/env bash
# rob_dragon T2R (lane B3): candidate from tier A's three composed sets (compose_all.sh):
#   regions and six skins' ramps per set (rise_of_baa/scripts/b3_regions.py, scripts/b3_regions_{body,wings,head}.json)
#   -> final maps per set (dragon_finalize.py) -> apply.py per set (TEXPASS = the set's config) on the staged base
#   -> dragon_tiers.py (six skins) -> export/rob_dragon.glb. Far LODs afterwards (rise_of_baa/scripts/l6_lod.sh).
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dragon_claude
S=$P/../rise_of_baa/scripts
for s in body wings head; do
    python3 "$S/b3_regions.py" dragon "scripts/b3_regions_$s.json" | tail -1 | cut -c1-160
    python3 "$P/scripts/dragon_finalize.py" "$s"
done
cd "$P/scripts"
TEXPASS=texpass.json python3 apply.py ../work/before_texpass/mm7_m182.glb ../textures/rob_body_a_final ../work/applied_b.glb | tail -3
TEXPASS=texpass_wings.json python3 apply.py ../work/applied_b.glb ../textures/rob_wings_a_final ../work/applied_bw.glb | tail -3
TEXPASS=texpass_head.json python3 apply.py ../work/applied_bw.glb ../textures/rob_head_a_final ../work/applied.glb | tail -3
python3 dragon_tiers.py ../work/applied.glb ../work/tiers.glb
cp ../work/tiers.glb ../export/rob_dragon.glb.tmp
mv ../export/rob_dragon.glb.tmp ../export/rob_dragon.glb
sha256sum ../export/rob_dragon.glb
