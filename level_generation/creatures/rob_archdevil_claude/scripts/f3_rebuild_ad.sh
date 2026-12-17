#!/usr/bin/env bash
# Audit lane F3 (2026-12-12): forearm chain rings (audit row 2). uv_ad.blend -> forearm_bridge_ad.py (the forearm one
# skin tube: body cut at t 0.38, the hand piece's forearm stretched up to it, zipper band, one weight profile) ->
# ring_fix_ad.py (rings square to the axis, the C closed, shrink-wrapped 6 mm off the skin, one weight row per ring)
# -> work/uv_ad_f3.blend; ring_paint_ad.py (ring texels in chain paint only) on the a2c base colour (kept as
# work/f3/ad_basecolor_a2c.png), fill_ad.sh, build_runtime_ad.sh on the new blend, viewer, gates_py.sh (now with the
# graft seam gate). The installed a2c export is kept as work/f3/rob_archdevil_a2c.glb.
# Usage: scripts/f3_rebuild_ad.sh <rev>
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
rev=$1
L=$R/work/f3/rebuild_$rev.txt; : > "$L"
export HEAVYSLOT_PRIO=1
[[ -f $R/work/f3/rob_archdevil_a2c.glb ]] || cp $R/export/rob_archdevil.glb $R/work/f3/rob_archdevil_a2c.glb
[[ -f $R/work/f3/ad_basecolor_a2c.png ]] || cp $R/textures/ad_basecolor.png $R/work/f3/ad_basecolor_a2c.png
bash $R/scripts/B.sh forearm_bridge_ad.py $R/work/uv_ad.blend $R/work/f3/bridge_ad.blend $R/work/f3/bridge_ad.json >> "$L" 2>&1
echo "bridge exit $?" >> "$L"
bash $R/scripts/B.sh ring_fix_ad.py $R/work/f3/bridge_ad.blend $R/work/uv_ad_f3.blend $R/work/f3/ring_ad.json >> "$L" 2>&1
echo "rings exit $?" >> "$L"
bash $R/scripts/B.sh f3_dump_mesh.py $R/work/uv_ad_f3.blend $R/work/f3/uv_ad_f3.npz >> "$L" 2>&1
"$G" $R/scripts/ring_paint_ad.py $R/work/f3/uv_ad_f3.npz $R/work/f3/ad_basecolor_a2c.png $R/textures/ad_basecolor.png >> "$L" 2>&1
# audit F5 (2026-12-12, row 1): the lower mane's flat black body-set paint gets the head set's hair tone and strands
"$G" $R/scripts/mane_paint_ad.py $R/work/f3/uv_ad_f3.npz $R/textures/ad_basecolor.png $R/textures/ad_head_basecolor.png \
  $R/textures/ad_basecolor.png >> "$L" 2>&1
bash $R/scripts/fill_ad.sh >> "$L" 2>&1
bash $R/scripts/build_runtime_ad.sh $R/work/uv_ad_f3.blend >> "$L" 2>&1
echo "build exit $?" >> "$L"
bash $R/scripts/viewer.sh "$rev" >> "$L" 2>&1
echo "viewer exit $?" >> "$L"
bash $R/scripts/gates_py.sh >> "$L" 2>&1
echo "gates exit $?" >> "$L"
sha256sum $R/export/rob_archdevil.glb >> "$L"
echo F3_END >> "$L"
