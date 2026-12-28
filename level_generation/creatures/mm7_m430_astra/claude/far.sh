#!/usr/bin/env bash
# far.sh: far levels new from mesh.py to maps. Atlases are packed anew each time: run only when a far shape changed.
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra; cd $P; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=6
python3 claude/mesh.py 1 2 3 | grep -v "^[123] " ; python3 claude/write.py
for l in 1 2 3; do mv -f work/claude/geo_far$l.npz work/tmp/geo_far${l}_old.npz; timeout 170 bash ../opus_wave/leadf_heavy.sh mm7_m430 8 /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P $P/claude/uv_far.py -- $l > work/tmp/uvfar$l.log 2>&1; grep "^GEO" work/tmp/uvfar$l.log; done
python3 claude/far.py; python3 claude/export.py | tail -1
