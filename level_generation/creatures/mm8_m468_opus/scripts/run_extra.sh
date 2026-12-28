# run_extra.sh: check_glb and the look limits on the painted GLB; cloth on the painted GLB too (cloth_check.py takes the parts from the frozen mesh). A crash is a FAIL.
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m468_opus; V=$C/claude_shared/gltf_venv/bin/python; G=${GLB:-$P/export/mm8_m468.glb}; L=$P/work/logs
cmp $P/work/clips.npz $P/work/frozen/clips.npz || echo "FAIL clips.npz and frozen/clips.npz differ"
$V $C/opus_wave/check_glb.py $G > $L/check.txt 2>&1 || echo "FAIL check_glb exit $?"
($V $P/scripts/cloth_check.py $G > $L/cloth.txt 2>&1 || echo "FAIL cloth_check exit $?") &
(/snap/bin/blender -b --factory-startup -t 4 -P $P/scripts/look_check_clay.py -- $G $P/work/tmp/look.png --size 420 > $L/look.txt 2>&1 || echo "FAIL look exit $?") &
wait; tail -3 $L/check.txt; grep -c wobble $L/cloth.txt; cat $L/look.txt | tail -12
