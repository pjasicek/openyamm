#!/usr/bin/env bash
# Round 6 (far trim): file gates on the candidate before install: winding, shadow leaks against v7, gait gate and a
# desktop cook. Usage: bash trim_gates.sh
set -uo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$p/../../..")"
shared="$root/level_generation/creatures/claude_shared"
work="$p/work/s6"
candidate="$work/candidate.glb"
v7="$p/export/mm6_dru1_astra_v7.glb"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
echo "== winding"
"$root/tools/heavy.sh" 16 "$shared/gltf_venv/bin/python" -B -W ignore \
    "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$candidate" 2>&1 | tail -2
echo "== shadow leaks (v7, candidate)"
for glb in "$v7" "$candidate"; do
    python3 -B "$root/level_generation/creatures/audit_mm678_20261111/lod_audit/shadow_check.py" 110.4 "$glb"
done
echo "== gait gate"
"$root/tools/heavy.sh" 16 python3 -B "$shared/postprocess/gait_gate.py" --world mm6 --model mm6_dru1.glb \
    --candidate "$candidate" --set walking=Walking --set run=Jog --set stride_length=1.22 \
    --set run_stride_length=2.17 2>&1 | tail -6
echo "== desktop cook"
source_dir="$work/cook/source"
mkdir -p "$source_dir/worlds/mm6/models"
cp "$candidate" "$source_dir/worlds/mm6/models/mm6_dru1.glb"
TMPDIR="$work" "$root/tools/heavy.sh" 16 python3 -B "$root/tools/cook_models.py" --source "$source_dir" \
    --output "$work/cook/cooked" --profile desktop 2>&1 | tail -3
