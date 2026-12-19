#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$s/../work" "$s/../review"
run_blender() {
    "$root/tools/heavy.sh" 16 timeout 600 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$1.py" -- "${@:2}"
}
export OMP_NUM_THREADS=1
work="$s/../work"
export TMPDIR="$work"
generate() {
    "$root/tools/heavy.sh" 16 python3 -B "$s/$1.py" "${@:2}"
}
if [[ ${1:-} == s5e ]]; then
    mkdir -p "$work/s5e" "$s/../review/s5e"
    candidate="$work/s5e/candidate.glb"
    generate build5e
    bash "$s/cook4c.sh" v5 "$s/../export/mm6_dru1_astra_v5.glb" s5e
    bash "$s/cook4c.sh" v6 "$s/../export/mm6_dru1_astra_v6.glb" s5e
    bash "$s/cook4c.sh" pfem "$root/assets_source/worlds/mm6/models/mm6_pfem.glb" s5e
    bash "$s/cook4c.sh" new "$candidate" s5e
    bash "$s/winding4c.sh" s5e
    bash "$s/audits.sh" gait s5e "$candidate"
    generate gate5e
    g++ -std=c++20 -Wall -O2 -fPIC -shared "$s/far5e.cpp" -lEGL -lGL -o "$work/s5e/far.so"
    generate far5e
    exit
fi
if [[ ${1:-} == s5d ]]; then
    mkdir -p "$work/s5d" "$s/../review/s5d"
    candidate="$work/s5d/candidate.glb"
    generate paint5d
    bash "$s/cook4c.sh" old "$s/../export/mm6_dru1_astra_v5.glb" s5d
    bash "$s/cook4c.sh" new "$candidate" s5d
    bash "$s/winding4c.sh" s5d
    bash "$s/audits.sh" gait s5d "$candidate"
    bash "$s/audits.sh" look s5d "$candidate"
    generate view5d
    generate view5d wrap
    generate show5d
    generate gate5d
    exit
fi
if [[ ${1:-} == s5c ]]; then
    mkdir -p "$work/s5c" "$s/../review/s5c"
    candidate="$work/s5c/candidate.glb"
    generate build5c
    generate show5c transplant
    generate export5c
    generate poses5c
    run_blender contact5c
    bash "$s/winding4c.sh" s5c
    bash "$s/audits.sh" gait s5c "$candidate"
    bash "$s/audits.sh" look s5c "$candidate"
    generate show5c
    generate show5c arms
    generate gate5c
    exit
fi
if [[ ${1:-} == s5a ]]; then
    mkdir -p "$work/s5a" "$s/../review/s5a"
    generate sculpt5
    generate poses5
    run_blender contact5 old
    run_blender contact5
    bash "$s/winding4c.sh" s5a
    bash "$s/audits.sh" gait s5a "$work/s5a/candidate.glb"
    generate gate5
    generate study5
    generate study5 arms
    exit
fi
if [[ $# -gt 0 ]]; then
    run_blender "$@"
    exit
fi
if [[ -f "$s/../export/mm6_dru1_astra_v3.glb" ]]; then
    candidate="$work/s4d/candidate.glb"
    mkdir -p "$work/s4d" "$s/../review/s4d"
    generate roll4d
    bash "$s/cook4c.sh" old "$s/../export/mm6_dru1_astra_v2.glb"
    bash "$s/cook4c.sh" new "$s/../export/mm6_dru1_astra_v3.glb"
    bash "$s/cook4c.sh" new "$candidate" s4d
    bash "$s/winding4c.sh" s4d
    generate gate4d
    generate light4d
    generate show4d
    for tier in 0 1 2; do generate test4d "$tier"; done
    bash "$s/audits.sh" gait s4d "$candidate"
    generate publish4d
    exit
fi
if [[ -f "$s/../export/mm6_dru1_astra_v2.glb" ]]; then
    candidate="$work/s4c/candidate.glb"
    mkdir -p "$work/s4c" "$s/../review/s4c"
    generate separate4c
    generate build4c
    bash "$s/cook4c.sh" old "$s/../export/mm6_dru1_astra_v2.glb"
    bash "$s/cook4c.sh" new "$candidate"
    bash "$s/winding4c.sh"
    run_blender lod_contacts s4c
    generate gate4c
    generate means4c
    generate matrix4c
    generate show4c
    bash "$s/audits.sh" gait s4c "$candidate"
    generate publish4c
    exit
fi
# Round 4b uses the fitted S3B rig and the installed v1 paint.
p="$(realpath "$s/..")"
far="$p/../lod_repair_claude"
run_lod() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" -B "$@"
}
mkdir -p "$p/review/s4b" "$p/review/lods" "$p/export"
v1="$p/export/mm6_dru1_astra_v1.glb"
test "$(sha256sum "$v1" | cut -d' ' -f1)" = 25a67b31d1424c4990a9945d6296f92b8f9c0e6273e417492a9bc42217aa2768
generate pleats
generate colour4b
generate export_candidate --s4b
run_lod "$s/reduce.py"
run_blender lod_contacts
run_blender studio_final
generate cloth_views
generate paint_probe
run_lod "$s/prepare_maps.py"
LOD_PARAM_TOLERANCE=.0015 run_lod "$far/scripts/transfer_textures.py" "$work/reduced.glb" Druidess "$work/bake4" 1,2,3
bash "$s/publish.sh"
generate cloth_views motion
bash "$s/audits.sh" look
bash "$s/audits.sh" gait
generate gate4
run_blender reimport
generate viewer
generate check_review
generate switches
