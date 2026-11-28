#!/usr/bin/env bash
# Review images of a candidate into output/hesper_hive/MR/review/tyrant/: textured before/after strips of every part
# at LOD0-3 (views.py, source on top), textured close-ups of the spots the playbooks name (closeup.py, source left) and
# flat previews of the whole Tyrant in two poses (preview.py, source top). Blender runs through heavy.sh 16.
# Usage: scripts/review.sh <cand>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cand=$1
out="$repo/output/hesper_hive/MR/review/tyrant"
mkdir -p "$out"
cd "$here"
blender() { "$repo/tools/heavy.sh" 16 /snap/bin/blender -b --factory-startup --python "$@" > /dev/null 2>&1; }
strips() {
    for part in "$@"; do
        for level in 0 1 2 3; do
            LEVEL=$level scripts/compare.sh "$cand" "$part" > /dev/null
            cp "work/views/${part}_${cand}_l$level.png" "$out/${part}_lod$level.png"
        done
    done
}
strips ty_helm ty_ribcage ty_pauldron &
strips ty_bracer ty_greave ty_scythe &
wait
spot() {  # name part centre radius az el
    blender scripts/closeup.py -- "$out/close_$1.png" 520 "$3" "$4" "$5" "$6" "work/before/$2.glb" "work/cand/$cand/$2.glb"
}
(spot helm_fangs ty_helm 0,0.2,0.4 0.28 0 0; spot helm_horn ty_helm 0.33,0.55,0.05 0.3 60 10
 spot ribcage_front ty_ribcage 0.1,0.35,0.2 0.22 15 5; spot ribcage_side ty_ribcage 0.3,0.35,0 0.25 90 5
 spot pauldron_spikes ty_pauldron 0,0.55,0.1 0.25 20 10) &
(spot bracer_ridge ty_bracer 0.15,0.45,0 0.3 90 5; spot greave_knee ty_greave 0,0.85,0.08 0.2 0 15
 spot scythe_grip_right ty_scythe 0.21,0.6,0 0.45 0 0; spot scythe_grip_left ty_scythe 0.21,2.0,0 0.6 0 0
 spot scythe_blade ty_scythe 0,4.1,0 0.75 0 5) &
wait
body="$repo/assets_source/worlds/hesper/models/hh_pitlord.glb"
atts() {
    local dir=$1
    for p in helm:B_Head ribcage:B_Spine2 pauldron_l:B_L_Pauldron pauldron_r:B_R_Pauldron bracer_l:B_L_Forearm \
             bracer_r:B_R_Forearm greave_l:B_L_Calf greave_r:B_R_Calf scythe:Socket_Scythe; do
        echo "--att $dir/hh_tyrant_${p%%:*}.glb:${p##*:}"
    done
}
for pose in "PL_Standing 1.0" "PL_Strike 0.8"; do
    set -- $pose
    python3 scripts/preview.py "$body" "work/views/pose_before_$1.png" --clip "$1" --time "$2" $(atts work/before) > /dev/null
    python3 scripts/preview.py "$body" "work/views/pose_${cand}_$1.png" --clip "$1" --time "$2" $(atts "work/cand/$cand/fit") > /dev/null
    python3 scripts/stack.py "$out/pose_$1.png" "work/views/pose_before_$1.png" "source fit, $1 t=$2" \
        "work/views/pose_${cand}_$1.png" "reduced fit, $1 t=$2"
done
ls "$out"
