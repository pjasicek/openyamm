#!/usr/bin/env bash
# Joint F3/F4/F5 build on the original exported bodies from swap_left_hand.
# Usage: CREATURE_TOKEN=... bash scripts/f3_rebuild_wp.sh <rev> [a|bc ...]
# The pre-F3 bodies and base colours are retained in work/f3/. The two
# attachments must stay byte-identical to their installed sources.
set -euo pipefail
p=$(realpath "$(dirname "$0")/..")
c=$(dirname "$p")
repo=$(realpath "$c/../..")
if [[ ${1:-} != --in-slot ]]; then
    exec "$c/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
rev=$1
shift
if [[ $# == 0 ]]; then set -- a bc; fi
G=$c/claude_shared/gltf_venv/bin/python
s=$p/scripts
e=$p/export
f=$p/work/f3
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1

# Inherited shared humanoid failures are compared to mm6_cle by the two
# run_checks scripts. Do not lose one tier's comparisons to the other.
for part in "$@"; do
    case "$part" in
      a)  stem=rob_winged_priest; body=body_bald_v4; tiers=(a); suffix=""; prop=${stem}_crescents ;;
      bc) stem=rob_winged_priest_bc; body=body_bc_v2; tiers=(b c); suffix=_bc; prop=${stem}_crescent ;;
      *) echo "Unknown body $part" >&2; exit 1 ;;
    esac
    cmp "$repo/assets_source/engine/models/$stem.glb" "$f/${stem}_installed.glb"
    "$G" "$s/cuff_bridge.py" "$p/work/$body.glb" "$f/bridge_$part.glb" "${tiers[@]}"
    for t in "${tiers[@]}"; do
        "$G" "$c/claude_shared/gutter_fill.py" "$f/bridge_$part.glb" "$f/rob_${t}_"{basecolor,normal,metal_rough}.png --in-place
    done
    if [[ "$part" == a ]]; then
        BODY="$f/bridge_a.glb" LADDER=c0.2499/0.1249 bash "$s/build_runtime.sh" --in-slot "a=$f/rob_a"
    else
        BODY_BC="$f/bridge_bc.glb" MAPS_BC="$f" bash "$s/build_runtime_bc.sh" --in-slot
        for model in "$stem" "${stem}_runtime_lod0"; do
            mv "$e/$model.glb" "$f/${model}_uncapped.glb"
            "$G" "$s/headdress_c.py" "$f/${model}_uncapped.glb" "$e/$model.glb" "$f/${model}_headdress.json"
            "$G" "$wind" "$e/$model.glb"
        done
    fi
    cmp "$repo/assets_source/engine/models/$prop.glb" "$e/$prop.glb"
    CAP_C=1 bash "$s/run_checks${suffix}.sh" --in-slot "${rev}_$part" | tee "$f/checks_${rev}_$part.txt"
    grep -q '^SEAMGATE PASS' "$f/checks_${rev}_$part.txt"
    jq -e 'all(.nodes[]; length == 4) and all(.nodes[][][]; .escaping == 0)' \
        "$p/review/gates/reduction_uv_audit_${rev}_$part.json"
done
