# vw.sh <out> <tier> [opts] specs: one view board
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; O=$P/../opus_wave; export TMPDIR=$P/work/tmp; g=${GLB:-$P/work/lod0.glb}
$O/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/view.py -- $g "$@" 2>&1 | grep "VIEW\|rror"
