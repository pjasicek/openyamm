#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
w="$p/work/s4"
o="$p/review/s4"
dest="$p/export/mm6_mep.glb"
root="$(realpath "$p/../../..")"
far="$p/../lod_repair_claude"
shared="$p/../claude_shared"
mkdir -p "$w" "$o" "$p/export"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 TMPDIR="$w"
h="$root/tools/heavy.sh"
py() { bash "$s/rebuild.sh" py "$@"; }
blender() { worker="$1" bash "$s/rebuild.sh" blender "${@:2}"; }
lod() { PYTHONPATH="$far/scripts" "$h" 4 "$far/venv/bin/python" -B "$@"; }
poses=(a_pose_Standing_0_0 b_pose_Attack_63_33 c_pose_Walk2_14_-51 a_pose_Cast_60_140)
close=(a_face_0 a_face_-36 a_grip c_hand a_feet c_heel a_trim a_nape a_armed)
if [[ $# == 0 ]]; then
    set -- paint build near contacts look trials master
    for series in light standard plus final; do
        set -- "$@" "$series" "balance-$series" "bake-$series" "render-$series"
    done
    set -- "$@" publish validate turns sheets viewer browser
fi
for step in "$@"; do
    case "$step" in
        paint)
            py touchup
            blender materials finish
            blender lit finish a_grip c_hand a_feet c_heel a_armed pman pmn2 {a,b,c}_{game_0,face_0,front} ;;
        build)
            py export4
            "$h" 4 g++ -std=c++20 -O3 -Wall "$p/../mm6_pmn2_astra/scripts/collapse7.cpp" -o "$w/collapse" ;;
        standard|light|plus|final)
            dir="$w/$step"
            lod "$s/reduce4.py" "$step" 10300
            lod "$far/scripts/unwrap_lods.py" "$dir/lods.glb" Mep "$dir/bake" 2:512,3:256
            lod "$s/guard4.py" "$step"
            lod "$far/scripts/transfer_textures.py" "$dir/lods.glb" Mep "$dir/guarded" | tee "$dir/guarded.txt" ;;
        near)
            for n in 10750 10300 9750; do lod "$s/reduce4.py" "$n"; done ;;
        contacts) blender contact4 10750 10300 9750 ;;
        look) blender contact4 look 10300 ;;
        trials)
            py unpack4 full 10750 10300 9750
            "$h" 4 "$shared/sparrow_venv/py/bin/python" -B "$s/uv4.py" full 10750 10300 9750
            for n in full 10750 10300 9750; do
                blender lit finish mesh "$n" 0 "${close[@]}" "${poses[@]}" > "$w/$n/lit.log" 2>&1 || { tail -25 "$w/$n/lit.log"; exit 1; }
            done ;;
        balance-*) lod "$s/balance4.py" "${step#balance-}" ;;
        bake-*)
            name="${step#bake-}"
            dir="$w/$name"
            lod "$far/scripts/apply_bake.py" "$dir/lods.glb" Mep "$dir/balanced" "$dir/final.glb" 2,3
            lod "$far/scripts/verify_far_only.py" "$dir/lods.glb" "$dir/final.glb"
            py unpack4 "$name"
            "$h" 4 "$shared/sparrow_venv/py/bin/python" -B "$s/uv4.py" "$name" ;;
        render-*)
            name="${step#render-}"
            front=()
            if [[ "$name" == final ]]; then front=({b,c}_pose_Standing_0_0); fi
            for level in 1 2 3; do
                extra=()
                if [[ $level == 1 ]]; then extra=(a_feet a_grip a_armed); fi
                blender lit finish mesh "$name" "$level" "${poses[@]}" "${front[@]}" {a,b,c}_tiny_0 "${extra[@]}" > "$w/$name/lit$level.log" 2>&1 || { tail -15 "$w/$name/lit$level.log"; exit 1; }
            done ;;
        master)
            blender lit finish mesh 10300 0 save {b,c}_pose_Standing_0_0 {a,b,c}_{tiny_0,game_0,face_0,front} a_look_40_16 c_look_-40_-16 > "$w/master.log" 2>&1 || { tail -15 "$w/master.log"; exit 1; } ;;
        publish) py gate4 ;;
        validate)
            blender reimport4
            bash "$s/gates.sh" export
            "$h" 4 "$shared/gltf_venv/bin/python" -B -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$dest" | tee "$o/winding.txt"
            py shadows4 ;;
        viewer) py viewer4 ;;
        browser) py check_viewer4 ;;
        sheets)
            py compare4
            py compare4 far
            py sheets4 ;;
        turns)
            sed 's/scene.render.threads = 6/scene.render.threads = 4/' "$shared/look_check.py" > "$w/look_check.py"
            blender ../work/s4/look_check "$dest" "$o/12_look.png" --size 348 --cols 3 \
                --turns '0,0;-40,0;40,0;0,-16;-40,-16;40,-16;0,16;-40,16;40,16' ;;
        *) exit 1 ;;
    esac
done
