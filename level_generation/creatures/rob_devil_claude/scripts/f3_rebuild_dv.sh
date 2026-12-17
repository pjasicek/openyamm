#!/usr/bin/env bash
# Audit lane F3 (2026-12-12): the wrist seam fix rebuild (audit row 1: torn ring at both wrists).
#   uv_v1.blend -> wrist_bridge_dv.py (cut both pieces on planes, zipper band, one weight profile over the join)
#   -> work/uv_v2.blend -> dump -> seam_tone.py: the hand base's formerly hidden (AO-dark) texels and the band toned
#   to the skin across the join, from the r6 base colour (kept as work/f3/dv_basecolor_r6.png) -> gutter fill ->
#   build_runtime_dv.sh work/uv_v2.blend (export, whip grip, clips, LODs, tiers, far LOD ladder) -> viewer <rev>,
#   gates_py.sh (now with the graft seam gate).
# The r6 export is kept as work/f3/rob_devil_r6.glb. Usage: scripts/f3_rebuild_dv.sh <rev> [TB TH]
# Log: work/f3/rebuild_<rev>.txt
set -uo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
rev=$1; TB=${2:-0.84}; TH=${3:-0.90}
L=$D/work/f3/rebuild_$rev.txt; : > "$L"
export HEAVYSLOT_PRIO=1
[[ -f $D/work/f3/rob_devil_r6.glb ]] || cp $D/export/rob_devil.glb $D/work/f3/rob_devil_r6.glb
[[ -f $D/work/f3/dv_basecolor_r6.png ]] || cp $D/textures/dv_basecolor.png $D/work/f3/dv_basecolor_r6.png
CAP=8 bash $D/scripts/B.sh wrist_bridge_dv.py $D/work/uv_v1.blend $D/work/uv_v2.blend $D/work/f3/bridge.json $TB $TH >> "$L" 2>&1
echo "bridge exit $?" >> "$L"
CAP=8 bash $D/scripts/B.sh f3_dump_mesh.py $D/work/uv_v2.blend $D/work/f3/uv_v2.npz >> "$L" 2>&1
"$G" $S/seam_tone.py $D/work/f3/uv_v2.npz $D/work/f3/dv_basecolor_r6.png $D/textures/dv_basecolor.png \
  --joints "Bip01 L Forearm,Bip01 L Hand" --joints "Bip01 R Forearm,Bip01 R Hand" --zone $(python3 -c "print(f'{$TB-0.04:.2f},1.04')") \
  --ref-a $(python3 -c "print(f'{$TB-0.24:.2f},{$TB-0.06:.2f}')") --ref-b 1.06,1.16 --overlay $D/work/f3/tone_overlay.png >> "$L" 2>&1
"$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py $D/work/layout_v1.glb \
  $D/textures/dv_basecolor.png --in-place 2>&1 | grep -v Unexpected | tail -2 >> "$L"
bash $D/scripts/build_runtime_dv.sh $D/work/uv_v2.blend >> "$L" 2>&1; echo "build exit $?" >> "$L"
bash $D/scripts/viewer.sh "$rev" >> "$L" 2>&1; echo "viewer exit $?" >> "$L"
bash $D/scripts/gates_py.sh >> "$L" 2>&1; echo "gates exit $?" >> "$L"
sha256sum $D/export/rob_devil.glb >> "$L"
echo F3_END >> "$L"
