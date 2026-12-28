P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wraith_opus; export TMPDIR=$P/work/tmp
for l in 1 2 3;do LOCAL=1 timeout 280 bash $P/../opus_wave/leadf_heavy.sh rob_wraith 6 /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P $P/scripts/uv_far.py -- $l > $P/work/tmp/uvfar$l.log 2>&1; grep -E "^UV far|^GEO|Error" $P/work/tmp/uvfar$l.log | cut -c1-300;done
