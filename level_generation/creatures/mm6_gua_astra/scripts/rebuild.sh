#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$s/../work" "$s/../review"
run_blender() {
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$1.py" -- "${@:2}"
}
p="$(dirname "$s")"
shared="$(dirname "$p")/claude_shared"
if [[ $# == 0 ]]; then
    python3 "$s/inputs.py"
    run_blender stage1 save
    for group in "00 01 02" "03 04 collar" "06 07" "08 09 10" open grip stand; do
        run_blender review full $group
    done
    python3 "$s/gate.py"
    bash "$s/rebuild.sh" stage2
    bash "$s/rebuild.sh" prepaint
    bash "$s/rebuild.sh" stage3
    bash "$s/rebuild.sh" stage4
elif [[ $1 == stage2 ]]; then
    run_blender stage1 tailor
    python3 "$s/anatomy.py"
    python3 "$s/fingers.py"
    python3 "$s/motion.py"
    bash "$s/rebuild.sh" bake
    bash "$s/rebuild.sh" gates
    bash "$s/rebuild.sh" pictures
elif [[ $1 == bake ]]; then
    run_blender rig
    python3 "$s/candidate.py"
    python3 "$s/look.py"
elif [[ $1 == gates ]]; then
    bash "$s/rebuild.sh" contacts
    bash "$s/rebuild.sh" hands
    bash "$s/rebuild.sh" gait
elif [[ $1 == contacts ]]; then
    run_blender contact actual full
    python3 "$s/audit.py" actual
elif [[ $1 == hands ]]; then
    w="$s/../work"
    r="$s/../review/s2"
    g="$s/../../mm6_gua_rebuild_claude/scripts"
    export PYTHONPATH="$s/../../claude_shared/floor"
    for fixture in weapon shaft; do
        python3 "$g/grip_gate.py" "$w/$fixture.glb" "$r/grip_$fixture.txt"
    done
    python3 "$s/../../rise_of_baa/scripts/grip_audit_gate.py" "$w/candidate.glb" \
        --prop "$w/mm6_gua_halberd.glb" --node Xbase --fps 60 --json "$r/cover.json"
    python3 "$g/arm_hand_gate.py" "$w/candidate.glb" "$r/arm.json" --side 'L= L ' --side 'R= R ' --exact --fps 60
elif [[ $1 == gait ]]; then
    python3 "$s/../../claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_gua.glb \
        --candidate "$s/../work/candidate.glb" | tee "$s/../review/s2/gait.txt"
elif [[ $1 == pictures ]]; then
    g++ -O3 -shared -fPIC "$s/clay.cpp" -o "$s/../work/clay.so"
    python3 "$s/strips.py"
elif [[ $1 == prepaint ]]; then
    run_blender refine
    python3 "$s/poses.py"
    run_blender contact paint full
    run_blender prepaint full 06 07 08 10 hands
    python3 "$s/gate.py" prepaint
elif [[ $1 == stage3 ]]; then
    # The static uploads and saved UV coordinates are immutable. Reuse both Meshy receipts offline.
    python3 "$s/uv_check.py" before
    run_blender hem
    python3 "$s/poses.py" hem
    run_blender contact paint hem full
    python3 "$s/hem_check.py"
    python3 "$s/hem_check.py" fall
    bash "$s/rebuild.sh" ao
    bash "$s/rebuild.sh" paint
    bash "$s/rebuild.sh" lit
elif [[ $1 == ao ]]; then
    run_blender freeze
    for part in head body; do
        size=1024
        if [[ $part == body ]]; then size=2048; fi
        "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup "$p/work/bake.blend" \
            --threads 4 --python-exit-code 1 --python "$shared/bake_creature_ao.py" -- \
            "$part" "$p/work/${part}_ao.png" 0.035 "$size"
    done
elif [[ $1 == paint ]]; then
    "$root/tools/heavy.sh" 16 python3 "$s/paint.py" "${@:2}"
    "$root/tools/heavy.sh" 16 bash "$s/finish.sh" "${@:2}"
    bash "$s/rebuild.sh" pack
elif [[ $1 == pack ]]; then
    run_blender materials
    run_blender static paint
    python3 "$s/uv_check.py" after
    "$root/tools/heavy.sh" 16 python3 "$s/maps_check.py"
elif [[ $1 == lit ]]; then
    python3 "$s/compare_source.py"
    run_blender lit a{front,turn,back} b{front,turn,back} c{front,turn,back}
    run_blender lit aface aprofile aseam anape agrip ahand ahem ashoes
    run_blender lit i3 a3 i6 a6 i12 a12
    run_blender lit before a3 b3 c3
    run_blender lit after a3 b3 c3
    python3 "$s/mail_gate.py"
    python3 "$s/compare.py"
elif [[ $1 == stage4 ]]; then
    bash "$s/build_runtime.sh"
    bash "$s/rebuild.sh" validate
    bash "$s/rebuild.sh" viewer
elif [[ $1 == validate ]]; then
    python3 "$s/gate4.py"
    python3 "$s/audit.py" actual export
    run_blender reimport
    PYTHONPATH="$shared/floor" python3 "$s/../../rise_of_baa/scripts/grip_audit_gate.py" \
        "$p/export/mm6_gua_astra.glb" --prop "$p/work/mm6_gua_halberd.glb" --node Xbase --fps 60 \
        --json "$p/review/s4/grip.json"
    python3 "$shared/postprocess/gait_gate.py" --world mm6 --model mm6_gua.glb \
        --candidate "$p/export/mm6_gua_astra.glb" | tee "$p/review/gait_gate.txt"
elif [[ $1 == viewer ]]; then
    "$root/tools/heavy.sh" 16 python3 "$s/viewer.py"
    "$root/tools/heavy.sh" 16 python3 "$s/check_review.py"
    python3 "$s/switches.py"
elif [[ $1 == full ]]; then
    run_blender review "$@"
else
    run_blender stage1 "$@"
fi
