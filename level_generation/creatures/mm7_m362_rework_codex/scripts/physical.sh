#!/usr/bin/env bash
set -eu
g=review/gates
m=export/mm7_m362.glb
python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m362.glb --candidate "$m" --set walking=Walking --set run=Jog --set stride_length="$(awk '/    stride_length:/{print $2;exit}' integration/mm7_actors.yml)" --set run_stride_length="$(awk '/    run_stride_length:/{print $2;exit}' integration/mm7_actors.yml)" >"$g/gait.log"
../claude_shared/partuv_venv/bin/python scripts/clearance.py >"$g/clearance.log"
python3 ../mm9_peasantm1_claude/scripts/arm_hand_gate.py "$m" "$g/arms.json" --side 'L= L ' --side 'R= R ' --outer-only --exact >"$g/arms.log"
python3 ../mm9_peasantm1_claude/scripts/jitter_gate.py "$m" work/06_clips.glb "$g/jitter.json" --side 'L= L ' --side 'R= R ' >"$g/jitter.log"
python3 scripts/arm_surfaces.py >review/gates/arm-surfaces.log
