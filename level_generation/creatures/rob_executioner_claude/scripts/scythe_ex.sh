#!/usr/bin/env bash
# The scythe on the built body (after build_runtime_ex.sh; no Blender): prop GLB (scythe_prop.py -> build_lods.py ->
# scythe_promote.py) -> fist solve on the bind pose (grip_solve_ex.py) -> upright hold on the right arm, fist keys and
# the socket node Scythe (hold_ex.py) -> arms out of the torso (arm_torso_clear_ex.py) -> floor and body guard on the
# living clips (prop_guard_ex.py) -> the scythe falls in Death and lies in Dead (death_drop_ex.py) -> winding ->
# checks: prop floor/body (prop_check_ex.py), the shared grip gate (rise_of_baa/scripts/grip_audit_gate.py), arm-torso
# clearance against the Archdevil (arm_torso_ex.py). Writes export/rob_executioner.glb (the body without the scythe
# kept as export/rob_executioner_body.glb) and export/rob_executioner_scythe.glb. Log lines on stdout.
# Usage: scripts/scythe_ex.sh   Env: SKIP_PROP=1 (reuse the prop), SKIP_SOLVE=1 (reuse work/grip_ex.json)
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
L=$repo/level_generation/creatures/lod_repair_claude
cd "$here"
if [[ "${SKIP_PROP:-0}" != 1 ]]; then
  "$G" scripts/scythe_prop.py work/scythe 2.08 2>&1 | grep -v Unexpected | grep SCYTHE | cut -c1-260
  "$L/venv/bin/python" "$L/scripts/build_lods.py" work/scythe/scythe_full.glb Scythe work/scythe/scythe_lods.glb 1:0.24,2:0.11,3:0.045,4:0.018 2>&1 | tail -1
  # own UVs and textures per level (a subset of the full level keeps its Meshy UVs, and a fifth of the faces reached
  # off their charts): xatlas unwrap, texel transfer from the full level, applied as <material>_LOD<N>
  "$L/venv/bin/python" "$L/scripts/unwrap_lods.py" work/scythe/scythe_lods.glb Scythe work/scythe/bake 1:1024,2:512,3:256,4:128 2>&1 | tail -1
  "$L/venv/bin/python" "$L/scripts/transfer_textures.py" work/scythe/scythe_lods.glb Scythe work/scythe/bake 2>&1 | tail -1
  "$L/venv/bin/python" "$L/scripts/apply_bake.py" work/scythe/scythe_lods.glb Scythe work/scythe/bake work/scythe/scythe_baked.glb 1,2,3,4 2>&1 | tail -1
  "$G" scripts/scythe_promote.py work/scythe/scythe_baked.glb export/rob_executioner_scythe.glb 2>&1 | grep -v Unexpected | tail -1
  "$G" ../claude_shared/reduction_uv_audit.py export/rob_executioner_scythe.glb work/scythe/scythe_full.glb 2>&1 | grep -E "LOD[0-3]" | cut -c1-200
fi
# the body as build_runtime_ex.sh left it: export/rob_executioner.glb unless it is this script's own last output
# (work/scythe_out.stamp holds that file's size and mtime)
if [[ ! -f export/rob_executioner_body.glb || "$(stat -c '%s %Y' export/rob_executioner.glb)" != "$(cat work/scythe_out.stamp 2>/dev/null)" ]]; then
  cp export/rob_executioner.glb export/rob_executioner_body.glb
fi
[[ "${SKIP_SOLVE:-0}" == 1 ]] || "$G" scripts/grip_solve_ex.py work/ex_body_tex.glb export/rob_executioner_scythe.glb work/grip_ex.json 2>&1 | grep GRIPSOLVE | cut -c1-300
"$G" scripts/hold_ex.py export/rob_executioner_body.glb work/ex_hold.glb work/grip_ex.json work/hold.json 2>&1 | grep -v Unexpected | grep HOLD | cut -c1-300
"$G" scripts/arm_torso_clear_ex.py work/ex_hold.glb work/ex_arms1.glb work/arm_torso_clear1.json 2>&1 | grep -v Unexpected | grep ARMTORSO | cut -c1-240
"$G" scripts/arm_torso_clear_ex.py work/ex_arms1.glb work/ex_arms.glb work/arm_torso_clear2.json 2>&1 | grep -v Unexpected | grep ARMTORSO | cut -c1-240
# three guard passes: each sees what the last left
"$G" scripts/prop_guard_ex.py work/ex_arms.glb work/ex_guard1.glb export/rob_executioner_scythe.glb work/prop_guard1.json 2>&1 | grep -v Unexpected | grep GUARD | cut -c1-240
"$G" scripts/prop_guard_ex.py work/ex_guard1.glb work/ex_guard2.glb export/rob_executioner_scythe.glb work/prop_guard2.json 2>&1 | grep -v Unexpected | grep GUARD | { grep -v "keys_fixed': 0" || true; } | cut -c1-240
"$G" scripts/prop_guard_ex.py work/ex_guard2.glb work/ex_guard.glb export/rob_executioner_scythe.glb work/prop_guard3.json 2>&1 | grep -v Unexpected | grep GUARD | { grep -v "keys_fixed': 0" || true; } | cut -c1-240
"$G" scripts/death_drop_ex.py work/ex_guard.glb export/rob_executioner_body.glb work/ex_drop.glb export/rob_executioner_scythe.glb work/death_drop.json 2>&1 | grep -v Unexpected | grep DROP | cut -c1-240
cp work/ex_drop.glb export/rob_executioner.glb
stat -c '%s %Y' export/rob_executioner.glb > work/scythe_out.stamp
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/rob_executioner.glb | tail -1
mkdir -p review/gates
"$G" scripts/prop_check_ex.py export/rob_executioner.glb export/rob_executioner_scythe.glb Scythe --json review/gates/prop_check.json 2>&1 | grep -v Unexpected > review/gates/prop_check.txt
cat review/gates/prop_check.txt
# the grip gate on every clip where he holds it (Death lets go at 0.125 s and Dead has it on the floor)
CL=Standing,Walking,Running,Fidget,Fidget2,Taunt,Block,AttackMelee,AttackMelee2,AttackRanged,DodgeLeft,DodgeRight,Hit,Hit2,Backpedal,BackpedalRun
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/grip_audit_gate.py" export/rob_executioner.glb --side R \
  --prop export/rob_executioner_scythe.glb --node Scythe --clips $CL --json review/gates/grip_audit.json 2>&1 | grep -v Unexpected > review/gates/grip_audit.txt || true
tail -25 review/gates/grip_audit.txt
"$G" scripts/arm_torso_ex.py export/rob_executioner.glb "$repo/level_generation/creatures/rob_archdevil_claude/export/rob_archdevil.glb" \
  --json review/gates/arm_torso.json 2>&1 | grep -v Unexpected > review/gates/arm_torso.txt
cat review/gates/arm_torso.txt
ls -la export/rob_executioner.glb export/rob_executioner_scythe.glb
