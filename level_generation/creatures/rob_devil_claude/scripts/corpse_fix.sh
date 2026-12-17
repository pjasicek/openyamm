#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the devil (audit row 3): the corpse stayed up on one knee, the torso
# level 39 cm above the floor, a push-up frozen (the MM9 STAGE1DEMON death on the upright posture layer). Dead: the
# left thigh swung back, the body lowered onto its chest (ground), the legs lifted out of the floor and the knees
# straightened onto it (lift_chain / lower_chain), lowered once more so the chest rests on the floor (torso 1.5 cm,
# pelvis 3 cm), head and arms kept out of the floor; Death eases every body joint into it from 1.6 to 2.5 s (match_dead,
# roots about Bip01 Spine1), Death kept above the floor (death_lift). Then the half-joint helpers are keyed again for
# Death and Dead (half_keys.py, HALF_CLIPS) and the whip lash simulated again for Death, Dead holding its last frame
# (whip_keys.py, WHIP_CLIPS). Keys: scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb>
# scripts/corpse_fix_spec.json scripts/corpse_fix_keys.json). A glb that already carries the body keys is copied
# unchanged. build_runtime_dv.sh runs it on the export. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
G="$here/../../claude_shared/gltf_venv/bin/python"   # not resolved: the venv link must stay
t1=$(mktemp --suffix=.glb)
t2=$(mktemp --suffix=.glb)
trap 'rm -f "$t1" "$t2"' EXIT
log=$(python3 "$S/corpse_fix.py" apply "$1" "$t1" "$here/corpse_fix_keys.json")
echo "$log"
if [[ "$log" == *"already carries the keys"* ]]; then
    cp "$1" "$2"
    exit 0
fi
HALF_CLIPS=Death,Dead "$G" "$here/half_keys.py" "$t1" "$t2" 2>&1 | grep -v "Unexpected value" | tail -1
WHIP_CLIPS=Death "$G" "$here/whip_keys.py" "$t2" "$2" "$here/whip_cfg.json" "$here/../work/whip_keys_corpse.json" 2>&1 \
    | grep -v "Unexpected value" | tail -1
