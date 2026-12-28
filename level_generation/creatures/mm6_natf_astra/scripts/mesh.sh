#!/usr/bin/env bash
# mesh.sh: form -> rig -> clay export with the finished clips (work/clips.npz stays as it is) -> hidden triangles out -> clay export. Through lane_e.sh.
set -e
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/scripts; W=$S/../work
export OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=4
python3 $S/form.py; python3 $S/rig_mesh.py; python3 $S/export_clay.py | tail -1
if [ "${1:-}" != look ]; then
    cp --remove-destination $W/rig.npz $W/rig_full.npz
    OMP_NUM_THREADS=16 python3 $S/hidden.py; OMP_NUM_THREADS=2 python3 $S/unhide.py; python3 $S/drop_hidden.py; python3 $S/export_clay.py | tail -1
fi
