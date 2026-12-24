#!/usr/bin/env bash
# gates.sh: plain GLB from work/rig.npz + clips.npz and every check on it. Run through any.sh.
S=$(dirname "$(realpath "$0")"); P=$S/..; C=$P/..; V=$C/claude_shared/gltf_venv/bin/python; G=$P/export/mm6_thf_plain.glb; B=/snap/bin/blender; L=$P/work/logs; export TMPDIR=$P/work/tmp
$V "$S/export_plain.py" > $L/export.log 2>&1 || { tail -4 $L/export.log; echo "EXPORT FAILED, no gate has run"; exit 1; }; tail -13 $L/export.log; ls -l --time-style=+%H:%M:%S "$G"; $V $C/claude_shared/gait_gate.py "$G"; echo "gait_gate exit $?"
$V -B $C/claude_shared/postprocess/gait_gate.py --world mm6 --model mm6_thf.glb --candidate "$G" --set walking=Walk2 --set run=Jog --set sprint=Running --set scale=93.26 --set stride_length=1.54 --set run_stride_length=2.45 --set sprint_stride_length=3.05 2>&1 | tail -14
$B -b --factory-startup -t 4 -P $C/opus_wave/see_through.py -- "$G" > $L/see.log 2>&1 &
$B -b --factory-startup -t 4 -P $C/claude_shared/look_check.py -- "$G" $P/review/look_plain.png --neck "Bip01 Neck" --head "Bip01 Head" --clip Standing > $L/look.log 2>&1 &
$B -b --factory-startup -t 4 -P "$S/hand_gate.py" > $L/hand_gate.log 2>&1 &
wait; $V $C/opus_wave/check_glb.py "$G"; echo "check_glb exit $?"; grep SEE $L/see.log | head -14 | cut -c1-260; tail -2 $L/look.log | cut -c1-200; grep -vE "^(Blender|$)" $L/hand_gate.log | cut -c1-330
