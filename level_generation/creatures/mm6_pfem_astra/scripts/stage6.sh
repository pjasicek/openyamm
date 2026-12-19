#!/usr/bin/env bash
# Replay the lighter distance levels from work/before_light.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
shared="$p/../claude_shared"
out="$p/review/lods"
glb="$p/export/mm6_pfem_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python=("$root/tools/heavy.sh" 16 python3)
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
far="$p/../lod_repair_claude"
lod=("$root/tools/heavy.sh" 16 "$far/venv/bin/python")
name=final
dir="$p/work/light/$name"
audit="$dir/pfem_audit"
if (( $# == 0 )); then set -- build bake transfer render audit contacts gate check review; fi
for step in "$@"; do
    case "$step" in
        build)
            "$root/tools/heavy.sh" 16 g++ -std=c++20 -shared -fPIC -O3 "$s/light_contact.cpp" -o "$p/work/light_contact.so"
            "${python[@]}" "$s/light_views.py" installed
            "${lod[@]}" "$s/light.py" "$name" 3630,1570 1850,550 1000,250
            "${python[@]}" "$s/light_views.py" "$name" ;;
        bake)
            "${python[@]}" "$s/light_shadow.py" "$name" ;;
        transfer)
            "${lod[@]}" "$far/scripts/unwrap_lods.py" "$dir/reduced.glb" PeasantF1 "$dir/bake" 2:512,3:256
            "${lod[@]}" "$far/scripts/transfer_textures.py" "$dir/reduced.glb" PeasantF1 "$dir/bake"
            "${lod[@]}" "$s/light_bake.py" "$name" ;;
        audit)
            PATH=/snap/bin:/usr/bin:/bin LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 bash "$far/scripts/audit.sh" \
                "$audit" "$dir/pfem.glb" ;;
        render)
            "${python[@]}" "$s/light_views.py" "$name" final_ ;;
        contacts)
            "${blender[@]}" "$s/light_contacts.py" -- "$name" ;;
        gate)
            "${python[@]}" "$s/light_lit.py" "$name"
            "${python[@]}" "$s/light_gate.py" "$name" ;;
        check)
            echo "$(jq -er .sha256 "$dir/gate.json")  $dir/pfem.glb" | sha256sum --check
            cp "$dir/pfem.glb" "$glb"
            cp "$dir/means.json" "$audit/scores.tsv" "$audit"/pfem/lod*.png "$out/"
            cp "$dir/lit_shadow.json" "$out/"
            cp "$dir/contacts.json" "$out/light_contacts.json"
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
            "${python[@]}" "$s/gate4.py" --light
            "${blender[@]}" "$s/reimport.py" --
            "${python[@]}" "$shared/postprocess/gait_gate.py" --world mm6 --model mm6_pfem.glb \
                --candidate "$glb" --set walking=Walking --set run=Running | tee "$p/review/gait_gate.txt"
            "$root/tools/heavy.sh" 16 "$shared/gltf_venv/bin/python" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$glb" | tee "$out/light_winding.txt" ;;
        review)
            "${python[@]}" "$s/viewer.py" --light
            # The wrapper runs Chrome from the repo root. Keep its UNIX socket path under 108 bytes.
            TMPDIR="${p#"$root"/}/work" "${python[@]}" "$s/check_review.py" --light ;;
        *) echo "Unknown stage 6 step $step" >&2; exit 1 ;;
    esac
done
