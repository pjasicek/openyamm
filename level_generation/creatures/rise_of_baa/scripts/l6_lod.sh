#!/usr/bin/env bash
# Lane L6: far-LOD repair of a family's candidate (LOD playbook section 7): repair.py on export/rob_<f>.glb (run kept
# in lod_repair_claude/work/<run>/), then fix_variant_maps.py --all on the chosen step (per-skin far maps), result in
# export/rob_<f>.glb (the pre-repair export kept as work/before/rob_<f>_pre_lodrepair.glb).
# The far LODs are rebuilt from LOD0's vertex buffers (build_lods.py: LOD0's skin weights copied, no weight transfer;
# clips kept), so the far meshes take LOD0's weights; the project's optional scripts/grip_fix.sh <in> <out> (grip
# work, only called here) is applied once more after the repair so every mesh carries the grip fix exactly.
# Run through heavyslot (Blender inside). Usage: l6_lod.sh <family>
set -euo pipefail
f=$1
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_${f}_claude
L=$C/lod_repair_claude
export LOD_REPAIR_RUN=rob_${f}_$(date +%Y%m%d_%H%M%S)
export LOD_REPAIR_PYTHON=$L/venv/bin/python
echo "RUN $LOD_REPAIR_RUN"
cp -p "$P/export/rob_$f.glb" "$P/work/before/rob_${f}_pre_lodrepair.glb"
python3 "$L/scripts/repair.py" --source "$P/export/rob_$f.glb" "rob_$f" > "$P/work/lod_repair.log" 2>&1
W=$L/work/$LOD_REPAIR_RUN/rob_$f
chosen=$(python3 -c "import json; r = json.load(open('$W/result.json')); print(r['chosen'], r['passed'], r['accepted'])")
echo "CHOSEN $chosen"
step=${chosen%% *}
cd "$L/scripts"
"$L/venv/bin/python" fix_variant_maps.py "$W/$step.glb" "$P/work/rob_${f}_lodfix.glb" --all --param "$W/$step.built.glb" \
    > "$P/work/fix_variant_maps.log" 2>&1
tail -3 "$P/work/fix_variant_maps.log"
last=$P/work/rob_${f}_lodfix.glb
if [ -f "$P/scripts/grip_fix.sh" ]; then
    bash "$P/scripts/grip_fix.sh" "$last" "$P/work/rob_${f}_lodfix_grip.glb" | tail -2
    last=$P/work/rob_${f}_lodfix_grip.glb
fi
# optional scripts/corpse_fix.sh <in> <out> (audit lane F2: Death/Dead keys from corpse_fix.py, after the grip fix)
if [ -f "$P/scripts/corpse_fix.sh" ]; then
    bash "$P/scripts/corpse_fix.sh" "$last" "$P/work/rob_${f}_lodfix_corpse.glb" | tail -2
    last=$P/work/rob_${f}_lodfix_corpse.glb
fi
cp "$last" "$P/export/rob_$f.glb"
sha256sum "$P/export/rob_$f.glb"
