#!/usr/bin/env bash
# Texture-preserving LOD0 reduction from the immutable Stage 5 backup.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
shared="$c/claude_shared"
w="$p/work/s6"
r="$p/review/s6"
src="$p/work/before_s6/mm7_m362.glb"
glb="$p/export/mm7_m362_s6.glb"
mkdir -p "$w" "$r" "$(dirname "$src")"
if [[ ! -e "$src" ]]; then
    cmp "$p/export/mm7_m362_s5.glb" "$root/assets_source/worlds/mm7/models/mm7_m362.glb"
    cp "$root/assets_source/worlds/mm7/models/mm7_m362.glb" "$src"
fi
cmp "$p/export/mm7_m362_s5.glb" "$src"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$w"
export PYTHONPATH="$shared:$shared/floor"
py() {
    "$root/tools/heavy.sh" 8 python3 -B "$@"
}
blender() {
    "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender --background --factory-startup --threads 4 \
        --python-exit-code 1 --python "$1" -- "${@:2}"
}
if (( $# == 0 )); then
    set -- reduce pack uv closeups winding reimport contact arm motion gait look compare viewer browser game sheets
fi
for step in "$@"; do
    case "$step" in
        reduce) py "$s/reduce6.py" ;;
        pack) py "$s/pack6.py" ;;
        uv) py "$shared/reduction_uv_audit.py" "$glb" "$src" --json "$r/uv_audit.json" ;;
        closeups) py "$shared/reduction_uv_closeups.py" "$r/uv_audit.json" "$r/uv"
            py "$s/close6.py" plan
            blender "$shared/reduction_uv_closeups.py" "$w/closeups.json"
            py "$s/close6.py" sheet ;;
        winding) "$root/tools/heavy.sh" 6 "$shared/gltf_venv/bin/python" -W ignore \
            "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$glb" | tee "$r/winding.txt" ;;
        reimport) blender "$s/reimport6.py" ;;
        contact) blender "$s/contact6.py" | tee "$r/contact.txt" ;;
        arm) py "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$glb" "$r/arm.json" \
                --side 'L= L ' --side 'R= R ' --forearm Twist --exact --fps 60 \
                --arm-names 'Clavicle,UpperArm,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist,Puff' ;;
        motion) py "$s/motion6.py" | tee "$r/motion.txt" ;;
        gait) py "$shared/postprocess/gait_gate.py" --world mm7 --model mm7_m362.glb --candidate "$glb" \
                --set stride_length=1.33 --set run_stride_length=1.9433333 | tee "$r/gait.txt" ;;
        look) blender "$shared/look_check.py" "$glb" "$r/look.png" --neck 'Bip01 Neck' --head 'Bip01 Head' \
              --turns '0,0;60,0;-60,0;60,-35;-60,-35;60,35;-60,35;0,35;0,-35;30,-20;-30,20;15,-10' --size 384 ;;
        compare) "$root/tools/heavy.sh" 10 "$c/lod_repair_claude/venv/bin/python" -B "$s/compare6.py" ;;
        viewer) py "$s/viewer5.py" --s6 ;;
        browser) py "$s/check_viewer5.py" --s6 ;;
        game) bash "$s/game5.sh" lean "$glb" s6 ;;
        sheets) py "$s/shots6.py" ;;
        *) echo "Unknown reduction stage $step" >&2; exit 1 ;;
    esac
done
