#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$s/../work"
work="$s/../work"
out="$s/../review/s2"
mkdir -p "$work/revised" "$out"
run_blender() {
    local script="$1"
    shift
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$script.py" -- "$@"
}
run_rig() {
    run_blender rig
    run_blender contacts
}
run_gait() {
    python3 "$s/candidate.py"
    python3 "$s/../../claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_figc.glb \
        --candidate "$work/candidate.glb" | tee "$out/gait.txt"
}
case "${1:-}" in
    "")
        bash "$s/rebuild.sh" shirt
        bash "$s/rebuild.sh" stage4
        bash "$s/rebuild.sh" inspect
        exit ;;
    shirt)
        mkdir -p "$work/s8" "$s/../review/s8"
        g++ -std=c++20 -O3 -fPIC -shared "$s/clearance.cpp" -o "$work/s8/clearance.so"
        "$root/tools/heavy.sh" 16 python3 "$s/fit_chop.py"
        "$root/tools/heavy.sh" 16 python3 "$s/capture.py"
        "$root/tools/heavy.sh" 16 python3 "$s/drape.py"
        "$root/tools/heavy.sh" 16 python3 "$s/steel.py"
        "$root/tools/heavy.sh" 16 python3 "$s/fit_check.py"
        "$root/tools/heavy.sh" 16 python3 "$s/bearing.py"
        python3 "$s/action_check.py"
        python3 "$s/lining.py"
        bash "$s/rebuild.sh" master
        exit ;;
    inspect)
        "$root/tools/heavy.sh" 16 python3 "$s/silhouettes.py"
        bash "$s/rebuild.sh" measure
        "$root/tools/heavy.sh" 16 python3 "$s/strips8.py"
        python3 "$s/swing_plot.py"
        bash "$s/rebuild.sh" photos
        exit ;;
    measure)
        proof="$s/../review/s8"
        candidate="$s/../export/mm6_figc_astra.glb"
        pushd "$root" >/dev/null
        python3 "$s/../review/motion_fault/mm9swing.py" "$work/s7/export/mm6_figc_astra.glb" \
            mm9_dwarf "$candidate" | tee "$proof/swing.txt"
        python3 "$s/../review/motion_fault/gait_cmp.py" | tee "$proof/gait.txt"
        popd >/dev/null
        pushd "$s/.." >/dev/null
        python3 "$s/../review/motion_fault/axe_path.py" | tee "$proof/path.txt"
        python3 "$s/../review/motion_fault/axe_edge.py" | tee "$proof/edge.txt"
        python3 "$s/chop_check.py"
        python3 "$s/lead_wrist_gate.py" "$candidate" | tee "$proof/wrist.txt"
        python3 "$s/../review/shoulder_fault/plate.py" | tee "$proof/plate.txt"
        python3 "$s/../review/shoulder_fault/plate_sync.py" | tee "$proof/sync.txt"
        popd >/dev/null
        exit ;;
    photos)
        run_blender lit --7 shoulders compare
        run_blender lit shoulders compare
        python3 "$s/camera8.py"
        exit ;;
    master)
        run_blender rig shirt
        run_blender contacts
        exit ;;
    stage4)
        bash "$s/build_motion.sh"
        bash "$s/rebuild.sh" validate
        bash "$s/rebuild.sh" viewer
        exit ;;
    validate)
        python3 "$s/gap.py"
        "$root/tools/heavy.sh" 16 python3 "$s/gate4.py"
        python3 "$s/footwork.py"
        run_blender reimport
        python3 "$s/../../claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_figc.glb \
            --candidate "$s/../export/mm6_figc_astra.glb" | tee "$s/../review/gait_gate.txt"
        exit ;;
    viewer)
        export TMPDIR="$work"
        "$root/tools/heavy.sh" 16 python3 "$s/viewer.py"
        "$root/tools/heavy.sh" 16 python3 "$s/check_review.py"
        python3 "$s/switches.py"
        exit ;;
    paint)
        bash "$s/rebuild.sh" colour body
        bash "$s/rebuild.sh" finalize
        exit ;;
    finalize)
        bash "$s/rebuild.sh" grade
        run_blender materials
        run_blender static paint
        python3 "$s/uv_check.py" after
        python3 "$s/maps_check.py"
        python3 "$s/far_mail.py"
        exit ;;
    stage3)
        for part in head body; do bash "$s/rebuild.sh" ao "$part"; done
        bash "$s/rebuild.sh" paint
        bash "$s/rebuild.sh" studio
        exit ;;
    studio)
        run_blender lit --4b agreave
        run_blender lit ashoulder aface agreave a3
        python3 "$s/predict.py"
        python3 "$s/compare.py"
        exit ;;
    colour) shift; "$root/tools/heavy.sh" 16 python3 "$s/paint.py" "$@"; exit ;;
    grade) shift; "$root/tools/heavy.sh" 16 bash "$s/finish.sh" "$@"; exit ;;
    ao) size=1024
        if [[ $2 == body ]]; then size=2048; fi
        "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup "$work/bake.blend" \
            --threads 4 --python-exit-code 1 --python "$s/../../claude_shared/bake_creature_ao.py" -- \
            "$2" "$work/${2}_ao.png" 0.035 "$size"
        exit ;;
    bound|atlas|freeze|static|materials|lit) task="$1"; shift; run_blender "$task" "$@"; exit ;;
    rig) run_rig; exit ;;
    gait) run_gait; exit ;;
    geometry) python3 "$s/inputs.py"
        run_blender stage1 save pose
        run_blender stage1 batch review revised figures 1 2 portraits 6 7
        run_blender stage1 batch review revised details grip
        python3 "$s/revisions.py" ;;
    motion) ;;
    *) run_blender stage1 "$@"; exit ;;
esac
for lib in pairs clay; do
    g++ -O3 -fPIC -shared "$s/$lib.cpp" -o "$work/$lib.so"
done
python3 "$s/source_motion.py"
python3 "$s/poses.py"
python3 "$s/motion.py"
run_rig
run_gait
python3 "$s/audit.py"
python3 "$s/acting.py"
python3 "$s/preview_gate.py"
python3 "$s/strips.py"
