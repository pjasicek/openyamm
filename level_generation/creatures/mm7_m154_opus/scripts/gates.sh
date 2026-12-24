#!/usr/bin/env bash
# gates.sh [glb]: every check on the finished GLB and on rig and clips, at the same time; summary on the screen, details in work/logs/
P=$(realpath "$(dirname "$0")/.."); C=$P/..; V=$C/claude_shared/gltf_venv/bin/python; W=$C/lod_repair_claude/venv/bin/python; L=$P/work/logs; H=$C/opus_wave/heavy3.sh; G=${1:-$P/export/mm7_m154.glb}; export TMPDIR=$P/work/tmp HERE=1
$V $C/opus_wave/check_glb.py $G > $L/g_check.log 2>&1 &
$V $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m154.glb --candidate $G --set stride_length=1.411 --set run_stride_length=2.151 > $L/g_gait1.log 2>&1 &
$V $C/claude_shared/gait_gate.py $G > $L/g_gait2.log 2>&1 &
for l in LOD0 LOD1 LOD2 LOD3; do $H 5 /snap/bin/blender --background --factory-startup --python $C/opus_wave/see_through.py -- $G $l > $L/g_see_$l.log 2>&1 & done
$V $P/scripts/verify_glb.py $G > $L/g_verify.log 2>&1 &
$V $C/claude_shared/reduction_uv_audit.py $G $P/work/lod0.glb > $L/g_uv.log 2>&1 &
$V $C/claude_shared/texture_quality.py $G > $L/g_tex.log 2>&1 &
$V $P/scripts/wax.py > $L/g_wax.log 2>&1 &
TAIL=60 bash $P/scripts/bl.sh "gate.py Attack" "gate.py Hit Death" "gate.py Standing Walking Running Fidget" "py:stretch.py" -- "cover.py Attack Hit" "cover.py Death Walking Running Fidget Standing" "py:winding.py" > $L/g_mesh.log 2>&1 &
wait
grep -hE "FAIL|RESULT|M154" $L/g_check.log | cut -c1-200; tail -4 $L/g_gait1.log | cut -c1-220; tail -4 $L/g_gait2.log | cut -c1-220; grep -h "^SEE" $L/g_see_LOD?.log | cut -c1-200; tail -9 $L/g_verify.log; tail -5 $L/g_uv.log | cut -c1-220; tail -12 $L/g_tex.log | cut -c1-200; tail -14 $L/g_wax.log | cut -c1-220; cut -c1-230 $L/g_mesh.log
