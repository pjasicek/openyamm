#!/usr/bin/env bash
# Requires the unchanged installed 6b exports and the evaluated 6b caches.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
w="$p/work/s7"
out="$p/review/s7"
dest="$p/export/s7"
root="$(realpath "$p/../../..")"
far="$p/../lod_repair_claude"
mkdir -p "$w" "$out" "$dest/A" "$dest/B"
export TMPDIR="$w" PYTHONPATH="$s:$far/scripts" ASTRA3A=1 PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 LOD_RENDER_CULL=1
run_far() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" -B "$@"
}
run_check() {
    "$root/tools/heavy.sh" 12 python3 -B "$@"
}
body=mm6_pmn2_astra.glb
staff=mm6_pmn2_staff_astra.glb
cmp "$p/export/$body" "$root/assets_source/worlds/mm6/models/mm6_pmn2.glb"
cmp "$p/export/$staff" "$root/assets_source/worlds/mm6/models/mm6_pmn2_staff.glb"
"$root/tools/heavy.sh" 4 g++ -O3 -std=c++20 -Wall -o "$w/collapse" "$s/collapse7.cpp"
run_far "$s/reduce7.py" Mage Staff trials
for node in Mage Staff; do
    sizes=2:512,3:256
    if [[ $node == Staff ]]; then sizes=2:256,3:128; fi
    run_far "$far/scripts/unwrap_lods.py" "$w/${node}_lods.glb" "$node" "$w/$node/bake" "$sizes"
    run_far "$far/scripts/transfer_textures.py" "$w/${node}_lods.glb" "$node" "$w/$node/bake"
done
run_far "$s/balance4.py" --s7
run_far "$far/scripts/apply_bake.py" "$w/Mage_lods.glb" Mage "$w/Mage/balanced" "$dest/A/$body" 2,3
run_far "$far/scripts/apply_bake.py" "$w/Staff_lods.glb" Staff "$w/Staff/balanced" "$dest/$staff" 2,3
run_far "$s/reduce7.py" 9000
run_far "$s/verify7.py"
run_far "$far/scripts/verify_far_only.py" "$p/export/$body" "$dest/A/$body" 1,2,3
cp "$p/export/$body" "$w/Installed.glb"
cp "$p/export/$staff" "$w/OldStaff.glb"
cp "$dest/A/$body" "$w/A.glb"
cp "$dest/B/$body" "$w/B.glb"
cp "$dest/$staff" "$w/Staff.glb"
for model in A B Staff; do
    "$root/tools/heavy.sh" 12 "$p/../claude_shared/gltf_venv/bin/python" -B -W ignore \
        "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
        "$w/$model.glb" > "$out/winding_$model.txt"
done
run_check "$far/scripts/lod_split.py" "$w/split" "$w"/{Installed,A,B,OldStaff,Staff}.glb
bash "$s/rebuild.sh" poses7 OldStaff Staff Installed A B
run_check "$far/scripts/lod_score.py" "$w/shots" > "$out/scores.tsv"
run_check "$s/shadows7.py"
run_check "$s/grip7.py"
run_check "$s/gait6.py" --s7 > "$out/gait.txt"
bash "$s/rebuild.sh" contact7 9000 1
run_check "$s/look6b.py" --s7
bash "$s/rebuild.sh" contact7 9000 1 extra
for image in close7 switches7 wire7; do
    run_check "$s/$image.py"
done
