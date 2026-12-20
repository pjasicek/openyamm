#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
work="$p/work/s6"
out="$p/review/s6"
src="$p/work/before_reduce/mm7_m342.glb"
glb="$p/export/mm7_m342.glb"
shared="$c/claude_shared"
far="$c/lod_repair_claude"
mkdir -p "$work" "$out"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 TMPDIR="$work"
py() {
    "$root/tools/heavy.sh" 4 python3 -B "$@"
}
if (( $# == 0 )); then
    set -- ladder deviations fit charts scores parity hair gates checks switches means viewer looks browser sheets game
fi
for step in "$@"; do
    case "$step" in
        ladder) py "$s/reduce6.py" ;;
        fit) py "$s/reduce6.py" fit
             bash "$s/rebuild.sh" deviation6 fit
             "$root/tools/heavy.sh" 4 "$shared/sparrow_venv/py/bin/python" -B "$s/contract6.py" fit ;;
        parity) bash "$s/rebuild.sh" reimport4 s6
                bash "$s/rebuild.sh" contact s6 reimport 1
                bash "$s/rebuild.sh" fitting s6
                py "$s/audit.py" s6 | tee "$out/audit.txt" ;;
        hair) py "$s/aim.py" s6
              bash "$s/rebuild.sh" contact s6 skin 1 Look
              py "$s/metrics2b.py" s6
              py "$s/backfaces.py" s6 ;;
        deviations) bash "$s/rebuild.sh" deviation6 light middle deep ;;
        charts)
            for tag in light middle deep; do
                py "$shared/reduction_uv_audit.py" "$work/$tag.glb" "$src" --json "$out/uv_$tag.json"
            done ;;
        gates)
            py "$shared/reduction_uv_audit.py" "$glb" "$src" --json "$out/uv_audit.json"
            "$root/tools/heavy.sh" 16 timeout 600 python3 -B "$shared/reduction_uv_closeups.py" "$out/uv_audit.json" "$out/charts"
            py "$s/closeups6.py" plan
            "$root/tools/heavy.sh" 16 timeout 600 /snap/bin/blender --background --factory-startup --threads 4 \
                --python-exit-code 1 --python "$shared/reduction_uv_closeups.py" -- "$out/charts/plan.json" > "$work/charts.log"
            py "$s/closeups6.py" compose
        ;;
        checks)
            "$root/tools/heavy.sh" 4 "$shared/gltf_venv/bin/python" -B -W ignore \
                "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$glb" | tee "$out/winding.txt"
            py "$shared/texture_quality.py" "$glb" --json "$out/quality.json"
            "$root/tools/heavy.sh" 4 bwrap --ro-bind / / \
                --ro-bind "$glb" "$root/assets_source/worlds/mm7/models/mm7_m342.glb" \
                --bind "$out" "$p/review/wax" python3 -B "$p/review/inputs/wax_probe.py" > "$out/wax_probe.txt"
            py "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$glb" "$out/arm.json" \
                --side 'L= L ' --side 'R= R ' --exact --fps 60
            bash "$s/rebuild.sh" wrist "$glb" "$out/wrist.csv" | tee "$out/wrist.txt"
            py "$s/feet.py" "$glb" > "$out/feet.txt"
            py "$s/jumps.py" "$glb" Standing Walk2 Walking Jog Hit Death Dead Fidget > "$out/jumps.txt"
            py "$s/floor4.py" s6
            for world in mm7 xeen; do
                py "$shared/postprocess/gait_gate.py" --world "$world" --model mm7_m342.glb \
                    --candidate "$glb" --set stride_length=1.28 --set run_stride_length=1.799 > "$out/gait_$world.txt"
            done ;;
        switches)
            py "$s/switch_trials.py" s6
            target="$work/switch"
            mkdir -p "$target"
            python3 -B -I "$far/scripts/lod_split.py" "$target" "$glb"
            LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 timeout 600 /snap/bin/blender \
                --background --factory-startup --threads 4 --python-exit-code 1 \
                --python "$far/scripts/lod_render.py" -- "$target" mm7_m342 > "$target/render.log" 2>&1
            if grep 'LODRENDER fail' "$target/render.log"; then exit 1; fi
            python3 -B -I "$far/scripts/lod_score.py" "$target" | tee "$out/scores.tsv"
            test "$(wc -l < "$out/scores.tsv")" -eq 4
            py "$s/switch_sheet.py" s6 ;;
        viewer) "$root/tools/heavy.sh" 9 python3 -B "$s/viewer4.py" s6 ;;
        browser) "$root/tools/heavy.sh" 9 python3 -B "$s/check_viewer4.py" s6 ;;
        looks)
            for look in aa ab ac ba bb bc ca cb cc; do
                "$root/tools/heavy.sh" 16 timeout 600 /snap/bin/blender --background --factory-startup --threads 4 \
                    --python-exit-code 1 --python "$shared/look_check.py" -- \
                    "$p/review/viewer/m342_${look}_lod0.glb" "$out/look_$look.png" --neck 'FHP Neck' \
                    --head 'FHP Head' --clip Standing --turns '0,0;45,0;-45,0;45,-20;-45,20;0,20' --size 280 --cols 3 \
                    > "$work/look_$look.log" 2>&1
            done
            for clip in Standing Walk2; do
                "$root/tools/heavy.sh" 16 timeout 600 /snap/bin/blender --background --factory-startup --threads 4 \
                    --python-exit-code 1 --python "$shared/look_check.py" -- \
                    "$p/review/viewer/m342_aa_lod0.glb" "$out/look_$clip.png" --neck 'FHP Neck' \
                    --head 'FHP Head' --clip "$clip" --size 384 \
                    --turns '0,0;45,0;-45,0;30,0;45,-20;-45,-20;45,20;-45,20;0,20;0,-20;30,-15;-30,15' \
                    > "$work/look_$clip.log" 2>&1
            done ;;
        game)
            bash "$s/test_candidate.sh" reduce
            mv "$p/review/s4/"{luma_reduce.txt,brightness_reduce.json,nine_reduce.png} "$out/"
            py "$s/compare5.py" s6 ;;
        means) "$root/tools/heavy.sh" 6 "$far/venv/bin/python" -B "$s/means6.py" --s5 ;;
        scores|sheets)
            "$root/tools/heavy.sh" 6 "$far/venv/bin/python" -B "$s/sheets6.py" "$step" ;;
        *) echo "Unknown step $step" >&2; exit 1 ;;
    esac
done
