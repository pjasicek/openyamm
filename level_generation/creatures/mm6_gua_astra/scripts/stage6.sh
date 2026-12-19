#!/usr/bin/env bash
# Rebuild the guard's distance levels against the accepted source.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
shared="$p/../claude_shared"
out="$p/review/lods"
glb="$p/export/mm6_gua_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python=("$root/tools/heavy.sh" 16 python3)
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
far="$p/../lod_repair_claude"
lod=("$root/tools/heavy.sh" 16 "$far/venv/bin/python")
name=${TRIAL:-trim}
dir="$p/work/light/$name"
audit="$dir/guard_audit"
if (( $# == 0 )); then set -- build maps bake render check review; fi
for step in "$@"; do
    case "$step" in
        build)
            "${lod[@]}" "$s/light.py" "$name" 3700,1340 1680,520 914,286 ;;
        maps)
            "${lod[@]}" "$far/scripts/unwrap_lods.py" "$dir/reduced.glb" Guard "$dir/bake" 2:512,3:256
            "${lod[@]}" "$far/scripts/transfer_textures.py" "$dir/reduced.glb" Guard "$dir/bake" 2
            "${lod[@]}" "$far/scripts/transfer_textures.py" "$dir/reduced.glb" Guard "$dir/bake" 3 ;;
        bake)
            "${python[@]}" "$s/light_shadow.py" "$name"
            "${lod[@]}" "$s/light_bake.py" "$name" ;;
        render)
            PATH=/snap/bin:/usr/bin:/bin LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 bash "$far/scripts/audit.sh" \
                "$audit" "$dir/guard.glb"
            "${python[@]}" "$s/light_views.py" "$name"
            "${python[@]}" "$s/light_views.py" "$name" final_ 1
            "${python[@]}" "$s/light_views.py" "$name" final_ 2 3
            "${python[@]}" "$s/light_grip.py" "$name"
            "${python[@]}" "$s/light_gate.py" "$name" ;;
        check)
            echo "$(jq -er .sha256 "$dir/gate.json")  $dir/guard.glb" | sha256sum --check
            cp "$dir/guard.glb" "$glb"
            cp "$dir/means.json" "$dir/mail.json" "$audit/scores.tsv" "$audit"/guard/lod*.png "$out/"
            cp "$dir/gate.json" "$out/light_gate.json"
            cp "$dir/grip.json" "$out/light_grip.json"
            cp "$dir/installed.json" "$out/light_installed.json"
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
            "${python[@]}" "$s/gate4.py" --light "$name"
            "${python[@]}" "$s/light_lit.py"
            "${blender[@]}" "$s/reimport.py" --
            "${python[@]}" "$shared/postprocess/gait_gate.py" --world mm6 --model mm6_gua.glb --candidate "$glb" | tee "$p/review/gait_gate.txt"
            "$root/tools/heavy.sh" 16 "$shared/gltf_venv/bin/python" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$glb" | tee "$p/review/s4/winding.txt" ;;
        review)
            # Chrome needs a short path for its Unix socket.
            exec 3<"$p/work"
            TMPDIR="/proc/$$/fd/3" bash "$s/rebuild.sh" viewer ;;
        *) echo "Unknown stage 6 step $step" >&2; exit 1 ;;
    esac
done
