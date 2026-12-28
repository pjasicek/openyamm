# everything: [S]kin [G]arments, parts, game mesh, rig, all clips, export, gates, limb table
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONUNBUFFERED=1
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
case "$1" in *S*) $V -W ignore $P/scripts/body.py | cut -c1-200; $V -W ignore $P/scripts/sculpt.py; $V $P/scripts/strip_skin.py;; esac
case "$1" in *G*) $V -W ignore $P/scripts/garments.py || exit 1;; esac
case "$1" in *M*) $V -W ignore $P/scripts/parts.py | tail -1 | cut -c1-90; $V -W ignore $P/scripts/low.py | tail -7; $V -W ignore $P/scripts/rig_mesh.py | tail -1 || exit 1;; esac
shift
$V -W ignore $P/scripts/clips.py $@ 2>&1 | grep -v "guard\|sole mm\|pelvis from" | cut -c1-600
$V -W ignore $P/scripts/export_clay.py | tail -1; $V -W ignore $P/scripts/limb_table.py > /dev/null
bash $P/scripts/run_gates.sh > $P/work/logs/gates.txt 2>&1
echo DONE
