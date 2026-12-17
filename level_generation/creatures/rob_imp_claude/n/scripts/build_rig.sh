#!/usr/bin/env bash
# Imp rig build: fit -> heat rig (Blender) -> raw export -> reskel -> clips. Usage: build_rig.sh <rev, e.g. v1>
set -euo pipefail
R=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
CL=$n/scripts/clips_imp.py
python3 "$n/scripts/fit_imp.py" "$n/donor/lomm_gargoyle_m/lomm_gargoyle.glb" "$n/fit_$R.json" "$n/work/fit_$R.json" | tail -1
[[ -f "$n/donor/lomm_gargoyle_stand0.glb" ]] || python3 "$n/scripts/donor_rest_at.py" "$n/donor/lomm_gargoyle_m/lomm_gargoyle.glb" Stand 0 "$n/donor/lomm_gargoyle_stand0.glb"
CUT=3000 CAP=12 bash "$n/scripts/B.sh" rig_imp.py "$n/work/${CLEAN:-clean_v1}.blend" "$n/work/fit_$R.json" "$n/tail_$R.json" "$n/work/rig_$R.blend" "$n/work/rig_$R.json" "${SPINE:-0}" "${SMOOTH:-0}"
bash "$n/scripts/B.sh" export_rig.py "$n/work/rig_$R.blend" "$n/work/rig_${R}_raw.glb"
python3 "$n/scripts/reskel.py" "$n/work/rig_${R}_raw.glb" "$n/work/fit_$R.json" "$n/tail_$R.json" "$n/work/rig_${R}_bind.glb"
bash "$n/scripts/clips_only.sh" "$R"
