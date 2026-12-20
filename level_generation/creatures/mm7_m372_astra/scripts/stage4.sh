#!/usr/bin/env bash
# Rebuild from the approved clay GLB, frozen arrays and saved stage 3 paint.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
w="$p/work"
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
blender_job() {
    "$heavy" 16 timeout 720 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
if [[ ${ASTRA_STAGE:-} == 6 ]]; then
    mkdir -p "$p/review/s6" "$w/s6/backup"
    if [[ ! -e "$w/s6/backup/mm7_m372.glb" ]]; then
        cp "$w/before_install/mm7_m372.glb" "$w/s6/backup/"
    fi
    cmp "$w/before_install/mm7_m372.glb" "$w/s6/backup/mm7_m372.glb"
    sha256sum -c "$w/s5/paint.sha256"
    python3 "$s/paint_gate6.py"
    cp "$w/s5/orig/surface.npz" "$w/s5/orig/motion.npz" "$w/"
    "$heavy" 5 python3 "$s/reference6.py"
    python3 "$s/bell6.py"
    blender_job rig > "$w/s6/rig.log"
    blender_job freeze > "$w/s6/freeze.log"
    python3 "$s/candidate.py"
    "$heavy" 5 python3 "$s/gate2.py"
    "$heavy" 5 python3 "$s/gate5.py"
    "$heavy" 5 python3 "$s/plates.py" Standing Walk2
elif [[ ${ASTRA_STAGE:-} == 5 ]]; then
    mkdir -p "$p/review/s5"
    sha256sum -c "$w/s5/paint.sha256"
    python3 "$s/bell5.py"
    blender_job rig > "$w/s5/rig.log"
    blender_job freeze > "$w/s5/freeze.log"
    python3 "$s/candidate.py"
    "$heavy" 5 python3 "$s/gate2.py"
    "$heavy" 5 python3 "$s/gate5.py"
    "$heavy" 5 python3 "$s/plates.py" Standing Walk2 Jog Hit Fidget
else
    sha256sum -c "$w/s4/frozen.sha256"
    mkdir -p "$p/review/s4"
    "$heavy" 7 python3 "$s/paint.py" body head
    python3 "$s/ramps.py"
    "$heavy" 7 python3 "$s/dyes.py"
    "$heavy" 6 python3 "$s/grain.py"
    "$heavy" 6 python3 "$s/colour_sheets.py"
fi
"$heavy" 12 "$p/../lod_repair_claude/venv/bin/python" -B "$s/reduce4.py"
"$heavy" 12 "$p/../lod_repair_claude/venv/bin/python" -B "$s/bake4.py"
"$heavy" 7 python3 "$s/export4.py"
"$p/../claude_shared/gltf_venv/bin/python" -W ignore "$p/../../decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/mm7_m372_astra.glb" | tee "$p/review/s4/winding.txt"
"$heavy" 5 python3 "$s/means4.py"
blender_job reimport4 > "$w/s4/reimport.log"
"$heavy" 6 python3 "$p/../claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m372.glb --candidate "$p/export/mm7_m372_astra.glb" --set stride_length=1.35 --set run_stride_length=1.597 > "$p/review/s4/gait.txt"
"$heavy" 5 python3 "$s/contract4.py"
"$heavy" 4 python3 "$s/lining4.py"
if [[ ${ASTRA_STAGE:-} == 5 || ${ASTRA_STAGE:-} == 6 ]]; then
    blender_job wrists "$p/export/mm7_m372_astra.glb" "$p/review/s2/wrist.csv" > "$w/wrist.log"
    grep '^GATE ' "$w/wrist.log" > "$p/review/s2/wrist.txt"
    test "$(grep -c ' ok 0/' "$p/review/s2/wrist.txt")" -eq 16
else
    "$heavy" 7 python3 "$s/sheets4.py"
fi
"$heavy" 7 python3 "$s/viewer4.py"
"$heavy" 7 timeout 700 python3 "$s/check_viewer4.py"
if [[ ${ASTRA_STAGE:-} == 6 ]]; then
    python3 "$p/../claude_shared/texture_quality.py" "$p/review/viewer/m372_aa_lod0.glb" --json "$p/review/s6/quality.json"
    blender_job side5 old > "$w/s6/sideold.log"
    blender_job side5 new > "$w/s6/sidenew.log"
    "$heavy" 5 python3 "$s/sheets5.py"
    "$heavy" 5 python3 "$s/outline6.py"
    python3 "$s/paint_gate6.py" --export
    python3 "$s/verify6.py"
    sha256sum -c "$w/s5/paint.sha256"
    exit
elif [[ ${ASTRA_STAGE:-} == 5 ]]; then
    python3 "$p/../claude_shared/texture_quality.py" "$p/review/viewer/m372_aa_lod0.glb" --json "$p/review/s5/quality.json"
    blender_job side5 old > "$w/s5/sideold.log"
    blender_job side5 new > "$w/s5/sidenew.log"
    "$heavy" 5 python3 "$s/sheets5.py"
    python3 "$s/verify5.py"
    exit
fi
"$heavy" 16 timeout 360 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$p/../claude_shared/look_check.py" -- "$p/review/viewer/m372_aa_lod0.glb" "$p/review/s4/look.png" --size 448 --turns '0,0;60,0;-60,0;0,20;0,-20;60,20;-60,20;60,-20;-60,-20' --cols 3 > "$w/s4/look.log"
