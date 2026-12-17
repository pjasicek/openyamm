#!/usr/bin/env bash
# Audit lane F3 (2026-12-12): the torn gold bracers and the pinched elbows (audit REVIEW rows 1 and 2's elbow).
#   uv_v2.blend -> bracer_fix_hd.py -> work/uv_v3.blend -> dump -> seam_tone.py (body texels only) evens out the dark
#   smudges the poking stub left baked in the bracer's gold (t 0.56-1.0) on the r10 base colour (kept as
#   work/f3/hd_basecolor_r10.png) -> fill.sh (gutter) -> build_runtime.sh work/uv_v3.blend -> viewer <rev> ->
#   gates_py.sh (now with the graft seam gate, --inner).
# The r10 export is kept as work/f3/rob_horned_demon_r10.glb. Usage: scripts/f3_rebuild_hd.sh <rev>
set -euo pipefail
H=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_horned_demon_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
rev=$1
L=$H/work/f3/rebuild_$rev.txt; : > "$L"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
[[ -f $H/work/f3/rob_horned_demon_r10.glb ]] || cp $H/export/rob_horned_demon.glb $H/work/f3/rob_horned_demon_r10.glb
[[ -f $H/work/f3/hd_basecolor_r10.png ]] || cp $H/textures/hd_basecolor.png $H/work/f3/hd_basecolor_r10.png
bash $H/scripts/B.sh bracer_fix_hd.py $H/work/uv_v2.blend $H/work/uv_v3.blend $H/work/f3/bracer.json >> "$L" 2>&1
echo "bracer exit $?" >> "$L"
bash $H/scripts/B.sh f3_dump_mesh.py $H/work/uv_v3.blend $H/work/f3/uv_v3.npz >> "$L" 2>&1
"$G" $S/seam_tone.py $H/work/f3/uv_v3.npz $H/work/f3/hd_basecolor_r10.png $H/textures/hd_basecolor.png \
  --joints "Bip01 L Forearm,Bip01 L Hand" --joints "Bip01 R Forearm,Bip01 R Hand" --zone 0.56,1.0 \
  --ref-a 0.56,1.0 --ref-b 0.56,1.0 --ref-b-piece body --zone-piece body --overlay $H/work/f3/tone_overlay.png >> "$L" 2>&1
bash $H/scripts/fill.sh >> "$L" 2>&1
bash $H/scripts/build_runtime.sh $H/work/uv_v3.blend >> "$L" 2>&1; echo "build exit $?" >> "$L"
bash $H/scripts/viewer.sh "$rev" >> "$L" 2>&1; echo "viewer exit $?" >> "$L"
bash $H/scripts/gates_py.sh >> "$L" 2>&1; echo "gates exit $?" >> "$L"
sha256sum $H/export/rob_horned_demon.glb >> "$L"
echo F3_END >> "$L"
