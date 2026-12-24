# the three checks on a GLB: see_through.py, look_check.py, gait_gate.py. glb_checks.sh <model.glb> <name for the logs and picture>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; C=$P/..; G=$1; N=$2; export TMPDIR=$P/work/tmp; B=$(command -v blender)
$B -b --factory-startup -t 6 -P $C/opus_wave/see_through.py -- $G > $P/work/logs/see_$N.log 2>&1 &
$B -b --factory-startup -t 6 -P $C/claude_shared/look_check.py -- $G $P/review/look_$N.png > $P/work/logs/look_$N.log 2>&1 &
wait; $C/claude_shared/gltf_venv/bin/python $C/opus_wave/check_glb.py $G; tail -25 $P/work/logs/see_$N.log | cut -c1-250; tail -2 $P/work/logs/look_$N.log
