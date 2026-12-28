#!/usr/bin/env bash
# Run through leadf_heavy.sh mm7_m470 6
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
C=$(dirname "$P")
export TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
D="$P/review/stopB3"
mkdir -p "$D"
G="$P/export/mm7_m470.glb"
blender_step() {
    /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$@"
}
cp -u "$C/mm7_m422_opus/scripts/fast.py" "$C/mm7_m422_opus/scripts/fast.c" "$P/work/"
for job in "$@"; do
    case "$job" in
        base) export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
            blender_step "$S/dump_body.py" > "$P/work/mpfb.log" ;;
        sculpt) blender_step "$S/sculpt.py" ;;
        shape) python3 "$S/fit.py"
            blender_step "$S/sculpt.py"
            python3 "$S/shape.py"
            blender_step "$S/build.py" ;;
        trim) python3 "$S/shape.py"
            blender_step "$S/build.py" ;;
        clips) python3 "$S/motion.py"
            python3 "$S/export.py"
            python3 "$C/opus_wave/check_glb.py" "$G" | tee "$D/check.txt" ;;
        uv) for section in Head Body; do
                blender_step "$S/uv.py" -- "$section" >"$D/uv_$section.txt"
                tail -6 "$D/uv_$section.txt"
            done ;;
        check) python3 "$S/check.py" | tee "$D/mesh.txt" ;;
        gait) python3 "$C/claude_shared/gait_gate.py" "$G" | tee "$D/sway.txt"
            python3 "$C/claude_shared/postprocess/gait_gate.py" --candidate "$G" --world mm7 --model mm7_m470.glb \
                --set stride_length=1.55 --set run_stride_length=2.21 --set sprint_stride_length=3.919 | tee "$D/gait.txt" ;;
        scan) python3 "$C/opus_wave/motion_trace/scan.py" "$G" | tee "$D/scan.txt" ;;
        holes) blender_step "$C/opus_wave/see_through.py" -- "$G" | tee "$D/holes.txt" ;;
        look) sed '/^# Keep the sampled pose/i bpy.context.preferences.filepaths.save_version = 0\nbpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(args.model), "../work/rig.blend"), compress=True)' \
                "$C/claude_shared/look_check.py" >"$P/work/look_check.py"
            blender_step "$P/work/look_check.py" -- "$G" "$D/look.png" --size 400 \
                --turns '0,0;-35,0;35,0;0,15;-35,-15;35,-15;-35,15;35,15' >"$D/look.txt" ;;
        *) python3 "$S/$job.py" ;;
    esac
done
