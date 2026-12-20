#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
C="$(dirname "$P")"
R="$(realpath "$P/../../..")"
W="$P/work"
A="$P/review/s4"
F="$C/lod_repair_claude"
GLB="$P/export/mm7_m322_astra.glb"
far() { "$R/tools/heavy.sh" 8 "$F/venv/bin/python" -B "$@"; }
blender_step() { "$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" "level_generation/creatures/mm7_m322_astra/scripts/$1.py"; }
mkdir -p "$A"
if (( $# == 0 )); then set -- paint reduce bake publish check review viewer; fi
for step in "$@"; do
    case "$step" in
        paint|regrade)
            if [[ "$step" == paint ]]; then bash "$S/stage3.sh"; else bash "$S/stage3.sh" review; fi ;;
        reduce)
            far "$S/levels.py"
            far "$F/scripts/unwrap_lods.py" "$W/reduced.glb" Elf "$W/bake" 2:512,3:256 ;;
        bake)
            far "$F/scripts/transfer_textures.py" "$W/reduced.glb" Elf "$W/bake" | tee "$A/transfer.txt" ;;
        publish)
            far "$S/filter.py"
            far "$F/scripts/apply_bake.py" "$W/reduced.glb" Elf "$W/balanced" "$W/baked.glb" 2,3
            far "$F/scripts/verify_far_only.py" "$W/reduced.glb" "$W/baked.glb"
            python3 -B "$S/shaft.py" | tee "$A/shaft.txt" ;;
        check)
            "$R/tools/heavy.sh" 6 "$C/claude_shared/gltf_venv/bin/python" -W ignore \
                "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$GLB" | tee "$A/winding.txt"
            "$R/tools/heavy.sh" 6 python3 -B "$C/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m322.glb \
                --candidate "$GLB" --set walking=Walking --set run=Jog --set stride_length=1.5367 \
                --set run_stride_length=2.0086 | tee "$A/gait.txt"
            far "$C/audit_mm678_20261111/lod_audit/shadow_check.py" 99.97 "$GLB" | tee "$A/shadow.json"
            "$R/tools/heavy.sh" 6 python3 -B "$S/check4.py" ;&
        roundtrip)
            blender_step reimport
            blender_step contact4
            python3 -I "$F/scripts/lod_split.py" "$W/switch" "$GLB"
            export LOD_RENDER_CULL=1
            blender_step switch
            python3 -I "$F/scripts/lod_score.py" "$W/switch" | tee "$A/scores.tsv" ;;
        review)
            "$R/tools/heavy.sh" 6 python3 -B "$S/sheets4.py" ;;
        viewer)
            "$R/tools/heavy.sh" 8 python3 -B "$S/viewer.py"
            "$R/tools/heavy.sh" 8 python3 -B "$S/browser.py" ;;
        *) echo "Unknown step $step" >&2; exit 1 ;;
    esac
done
