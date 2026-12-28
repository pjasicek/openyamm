P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra
for i in 0 1 2 3; do STILLS_FROM=$P/work/lod/see$i timeout 1500 /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P $P/scripts/paint/stills.py -- $P/work/lod/spec.json $P/work/lod/s$i > $P/work/lod/s$i.log 2>&1; done
