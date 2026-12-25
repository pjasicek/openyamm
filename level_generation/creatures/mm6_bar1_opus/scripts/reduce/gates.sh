#!/usr/bin/env bash
# gates.sh <candidate.glb>: gait gates, check_glb, uv audit, zero UV triangles, see_through per level in Blender (new and old) -> work/logs/red_*.out
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$P/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$1; export TMPDIR=$P/work/reduce/tmp
{ "$V" "$C/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_bar1.glb --candidate "$G" --set walking=Walking --set run=Jog --set sprint=Sprint; echo "exit $?"; "$V" "$C/claude_shared/gait_gate.py" "$G"; echo "exit $?"; "$V" "$C/opus_wave/check_glb.py" "$G"; echo "exit $?"; } > "$L/red_gates.out" 2>&1
{ "$V" "$C/claude_shared/reduction_uv_audit.py" "$G" "$P/work/before_reduce/mm6_bar1.glb"; echo "exit $?"; echo ZERO; "$V" "$P/scripts/uvzero.py" "$G"; echo "exit $?"; } > "$L/red_uv.out" 2>&1
see() { bash "$C/opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --python "$C/opus_wave/see_through.py" -- "$1" $2 > "$L/red_see_$2_$3.out" 2>&1; echo "exit $?" >> "$L/red_see_$2_$3.out"; }
for l in LOD1 LOD2 LOD3; do { see "$G" $l new; see "$P/work/before_reduce/mm6_bar1.glb" $l old; } & done; wait; echo DONE > "$L/red_done"
