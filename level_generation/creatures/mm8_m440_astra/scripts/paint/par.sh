#!/usr/bin/env bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; S=$P/scripts/paint; export PYTHONDONTWRITEBYTECODE=1 TMPDIR=$P/work/t/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; ps=()
for j in "$@"; do l=$P/work/t/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | cut -c1-80).log; ( timeout 1700 /snap/bin/blender --background --factory-startup --threads ${TH:-4} --python-exit-code 1 --python $S/${j%% *} -- ${j#* } > $l 2>&1; c=$?; grep -E "UV |SAVED|SET|BAKED|done|Error|FALLBACK|WROTE" $l | tail -6 | cut -c1-500; echo "-- $j -> $c" ) & ps+=($!); done
r=0; for p in "${ps[@]}"; do wait $p || r=1; done; exit $r
