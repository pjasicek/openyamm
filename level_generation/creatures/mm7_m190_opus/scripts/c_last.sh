# the round for STOP A, then the checks that round.sh leaves out: gait gate, corpse, collar against the face, armpits. Names every picture that was not drawn anew.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus; export TMPDIR=$P/work/tmp; PY=$(readlink -f $P/../claude_shared)/gltf_venv/bin/python; touch $TMPDIR/last.stamp
bash $P/scripts/gpu_wait.sh; bash $P/scripts/round.sh ${1:-rig}; bash $P/scripts/gpu_wait.sh; bash $P/scripts/run.sh c_arm.sh
cd $P; python3 ../opus_wave/check_glb.py work/clay.glb
$PY work/tmp/corpse.py; $PY work/tmp/col.py | grep "before\|rest:"
python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m190.glb --candidate work/clay.glb --set sprint=Sprint --set run=Running --set walking=Walk2 | tail -16
echo "OLD PICTURES:"; find $P/review $P/work/tmp -maxdepth 1 \( -name 'stopa_*.png' -o -name 'hole_?.png' -o -name armpits.png -o -name skirt_check.png \) ! -newer $TMPDIR/last.stamp
