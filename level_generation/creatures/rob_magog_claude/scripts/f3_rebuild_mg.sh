#!/usr/bin/env bash
# Audit lane F3 (2026-12-12): the devil's wrist seam fix carried to the Magog King (audit row 1: torn ring at both
# wrists, diamond holes on the supinated right forearm). Same steps as rob_devil_claude/scripts/f3_rebuild_dv.sh:
#   mg_v1.blend -> wrist_bridge_dv.py (the devil's script, copied) -> work/mg_v2.blend -> dump -> seam_tone.py on the
#   mg1 body base colour (kept as work/f3/dv_basecolor_mg1.png) -> gutter fill on the devil's layout (the body UVs are
#   the devil's) -> build_runtime_mg.sh work/mg_v2.blend -> viewer <rev>, gates_py.sh (with the graft seam gate).
# The mg1 export is kept as work/f3/rob_magog_mg1.glb. Usage: scripts/f3_rebuild_mg.sh <rev> [TB TH]
# f3b: the tone zone starts at TB-0.29 (ref-a TB-0.46..TB-0.32), not TB-0.04: the "diamond holes" on the supinated
# right forearm of f3a were dark paint at t ~0.7, above the old zone (rest render: no open edge, no back face).
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_magog_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
rev=$1; TB=${2:-0.84}; TH=${3:-0.90}
L=$M/work/f3/rebuild_$rev.txt; : > "$L"
export HEAVYSLOT_PRIO=1
[[ -f $M/work/f3/rob_magog_mg1.glb ]] || cp $M/export/rob_magog.glb $M/work/f3/rob_magog_mg1.glb
[[ -f $M/work/f3/dv_basecolor_mg1.png ]] || cp $M/textures/dv_basecolor.png $M/work/f3/dv_basecolor_mg1.png
CAP=8 bash $M/scripts/B.sh wrist_bridge_dv.py $M/work/mg_v1.blend $M/work/mg_v2.blend $M/work/f3/bridge.json $TB $TH >> "$L" 2>&1
echo "bridge exit $?" >> "$L"
CAP=8 bash $M/scripts/B.sh f3_dump_mesh.py $M/work/mg_v2.blend $M/work/f3/mg_v2.npz >> "$L" 2>&1
"$G" $S/seam_tone.py $M/work/f3/mg_v2.npz $M/work/f3/dv_basecolor_mg1.png $M/textures/dv_basecolor.png \
  --joints "Bip01 L Forearm,Bip01 L Hand" --joints "Bip01 R Forearm,Bip01 R Hand" --zone $(python3 -c "print(f'{$TB-0.29:.2f},1.04')") \
  --ref-a $(python3 -c "print(f'{$TB-0.46:.2f},{$TB-0.32:.2f}')") --ref-b 1.06,1.16 --overlay $M/work/f3/tone_overlay.png >> "$L" 2>&1
"$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py \
  /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/work/layout_v1.glb \
  $M/textures/dv_basecolor.png --in-place 2>&1 | grep -v Unexpected | tail -2 >> "$L"
bash $M/scripts/build_runtime_mg.sh $M/work/mg_v2.blend >> "$L" 2>&1; echo "build exit $?" >> "$L"
bash $M/scripts/viewer.sh "$rev" >> "$L" 2>&1; echo "viewer exit $?" >> "$L"
bash $M/scripts/gates_py.sh >> "$L" 2>&1; echo "gates exit $?" >> "$L"
sha256sum $M/export/rob_magog.glb >> "$L"
echo F3_END >> "$L"
