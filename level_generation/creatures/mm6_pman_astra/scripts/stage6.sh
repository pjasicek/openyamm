#!/usr/bin/env bash
# Replay Stage 6 against the accepted Stage 5 export kept in work/before_s6.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
shared="$p/../claude_shared"
out="$p/review/lods"
glb="$p/export/mm6_pman_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python=("$root/tools/heavy.sh" 12 python3)
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
far="$p/../lod_repair_claude"
lod=("$root/tools/heavy.sh" 16 "$far/venv/bin/python")
name=feet
dir="$p/work/s6/$name"
audit="$dir/peasant_audit"
if (( $# == 0 )); then set -- build render check review; fi
for step in "$@"; do
    case "$step" in
        build)
            "${lod[@]}" "$s/light.py" "$name" 3070,1430 1420,480 820,180
            "${python[@]}" "$s/light_shadow.py" "$name"
            "${lod[@]}" "$far/scripts/unwrap_lods.py" "$dir/reduced.glb" Peasant "$dir/bake" 2:512,3:256
            "${lod[@]}" "$far/scripts/transfer_textures.py" "$dir/reduced.glb" Peasant "$dir/bake"
            "${lod[@]}" "$s/light_bake.py" "$name" ;;
        render)
            PATH=/snap/bin:/usr/bin:/bin LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 bash "$far/scripts/audit.sh" \
                "$audit" "$dir/peasant.glb"
            "${python[@]}" "$s/light_views.py" "$name" final_
            "${python[@]}" "$s/light_gate.py" "$name" ;;
        check)
            echo "$(jq -er .sha256 "$dir/gate.json")  $dir/peasant.glb" | sha256sum --check
            cp "$dir/peasant.glb" "$glb"
            cp "$dir/means.json" "$audit/scores.tsv" "$audit"/peasant/lod*.png "$out/"
            cp "$dir/gate.json" "$out/light_gate.json"
            cp "$dir/outline.json" "$out/light_outline.json"
            for level in 1 2 3; do
                sizes=(0 450 180 72)
                size="${sizes[$level]}"
                tile=6x1
                if (( level == 1 )); then tile=2x3; fi
                panels=()
                for view in front q34 side; do
                    panels+=("$out/lod$((level-1))_$view.png" "$out/lod${level}_$view.png")
                done
                montage "${panels[@]}" -tile "$tile" -geometry "${size}x$size+0+0" "$out/switch_$size.png"
            done
            "${python[@]}" "$s/gate4.py" --turn --light "$name"
            "${python[@]}" "$s/light_lit.py"
            "${blender[@]}" "$s/reimport.py" -- --turn
            "${python[@]}" "$s/gait.py" | tee "$p/review/gait_gate.txt"
            "$shared/gltf_venv/bin/python" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$glb" | tee "$p/review/s4/winding.txt" ;;
        review) bash "$s/stage4.sh" review ;;
        *) echo "Unknown stage 6 step $step" >&2; exit 1 ;;
    esac
done
