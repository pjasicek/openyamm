#!/usr/bin/env bash
# l.sh <script.py> [args]: runs a script of the reduction with the environment of lods.sh, output only under work/reduce
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=6 PYTHONPATH=$P/scripts LODW=${LODW:-work/reduce/lod} LODOUT=${LODOUT:-$P/work/reduce/mm7_m222.glb}
s=$1; shift; exec "$P/../opus_wave/heavy3.sh" ${GB:-10} "$P/../lod_repair_claude/venv/bin/python" -W ignore -B "$P/scripts/$s" "$@"
