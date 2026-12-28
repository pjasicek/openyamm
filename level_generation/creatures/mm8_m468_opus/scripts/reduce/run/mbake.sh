# mbake.sh <level ...>: second half of mouth.sh: charts are there, only the added faces and the head bake
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 8 "$0" "$@"; fi
export OPENBLAS_NUM_THREADS=3; for l in $@; do ( $V $P/scripts/reduce/mouth.py uv $l; $V $P/scripts/reduce/bake.py $l $P/work/reduce/u$l.npz $P/work/tmp/r5/bake > $P/work/reduce/tmp/b$l.txt 2>&1; tail -4 $P/work/reduce/tmp/b$l.txt | cut -c1-300 ) & done; wait
